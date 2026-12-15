"""Práctica 7, Ejercicio 1: conversiones AP → GIC y GIC → AP, verificadas con el software y con JFLAP.

Para cada caso:

* ADP → GIC (ejemplo de clase, 368, 369 y, como puntaje adicional, 357 de la Práctica 6): normaliza el AP,
  aplica la construcción de ternas [pXq] con ``src/nucleo/gramatica.py``, quita los símbolos inútiles y
  compara la gramática con el AP en todas las palabras hasta cierta longitud. Prepara además la copia que
  pide *Convert to Grammar* de JFLAP y exporta la gramática que JFLAP construye.
* GIC → ADP (gramática del ejemplo de clase, 377, 378, 379 y 380): construye el AP como *Convert CFG to
  PDA (LL)* de JFLAP, comprueba que tiene las mismas transiciones que el que exporta JFLAP y lo compara
  con la gramática.

Con ``--capturar`` ejecuta JFLAP 7.1 (conversiones, Multiple Run y Multiple Brute Force Parse). Siempre
dibuja los diagramas numerados y coloreados (Graphviz), guarda lo que respondió JFLAP en
``tests/datos/jflap_p7.json`` y escribe ``docs/practica7/01-ap-a-gic.md`` y ``02-gic-a-ap.md``.

Uso (desde la raíz del repositorio): python3 herramientas/p7_conversiones.py [--capturar]
"""
from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import tc  # noqa: E402  (sólo para la copia que pide JFLAP)
from nucleo.gramatica import Gramatica, Produccion, ap_a_gramatica, unir  # noqa: E402
from nucleo.pila import FINAL, VACIA, AutomataPila  # noqa: E402

DIR_APGIC = os.path.join(RAIZ, "automatas", "practica7", "ap-gic")
DIR_GICAP = os.path.join(RAIZ, "automatas", "practica7", "gic-ap")
IMG = os.path.join(RAIZ, "evidencias", "practica7", "jflap")
DIAG = os.path.join(RAIZ, "evidencias", "practica7", "diagramas")
DATOS = os.path.join(RAIZ, "tests", "datos", "jflap_p7.json")
DOCS = os.path.join(RAIZ, "docs", "practica7")
CAP = os.environ.get("TC_CAPTURAS", os.path.join(RAIZ, "herramientas", "capturas-jflap"))
TAREA6 = os.environ.get("TC_TAREA6", "/home/claude/entrega/tareas/tarea6/jff")
P6 = os.path.join(RAIZ, "automatas", "practica6", "pda")

# Nombres de color que entienden igual Graphviz, LaTeX (xcolor) y GitHub (MathJax).
COLORES = ["blue", "red", "teal", "purple", "orange", "brown", "magenta", "olive", "violet", "black"]
CRIT = {FINAL: "estado final", VACIA: "pila vacía"}

# Kit «Ejemplo ADP⇄GIC 2027-1» de las diapositivas de la Unidad II (láminas 77, 99, 168 y 218–219). El original
# (01_ADP_original.jff) acepta por estado final y deja Z en la pila; el normalizado (02_ADP_normalizado.jff) sólo cambia
# las dos transiciones a q2 por λ, Z/λ, así que termina en (q2, λ, λ) y acepta también por pila vacía.
CLASE_ORIGINAL = """I, a, Z ; q0, YZ
q0, a, Y ; q0, YY
q0, b, Y ; q1, λ
q1, b, Y ; q1, λ
q1, λ, Z ; q2, Z
I, λ, Z ; q2, Z"""
CLASE_AP = CLASE_ORIGINAL.replace("q2, Z", "q2, λ")
CLASE_POS = {"I": (80, 260), "q0": (260, 260), "q1": (460, 260), "q2": (660, 260)}
CLASE_SI, CLASE_NO = ["", "ab", "aabb", "aaabbb", "aaaabbbb"], ["abab", "aabbab", "a", "ba", "aab"]
# Producciones útiles de la lámina 219 (tripletas del AP normalizado)
CLASE_TRIPLETAS = """S -> [IZq2]
[IZq2] -> a [q0Yq1] [q1Zq2] | λ
[q0Yq1] -> a [q0Yq1] [q1Yq1] | b
[q1Yq1] -> b
[q1Zq2] -> λ"""
CLASE_CORTA = "S -> aSb | λ"

# Reactivo 368 con la numeración de las láminas 232–240 (α₀ se escribe Z: JFLAP usa Z como fondo)
AP368 = """A, 0, Z ; A, 0
A, 1, Z ; A, 1
A, 0, 1 ; A, λ
A, 1, 0 ; B, 00
A, 0, 1 ; B, λ
B, 0, 1 ; A, 10
B, 1, 0 ; A, 01
B, 0, 0 ; B, λ
B, 1, 1 ; B, λ"""
# Gramática abreviada de la lámina 238 (Q = [A0B], V = [B0B], X = [B1B])
G368_LAMINAS = "S -> 10 | 0Q\nQ -> 1VV\nV -> 0 | 1QX\nX -> 1 | 00Q | 00V"
G368_NOMBRES = {"Q": "[A0B]", "V": "[B0B]", "X": "[B1B]"}
# Lámina 240: copia errónea de una producción de la transición 7 (δ(B, 1, 0) ∋ (A, 01)) con r = B, q = B
G368_CORRECTA = ("[B0B]", ("1", "[A0B]", "[B1B]"))
G368_ERRONEA = ("[B0A]", ("1", "[B0B]", "[B1B]"))


def palabras(alfabeto, n):
    for k in range(n + 1):
        for t in itertools.product(alfabeto, repeat=k):
            yield "".join(t)


def esparcir(lista, k=5):
    if len(lista) <= k:
        return list(lista)
    paso = (len(lista) - 1) / (k - 1)
    return [lista[round(i * paso)] for i in range(k)]


def elegir(pertenece, alfabeto, n, si=None, no=None):
    si_t, no_t = [], []
    for w in palabras(alfabeto, n):
        (si_t if pertenece(w) else no_t).append(w)
    si = si or esparcir([w for w in si_t if w][:200])
    no = no or esparcir([w for w in no_t if 1 <= len(w) <= 7])
    return si, no


def color(k):
    return COLORES[(k - 1) % len(COLORES)]


def chip(k):
    return rf"$\color{{{color(k)}}}{{\textbf{{{k}}}}}$"


def dot_ap(ap: AutomataPila, numeros: dict, ruta_png: str, rankdir="LR"):
    """Diagrama con una flecha por transición, numerada y del color de su número."""
    lineas = [f'digraph AP {{ rankdir={rankdir}; nodesep=0.5; ranksep=0.9; node [shape=circle, fontname="DejaVu Sans"];',
              ' edge [fontname="DejaVu Sans Mono", fontsize=11]; inicio [shape=point, width=0];']
    for q in ap.estados:
        forma = "doublecircle" if q in ap.finales else "circle"
        lineas.append(f' "{q}" [shape={forma}];')
    lineas.append(f' inicio -> "{ap.inicial}";')
    grupos: dict = {}
    for t in ap.transiciones:
        grupos.setdefault((t.origen, t.destino), []).append(t)
    for (p, q), lista in grupos.items():
        if len(lista) == 1:
            k = numeros[lista[0]]
            lineas.append(f' "{p}" -> "{q}" [label="{k}: {lista[0].etiqueta}", color={color(k)}, fontcolor={color(k)}, penwidth=1.6];')
        else:
            # varias transiciones entre los mismos estados: una flecha y una etiqueta con un renglón de color por transición
            filas = "".join(f'<tr><td align="left"><font color="{color(numeros[t])}">{numeros[t]}: {t.etiqueta}</font></td></tr>'
                            for t in sorted(lista, key=lambda t: numeros[t]))
            lineas.append(f' "{p}" -> "{q}" [label=<<table border="0" cellspacing="0" cellpadding="1">{filas}</table>>, '
                          f'color="#5A5257", penwidth=1.4];')
    lineas.append("}")
    os.makedirs(os.path.dirname(ruta_png), exist_ok=True)
    subprocess.run(["dot", "-Tpng", "-Gdpi=130", "-o", ruta_png], input="\n".join(lineas).encode(), check=True)


def a_tc(ap: AutomataPila) -> "tc.AP":
    return tc.AP([(t.origen, t.lee, t.retira, t.destino, t.apila) for t in ap.transiciones], ap.inicial,
                 set(ap.finales) if ap.criterio == FINAL else set(), ap.fondo, list(ap.estados))


def copia_jflap(ap: AutomataPila, ruta: str):
    """Copia para *Convert to Grammar*: fondo nuevo Z, un solo estado final al que se entra al retirar Z y
    transiciones que retiran un símbolo y apilan cero o dos (lo que exige JFLAP)."""
    m = a_tc(ap)
    if ap.criterio == FINAL:
        m = m.a_pila_vacia(viejo_fondo="Y")       # fondo nuevo Z; el original se llama Y
    j = m.para_convertir(viejo_fondo="X" if ap.criterio == VACIA else "W")
    j.jff(ruta)
    return j


# ======================================================================== casos
def casos_ap_gic():
    casos = []
    clase = AutomataPila.de_texto(CLASE_AP, "I", ["q2"], VACIA, nombre="clase")
    original = AutomataPila.de_texto(CLASE_ORIGINAL, "I", ["q2"], FINAL, nombre="clase-original")
    clase.posiciones = dict(CLASE_POS)
    original.posiciones = dict(CLASE_POS)
    casos.append(dict(id="clase", titulo="Ejemplo de clase (kit «Ejemplo ADP⇄GIC 2027-1»)", ap=clase, original=original,
                      alfabeto="ab", n=10, si=CLASE_SI, no=CLASE_NO, ejemplo="aabb", listo_jflap=True,
                      lenguaje=r"$L = \{a^nb^n : n \ge 0\}$",
                      descripcion="Es el AP del kit JFLAP de las diapositivas de la Unidad II (Hurtado Avilés, 2026, lámina 77): "
                                  r"$\Sigma = \{a, b\}$, $\Gamma = \{Y, Z\}$, $F = \{q_2\}$ y pila inicial $Z$. "
                                  "$I$ y $q_0$ apilan una $Y$ por cada $a$ (transiciones 1 y 2), $q_1$ sólo desapila con $b$ "
                                  "(3 y 4) y $q_2$ no tiene salidas; la transición 6 acepta λ. La conversión se aplica a la "
                                  "versión normalizada del kit (`02_ADP_normalizado.jff`, lámina 218), como en las láminas."))
    ap368 = AutomataPila.de_texto(AP368, "A", [], VACIA, nombre="368")
    ap368.posiciones = AutomataPila.de_jff(os.path.join(TAREA6, "lista6-368.jff"), VACIA).posiciones
    casos.append(dict(id="368", titulo="Reactivo 368", ap=ap368, alfabeto="01", n=10, si=None,
                      no=["0", "000011", "010101", "1000000", "1111111"], ejemplo="0100",
                      lenguaje=r"$N(M)$",
                      descripcion="AP de la figura 1 de la Lista 6, con las transiciones numeradas como en las láminas "
                                  "232 a 240 de la Unidad II (Hurtado Avilés, 2026). El símbolo inicial de pila $\\alpha_0$ se escribe $Z$ en los "
                                  "archivos porque JFLAP usa $Z$. Acepta por pila vacía."))
    ap = AutomataPila.de_jff(os.path.join(TAREA6, "lista6-369.jff"), VACIA)
    ap.nombre = "369"
    casos.append(dict(id="369", titulo="Reactivo 369", ap=ap, alfabeto="01", n=10, si=None, no=None,
                      lenguaje=r"$N(M)$", descripcion="AP de la figura 2 de la Lista 6 ($\\alpha_0$ se escribe $Z$). Acepta por pila vacía."))
    ap357 = AutomataPila.de_jff(os.path.join(P6, "lista5-357.jff"), VACIA)
    ap357.nombre = "357"
    casos.append(dict(id="357", titulo="Puntaje adicional: AP propio de la Práctica 6 (ejercicio 357 de la Lista 5)", ap=ap357,
                      alfabeto="ab", n=11, si=None, no=None, lenguaje=r"$L = \{a^nb^ma^n : m, n \ge 1\}$",
                      descripcion="Diseñado en la Práctica 6: apila una $A$ por cada $a$ inicial, lee las $b$ exigiendo una $A$ "
                                  "en la cima, retira una $A$ por cada $a$ final y vacía la pila con $\\lambda, Z/\\lambda$."))
    return casos


GIC = {
    "377": ("S -> aSB | bA | b | d\nA -> bA | b\nB -> c", "abc",
            "Forma normal de Greibach del reactivo 377, escrita con letras: `<S> ::= \"a\" <S> <B> | \"b\" <A> | \"b\" | \"d\"`, "
            "`<A> ::= \"b\" <A> | \"b\"`, `<B> ::= \"c\"`."),
    "378": ("S -> 0S1 | E\nE -> 1E0 | S | λ", "01", "Reactivo 378. Tiene un ciclo de producciones unitarias ($S \\to E$, $E \\to S$) y λ."),
    "379": ("S -> aEE\nE -> aE | bE | a", "ab", "Reactivo 379."),
    "380": ("S -> E1 | S0 | 1S0\nE -> 0F0 | 1E | 1\nF -> 1 | 0 | SE", "01", "Reactivo 380. Tiene recursión izquierda ($S \\to S0$)."),
}


# ======================================================================== JFLAP
def jflap(clase, ordenes, res, limite=None):
    with open(ordenes, "w", encoding="utf-8") as f:
        f.write("\n".join(clase[1]) + "\n")
    args = ["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", "java", *clase[2], "-cp",
            f"{CAP}/JFLAP7.1.jar{os.pathsep}{CAP}/build", clase[0], ordenes, res] + ([str(limite)] if limite else [])
    if os.path.exists(res):
        os.remove(res)
    subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1800)
    salida = {}
    for linea in open(res, encoding="utf-8"):
        partes = linea.rstrip("\n").split("\t")
        salida[partes[0] if clase[0] == "Captura" else partes[0] + "|" + partes[1]] = partes[1:]
    return salida


def veredictos(texto):
    return re.findall("Accept|Reject", texto)


def leer_ap_jflap(ruta):
    return AutomataPila.de_jff(ruta, FINAL)


# ======================================================================== documento
def tabla_trans(ap, numeros):
    filas = ["| # | Transición | δ |", "|---:|---|---|"]
    for t in ap.transiciones:
        k = numeros[t]
        filas.append(f"| {chip(k)} | {t.origen} → {t.destino}: `{t.etiqueta}` | "
                     f"δ({t.origen}, {t.lee or 'λ'}, {t.retira or 'λ'}) ∋ ({t.destino}, {t.apila or 'λ'}) |")
    return "\n".join(filas)


def md_w(w):
    return f"`{w}`" if w else "λ"


def tabla_resultados(columnas, filas):
    out = ["| Cadena | " + " | ".join(columnas) + " |", "|---|" + "---|" * len(columnas)]
    for w, valores in filas:
        out.append(f"| {md_w(w)} | " + " | ".join(valores) + " |")
    return "\n".join(out)


def recorrido_md(ap, w):
    e = ap.explorar(w)
    numero = {t: i for i, t in enumerate(ap.transiciones, 1)}
    filas = ["| Paso | Configuración | Transición |", "|---:|---|---|"]
    for k, (t, c) in enumerate(e.camino):
        filas.append(f"| {k} | {c.texto(w)} | " + (f"{chip(numero[t])} `{t.etiqueta}`" if t else "inicial") + " |")
    return "\n".join(filas)


def derivacion_md(g, w):
    d = g.derivacion(w)
    return " ⇒ ".join(f"`{forma}`" if "[" in forma else f"${forma.replace(' ', '')}$".replace("$λ$", "$\\lambda$")
                      for forma, _ in d)


def main():
    capturar = "--capturar" in sys.argv
    for d in (DIR_APGIC, DIR_GICAP, IMG, DIAG, DOCS):
        os.makedirs(d, exist_ok=True)
    datos = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) and not capturar else {}

    # ------------------------------------------------------------------ ADP → GIC
    casos = casos_ap_gic()
    for c in casos:
        ap = c["ap"]
        c["conv"] = conv = ap_a_gramatica(ap)
        g = conv.compacta
        c["letras"], c["nombres"] = g.con_letras()
        dif = [w for w in palabras(c["alfabeto"], c["n"]) if g.pertenece(w) != ap.acepta(w)]
        assert not dif, (c["id"], dif[:5])
        c["si"], c["no"] = elegir(ap.acepta, c["alfabeto"], c["n"], c["si"], c["no"])
        base = os.path.join(DIR_APGIC, c["id"])
        ap.a_jff(base + ".jff")
        c["letras"].a_jff(base + "-gic.jff")
        if c.get("listo_jflap"):
            ap.a_jff(base + "-jflap.jff")         # ya cumple lo que pide Convert to Grammar
        else:
            copia_jflap(ap, base + "-jflap.jff")
        c["numeros"] = {t: k for k, t in enumerate(ap.transiciones, 1)}
        dot_ap(ap, c["numeros"], os.path.join(DIAG, f"ap-gic-{c['id']}.png"))
        if "original" in c:
            o = c["original"]
            o.a_jff(base + "-original.jff")
            dot_ap(o, {t: k for k, t in enumerate(o.transiciones, 1)}, os.path.join(DIAG, f"ap-gic-{c['id']}-original.png"))
            dif = [w for w in palabras(c["alfabeto"], c["n"]) if o.acepta(w) != ap.acepta(w)]
            assert not dif, ("original", dif[:5])
            tripletas = Gramatica.de_texto(CLASE_TRIPLETAS)
            assert set(conv.gramatica.producciones) == set(tripletas.producciones), conv.gramatica.texto()
            corta = Gramatica.de_texto(CLASE_CORTA)
            assert all(corta.pertenece(w) == ap.acepta(w) for w in palabras(c["alfabeto"], c["n"]))
        if c["id"] == "368":
            c["inutiles"] = sorted(set(conv.completa.variables) - set(conv.gramatica.variables))
            assert c["inutiles"] == ["[A0A]", "[B0A]", "[B1A]"], c["inutiles"]
            laminas = Gramatica.de_texto(G368_LAMINAS)
            assert all(laminas.pertenece(w) == ap.acepta(w) for w in palabras(c["alfabeto"], c["n"]))
            correcta, erronea = Produccion(G368_CORRECTA[0], G368_CORRECTA[1]), Produccion(G368_ERRONEA[0], G368_ERRONEA[1])
            assert correcta in conv.completa.producciones
            c["erronea"] = Gramatica([p for p in conv.completa.producciones if p != correcta] + [erronea], "S")
            assert c["erronea"].pertenece("010101") and not ap.acepta("010101") and not conv.gramatica.pertenece("010101")
            c["sobran"] = [w for w in palabras(c["alfabeto"], 8) if c["erronea"].pertenece(w) and not ap.acepta(w)]
            c["faltan"] = [w for w in palabras(c["alfabeto"], 8) if not c["erronea"].pertenece(w) and ap.acepta(w)]
        print("AP→GIC", c["id"], len(conv.completa.producciones), "→", len(g.producciones), c["si"], c["no"], flush=True)

    # ------------------------------------------------------------------ GIC → ADP
    gics = []
    gics.append(dict(id="clase", texto=CLASE_CORTA, alfabeto="ab", n=10, si=CLASE_SI, no=CLASE_NO, ejemplo="aabb",
                     descripcion="La gramática equivalente más corta que dan las láminas para el kit (lámina 219) y la que "
                                 "convierte el kit GIC→ADP de la lámina 168. Se comprobó con el software que genera lo mismo que "
                                 "la gramática de tripletas del Ejercicio 1.1 en todas las palabras de longitud ≤ 10."))
    for clave, (texto, alf, desc) in GIC.items():
        gics.append(dict(id=clave, texto=texto, alfabeto=alf, n=10, si=None, no=None, descripcion=desc))
    for c in gics:
        g = Gramatica.de_texto(c["texto"], nombre=c["id"])
        c["g"] = g
        c["conv"] = conv = g.a_automata_pila()
        ap = conv.automata
        dif = [w for w in palabras(c["alfabeto"], c["n"]) if g.pertenece(w) != ap.acepta(w)]
        assert not dif, (c["id"], dif[:5])
        c["si"], c["no"] = elegir(g.pertenece, c["alfabeto"], c["n"], c["si"], c["no"])
        base = os.path.join(DIR_GICAP, c["id"])
        g.a_jff(base + ".jff")
        ap.posiciones = {"q0": (80, 260), "q1": (380, 260), "q2": (680, 260)}
        ap.a_jff(base + "-ap.jff")
        c["numeros"] = {p.transicion: p.numero for p in conv.pasos}
        dot_ap(ap, c["numeros"], os.path.join(DIAG, f"gic-ap-{c['id']}.png"))
        print("GIC→AP", c["id"], len(ap.transiciones), c["si"], c["no"], flush=True)

    # ------------------------------------------------------------------ JFLAP
    if capturar:
        gram = ("Gramaticas", [], [])
        for c in casos:
            gram[1].append(f"ap2glc\t{DIR_APGIC}/{c['id']}-jflap.jff\t{IMG}/ap-gic-{c['id']}-convertir.png\t{DIR_APGIC}/{c['id']}-jflap-gic.jff")
        for c in gics:
            gram[1].append(f"glc2ap\t{DIR_GICAP}/{c['id']}.jff\t{IMG}/gic-ap-{c['id']}-convertir.png\t{DIR_GICAP}/{c['id']}-jflap-ap.jff")
        res_conv = jflap(gram, os.path.join(IMG, ".ordenes-conversiones.txt"), os.path.join(IMG, ".res-conversiones.txt"))
        print("conversiones", {k: v[1:] for k, v in res_conv.items()}, flush=True)
        for criterio in (FINAL, VACIA):
            lote = []
            for c in casos:
                cadenas = c["si"] + c["no"]
                if "original" in c and criterio == FINAL:
                    lote.append((f"{DIR_APGIC}/{c['id']}-original.jff", f"{IMG}/ap-gic-{c['id']}-original.png", cadenas))
                if c["ap"].criterio == criterio:
                    lote.append((f"{DIR_APGIC}/{c['id']}.jff", f"{IMG}/ap-gic-{c['id']}-ap.png", cadenas))
                if criterio == FINAL:
                    sin_l = [w for w in cadenas if w]
                    lote.append((f"{DIR_APGIC}/{c['id']}-gic.jff", f"{IMG}/ap-gic-{c['id']}-gic.png", sin_l))
                    lote.append((f"{DIR_APGIC}/{c['id']}-jflap-gic.jff", f"{IMG}/ap-gic-{c['id']}-jflap-gic.png", sin_l))
            if criterio == FINAL:
                for c in gics:
                    cadenas = c["si"] + c["no"]
                    lote.append((f"{DIR_GICAP}/{c['id']}.jff", f"{IMG}/gic-ap-{c['id']}-gic.png", [w for w in cadenas if w]))
                    # 378 y 380: con una cadena rechazada JFLAP no termina (ciclo λ o recursión izquierda)
                    ap_cad = c["si"] if c["id"] in ("378", "380") else cadenas
                    lote.append((f"{DIR_GICAP}/{c['id']}-jflap-ap.jff", f"{IMG}/gic-ap-{c['id']}-ap.png", ap_cad))
            cap = ("Captura", [f"{a}\t{b}\t" + "\x1f".join(w) for a, b, w in lote], [f"-Daceptacion={criterio}"])
            res = jflap(cap, os.path.join(IMG, f".multiples-{criterio}.txt"), os.path.join(IMG, f".res-multiples-{criterio}.txt"), 20000)
            for ruta, png, cadenas in lote:
                estado, texto = (res.get(ruta, ["FALTA", ""]) + [""])[:2]
                datos[os.path.basename(png)[:-4]] = {"jff": os.path.relpath(ruta, RAIZ), "estado": estado,
                                                     "cadenas": cadenas, "veredictos": veredictos(texto)}
        for k, v in res_conv.items():
            ruta, orden = k.split("|")
            datos[f"conversion-{orden}-{os.path.basename(ruta)[:-4]}"] = {"estado": v[1], "detalle": v[2] if len(v) > 2 else ""}
        os.makedirs(os.path.dirname(DATOS), exist_ok=True)
        json.dump(datos, open(DATOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ------------------------------------------------------------------ comprobaciones con lo exportado por JFLAP
    for c in casos:
        ruta = os.path.join(DIR_APGIC, f"{c['id']}-jflap-gic.jff")
        if os.path.exists(ruta):
            gj = Gramatica.de_jff(ruta)
            dif = [w for w in palabras(c["alfabeto"], min(c["n"], 8)) if w and gj.pertenece(w) != c["ap"].acepta(w)]
            c["jflap_gic"] = (gj, dif)
            print("JFLAP GIC", c["id"], len(gj.producciones), "diferencias", dif[:5])
    for c in gics:
        ruta = os.path.join(DIR_GICAP, f"{c['id']}-jflap-ap.jff")
        if os.path.exists(ruta):
            aj = leer_ap_jflap(ruta)
            c["jflap_ap"] = aj
            c["iguales"] = set(aj.transiciones) == set(c["conv"].automata.transiciones)
            print("JFLAP AP", c["id"], "mismas transiciones:", c["iguales"])

    escribir_docs(casos, gics, datos)


# ======================================================================== Markdown
def resultado_jflap(datos, clave, w):
    d = datos.get(clave)
    if not d or w not in d["cadenas"] or len(d["veredictos"]) != len(d["cadenas"]):
        return "—"
    return d["veredictos"][d["cadenas"].index(w)]


def md_original(c):
    """Ejemplo de clase: el AP original del kit frente al normalizado (lámina 218)."""
    if "original" not in c:
        return []
    o, ap = c["original"], c["ap"]
    filas = []
    for k in (5, 6):
        t_o, t_n = o.transiciones[k - 1], ap.transiciones[k - 1]
        filas.append(f"| {chip(k)} | {t_o.origen} → {t_o.destino} | `{t_o.etiqueta}` | `{t_n.etiqueta}` |")
    return ["**Original y normalizado (lámina 218).** El kit trae dos archivos que sólo difieren en las dos transiciones a "
            "$q_2$; ninguna consume entrada:", "",
            "| # | Arista | `01_ADP_original.jff` | `02_ADP_normalizado.jff` |", "|---:|---|---|---|", *filas,
            "| | Configuración final | $(q_2, \\lambda, Z)$ | $(q_2, \\lambda, \\lambda)$ |", "",
            "El original acepta por estado final y deja $Z$; el normalizado lo retira, así que acepta el mismo lenguaje por "
            "estado final y por pila vacía. Se comprobó con el software que el original (por estado final) y el normalizado "
            f"(por pila vacía) aceptan las mismas palabras de longitud ≤ {c['n']}. El normalizado ya cumple lo que pide "
            "*Convert to Grammar* de JFLAP (un solo estado final, al que se entra al retirar $Z$, y transiciones que retiran "
            "un símbolo y apilan cero o dos), así que se convirtió tal cual.", "",
            f"![AP original del kit (`{c['id']}-original.jff`): acepta por estado final y deja Z en la pila.]"
            f"(../../evidencias/practica7/diagramas/ap-gic-{c['id']}-original.png)", "",
            f"![Multiple Run del AP original del kit en JFLAP (estado final).](../../evidencias/practica7/jflap/ap-gic-{c['id']}-original.png)", ""]


def md_gramatica_laminas(c):
    """Lo que dicen las láminas de la gramática que sale de la construcción."""
    if c["id"] == "clase":
        return ["Es exactamente la tabla de la lámina 219 («Las seis reglas del kit llegan a $a^nb^n$»): $[I Z q_2]$ da el "
                "primer par o el caso vacío, $[q_0 Y q_1]$ los pares interiores y la primera $b$, $[q_1 Y q_1]$ cancela una "
                "$Y$ y $[q_1 Z q_2]$ es el vaciado al cierre. La gramática equivalente más corta que dan las láminas, "
                "$S \\to aSb \\mid \\lambda$, genera lo mismo que el AP en todas las palabras de longitud "
                f"≤ {c['n']} (comprobado con el software); es la que se convierte de vuelta a AP en el Ejercicio 1.2.", ""]
    if c["id"] == "368":
        inutiles = ", ".join(f"`{v}`" for v in c["inutiles"])
        nombres = ", ".join(f"{k} = `{v}`" for k, v in G368_NOMBRES.items())
        return [f"Las 22 producciones incluyen las dos iniciales, como dice la lámina 238. Las variables que no generan "
                f"cadenas terminales son {inutiles}, las mismas que señala la lámina. Con los nombres de esa lámina "
                f"({nombres}), la gramática abreviada es:", "", "```text", G368_LAMINAS, "```", "",
                f"y genera lo mismo que el AP en todas las palabras de longitud ≤ {c['n']} (comprobado con el software).", ""]
    return []


def md_paralelo(c, w):
    """Lámina 239: cada transición del AP junto a la producción que la representa."""
    ap, g = c["ap"], c["conv"].gramatica
    numero = {t: i for i, t in enumerate(ap.transiciones, 1)}
    camino = ap.explorar(w).camino
    der = g.derivacion(w)
    filas = ["| Paso | Transición | Configuración del AP | Forma sentencial |", "|---:|---|---|---|"]
    for k, (t, conf) in enumerate(camino):
        forma = der[k + 1][0] if k + 1 < len(der) else ""
        filas.append(f"| {k} | " + (f"{chip(numero[t])} `{t.etiqueta}`" if t else "inicial") +
                     f" | {conf.texto(w)} | `{forma}` |")
    return [f"**{md_w(w)} en paralelo (lámina 239).** Cada transición del recorrido aceptado del AP corresponde a una "
            "producción de la derivación más a la izquierda en la gramática de tripletas. El paso 0 usa la regla inicial "
            "$S \\to [AZB]$ (en las láminas, $[A\\alpha_0B]$):", "", "\n".join(filas), "",
            "Derivación completa: " + " ⇒ ".join(f"`{f}`" for f, _ in der), ""]


def md_control(c):
    """Lámina 240: 010101 lo rechaza el AP, pero una copia errónea de una producción lo genera."""
    ap = c["ap"]
    e = c["erronea"]
    sobran = ", ".join(md_w(w) for w in c["sobran"])
    faltan = ", ".join(md_w(w) for w in c["faltan"])
    return ["**010101: un control que detecta el error (lámina 240).** El AP rechaza `010101`: después de la transición 7 "
            "queda en $(A, 01, 01)$ y no hay transición para leer 0 con 0 en la cima. La gramática de tripletas tampoco lo "
            "genera:", "", recorrido_md(ap, "010101"), "",
            "La transición 7, $\\delta(B, 1, 0) \\ni (A, 01)$, con $r = B$ y $q = B$ aporta `[B0B] → 1 [A0B] [B1B]`. Si al "
            "copiarla se escribe el estado de llegada de la transición a la izquierda y no al principio de la primera "
            "tripleta, queda `[B0A] → 1 [B0B] [B1B]`. Con ese único cambio en las 22 producciones, la gramática sí genera "
            "`010101`:", "", " ⇒ ".join(f"`{f}`" for f, _ in e.derivacion("010101")), "",
            f"Entre las palabras de longitud ≤ 8, la gramática con el error genera {sobran}, que el AP rechaza, y deja "
            f"de generar {faltan}, que el AP acepta. La comprobación con cadenas que el AP rechaza es la que descubre el error.", ""]


def escribir_docs(casos, gics, datos):
    s = ["# Ejercicio 1.1. De un autómata de pila a una gramática", "",
         "**Construcción** (Hopcroft et al., 2007, teorema 6.14). La variable $[pXq]$ genera las palabras con las que el AP "
         "pasa del estado $p$ al $q$ retirando $X$ de la cima sin tocar lo que hay debajo. La regla inicial es "
         "$S \\to [q_0 Z p]$ para todo estado $p$. Una transición $\\delta(q, a, X) \\ni (r, Y_1 \\cdots Y_k)$ aporta "
         "$[q X r_k] \\to a\\,[r Y_1 r_1][r_1 Y_2 r_2] \\cdots [r_{k-1} Y_k r_k]$ para toda elección de estados $r_1, \\dots, r_k$; "
         "si $k = 0$, aporta $[q X r] \\to a$. La construcción supone que el AP acepta **por pila vacía** y que cada "
         "transición retira **exactamente un símbolo**. Si no es así, primero se normaliza:",
         "",
         "- **Criterio.** Si el AP acepta por estado final, se construye uno equivalente por pila vacía (teorema 6.11): estado "
         "inicial nuevo $p_0$ que pone $Z$ sobre un fondo nuevo $X$, y desde cada estado final transiciones λ a $v_0$, que vacía "
         "toda la pila. El fondo nuevo evita que el AP original acepte por vaciar la pila en un estado no final.",
         "- **Retiros.** Una transición que no retira nada (λ en la cima) se cambia por una por cada símbolo $Y$ de la pila "
         "que retira $Y$ y apila $\\gamma Y$.",
         "",
         "Las transiciones se numeran y colorean; cada producción lleva el número y el color de la transición que la aporta. "
         "Después se quitan los símbolos inútiles (variables que no generan ninguna cadena terminal o que no se alcanzan "
         "desde $S$), que en esta construcción son la mayoría. Todo lo calcula `src/nucleo/gramatica.py` (`ap_a_gramatica`), "
         "la misma función que usa el software.",
         "",
         "**Comprobación con JFLAP.** *Convert → Convert to Grammar* exige un AP con un solo estado final, al que se entra al "
         "retirar el fondo $Z$, y transiciones que retiran un símbolo y apilan cero o dos. Para cada caso se preparó esa copia "
         "(`*-jflap.jff`), JFLAP construyó y exportó su gramática (`*-jflap-gic.jff`, ya sin las producciones inútiles) y se "
         "corrieron las mismas cadenas en el AP, en la gramática del software y en la de JFLAP. *Multiple Brute Force Parse* "
         "no evalúa la cadena vacía; λ se comprobó con *Multiple Run* en el AP y con el analizador del software.", ""]
    for c in casos:
        ap, conv, g = c["ap"], c["conv"], c["conv"].compacta
        s += [f"## {c['titulo']}", "", f"**Lenguaje:** {c['lenguaje']}. {c['descripcion']}", "",
              f"![Diagrama de {c['id']} con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-{c['id']}.png)",
              "", f"Aceptación por **{CRIT[ap.criterio]}**.", "", tabla_trans(ap, c["numeros"]), ""]
        s += md_original(c)
        s += ["**Normalización.** " + " ".join(conv.pasos_normalizacion), ""]
        s += ["**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización "
              "van sin número):", "", "| # | Transición normalizada | Producciones |", "|---|---|---|"]
        for a in conv.aportaciones:
            k = c["numeros"].get(a.original) if a.original else None
            num = chip(k) if k else "aux."
            t = a.transicion
            prods = "<br>".join(f"`{p.texto}`" for p in a.producciones[:6])
            if len(a.producciones) > 6:
                prods += f"<br>… ({len(a.producciones)} en total)"
            s.append(f"| {num} | δ({t.origen}, {t.lee or 'λ'}, {t.retira}) ∋ ({t.destino}, {t.apila or 'λ'}) | {prods} |")
        s += ["", "Regla inicial: " + ", ".join(f"`{p.texto}`" for p in conv.iniciales) + ".", "",
              f"**Gramática simplificada.** Al quitar los símbolos inútiles, de {len(conv.completa.producciones)} producciones "
              f"quedan {len(conv.gramatica.producciones)}; el símbolo inicial es $S$:", "", "```text", conv.gramatica.texto(), "```", "",
              "**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se "
              "menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. "
              f"El lenguaje no cambia; quedan {len(g.producciones)} producciones:", "", "```text", g.texto(), "```", ""]
        s += md_gramatica_laminas(c)
        renombre = ", ".join(f"{v} = {k}" for k, v in c["nombres"].items() if k != v)
        s += [f"Con letras (como la guarda `{c['id']}-gic.jff`; {renombre}):", "", "```text", c["letras"].texto(), "```", ""]
        if "jflap_gic" in c:
            gj, dif = c["jflap_gic"]
            s += [f"La gramática que exportó JFLAP tiene {len(gj.producciones)} producciones (con otros nombres de variables) y "
                  f"genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ {min(c['n'], 8)}"
                  + (": coinciden." if not dif else f"; difieren en {', '.join(dif[:5])}."), "",
                  *([f"Son las seis reglas de la lámina 219 con letras: `{gj.texto().replace(chr(10), '`, `')}`, donde "
                     "S = [IZq2], E = [q0Yq1], A = [q1Zq2] y M = [q1Yq1].", ""] if c["id"] == "clase" else []),
                  f"![Convert to Grammar de JFLAP sobre la copia normalizada de {c['id']}, con todas las producciones mostradas.]"
                  f"(../../evidencias/practica7/jflap/ap-gic-{c['id']}-convertir.png)", ""]
        filas = []
        for w in c["si"] + c["no"]:
            filas.append((w, ["acepta" if ap.acepta(w) else "rechaza", "genera" if g.pertenece(w) else "no genera",
                              resultado_jflap(datos, f"ap-gic-{c['id']}-ap", w), resultado_jflap(datos, f"ap-gic-{c['id']}-gic", w),
                              resultado_jflap(datos, f"ap-gic-{c['id']}-jflap-gic", w)]))
        s += ["**Mismas cadenas en los modelos** (la «GIC del software» es la forma compacta).", "",
              tabla_resultados(["AP (software)", "GIC (software)", "AP (JFLAP)", "GIC del software (JFLAP)", "GIC de JFLAP (JFLAP)"], filas),
              "", f"Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ {c['n']}.", "",
              f"![Multiple Run del AP de {c['id']} en JFLAP.](../../evidencias/practica7/jflap/ap-gic-{c['id']}-ap.png)", "",
              f"![Multiple Brute Force Parse de la gramática del software ({c['id']}-gic.jff).](../../evidencias/practica7/jflap/ap-gic-{c['id']}-gic.png)", ""]
        w = c.get("ejemplo") or next(x for x in c["si"] if len(x) >= 2)
        if c["id"] == "368":
            s += md_paralelo(c, w) + md_control(c)
            continue
        s += [f"**Derivación de {md_w(w)}** en la forma compacta:", "", derivacion_md(g, w), "",
              f"**Recorrido de {md_w(w)}** en el AP" + (" normalizado" if "original" in c else "") + ":", "", recorrido_md(ap, w), ""]
        if "original" in c:
            s += [f"**Recorrido de {md_w(w)}** en el AP original (lámina 99; termina en $q_2$ con $Z$ en la pila):", "",
                  recorrido_md(c["original"], w), ""]
    open(os.path.join(DOCS, "01-ap-a-gic.md"), "w", encoding="utf-8").write("\n".join(s))

    s = ["# Ejercicio 1.2. De una gramática a un autómata de pila", "",
         "**Construcción** (la de JFLAP, *Convert CFG to PDA (LL)*; Hopcroft et al., 2007, teorema 6.13). Tres estados:", "",
         "1. **Transición inicial** $q_0 \\xrightarrow{\\lambda,\\ Z/SZ} q_1$: pone la variable inicial sobre el fondo.",
         "2. **Una transición por producción** $A \\to \\beta$: $q_1 \\xrightarrow{\\lambda,\\ A/\\beta} q_1$ sustituye la "
         "variable de la cima por el lado derecho.",
         "3. **Una transición por terminal** $a$: $q_1 \\xrightarrow{a,\\ a/\\lambda} q_1$ empareja la entrada con la cima.",
         "4. **Salida** $q_1 \\xrightarrow{\\lambda,\\ Z/\\lambda} q_2$: cuando sólo queda el fondo, lo retira y entra al "
         "estado final.", "",
         "El AP simula derivaciones más a la izquierda: la pila guarda la parte de la forma sentencial que falta por "
         "producir. Como al llegar a $q_2$ la pila queda vacía, acepta el mismo lenguaje por estado final y por pila vacía "
         "(los reactivos 377 a 380 piden pila vacía). Cada paso lleva el mismo número y color en la tabla y en el diagrama. "
         "El AP lo construye `src/nucleo/gramatica.py` (`a_automata_pila`), y se comprobó que tiene **exactamente las mismas "
         "transiciones** que el que exporta JFLAP. En las tablas, «—» indica una cadena que no se corrió en JFLAP: "
         "*Multiple Brute Force Parse* no evalúa la cadena vacía (λ se comprobó en el AP con *Multiple Run*).", ""]
    for c in gics:
        g, conv, ap = c["g"], c["conv"], c["conv"].automata
        titulo = "Gramática del ejemplo de clase" if c["id"] == "clase" else f"Reactivo {c['id']}"
        s += [f"## {titulo}", "", c["descripcion"], "", "```text", g.texto(), "```", "",
              "| # | Paso | Transición | Qué hace |", "|---:|---|---|---|"]
        for p in conv.pasos:
            t = p.transicion
            s.append(f"| {chip(p.numero)} | {p.origen} | {t.origen} → {t.destino}: `{t.etiqueta}` | {p.explicacion} |")
        s += ["", f"![AP de {c['id']} con las transiciones numeradas y coloreadas como en la tabla.]"
                  f"(../../evidencias/practica7/diagramas/gic-ap-{c['id']}.png)", ""]
        if "jflap_ap" in c:
            s += [("JFLAP construyó un AP con **las mismas transiciones**." if c["iguales"] else
                   "**El AP de JFLAP tiene transiciones distintas** (ver la captura)."), "",
                  f"![Convert CFG to PDA (LL) de JFLAP para {c['id']}, con todas las transiciones creadas.]"
                  f"(../../evidencias/practica7/jflap/gic-ap-{c['id']}-convertir.png)", ""]
        filas = []
        for w in c["si"] + c["no"]:
            filas.append((w, ["genera" if g.pertenece(w) else "no genera", ap.explorar(w).resultado,
                              resultado_jflap(datos, f"gic-ap-{c['id']}-gic", w), resultado_jflap(datos, f"gic-ap-{c['id']}-ap", w)]))
        s += ["**Mismas cadenas en los dos modelos.**", "",
              tabla_resultados(["GIC (software)", "AP (software)", "GIC (JFLAP)", "AP de JFLAP (JFLAP)"], filas), ""]
        if c["id"] in ("378", "380"):
            s += ["En JFLAP el AP sólo se corrió con las cadenas aceptadas: con una rechazada, " +
                  ("el ciclo de transiciones λ de $S \\to E$ y $E \\to S$" if c["id"] == "378" else
                   "la recursión izquierda $S \\to S0$, que apila sin consumir entrada,") +
                  " hace que JFLAP explore sin fin. El software sí da un resultado concluyente: descarta las configuraciones "
                  "repetidas y poda las que ya tienen en la pila más símbolos de los que quedan por leer.", ""]
        s += [f"![Multiple Brute Force Parse de la gramática {c['id']}.](../../evidencias/practica7/jflap/gic-ap-{c['id']}-gic.png)", "",
              f"![Multiple Run del AP que exportó JFLAP para {c['id']}.](../../evidencias/practica7/jflap/gic-ap-{c['id']}-ap.png)", ""]
        w = c.get("ejemplo") or next(x for x in c["si"] if len(x) >= 2)
        s += [f"**Derivación de {md_w(w)}:** " + derivacion_md(g, w), "", f"**Recorrido de {md_w(w)}** en el AP:", "",
              recorrido_md(ap, w), ""]
        if c["id"] == "clase":
            ap_clase, g_clase = casos[0]["original"], casos[0]["conv"].gramatica
            filas = [(w, ["acepta" if ap_clase.acepta(w) else "rechaza", "genera" if g_clase.pertenece(w) else "no genera",
                          ap.explorar(w).resultado]) for w in ["", "ab", "aabb", "abab", "aabbab"]]
            s += ["**Los tres modelos del ejemplo de clase** (AP original del kit, gramática de tripletas del Ejercicio 1.1 y AP "
                  "construido desde $S \\to aSb \\mid \\lambda$). El enunciado pide que acepten λ, `ab` y `aabb` y rechacen "
                  "`abab` y `aabbab`:", "",
                  tabla_resultados(["AP original", "GIC de tripletas", "AP desde la GIC"], filas), "",
                  "El kit de la lámina 168 dibuja el mismo AP con los estados $I$, $M$ y $F$; aquí se llaman $q_0$, $q_1$ y "
                  "$q_2$, como los nombra JFLAP.", ""]
    open(os.path.join(DOCS, "02-gic-a-ap.md"), "w", encoding="utf-8").write("\n".join(s))


if __name__ == "__main__":
    main()
