"""Práctica 6, Ejercicio 1: autómatas de pila de la Lista 5 en JFLAP.

Para cada autómata de ``automatas/practica6/pda/``:

1. lo carga con ``src/nucleo/pila.py`` y comprueba, con todas las palabras hasta cierta longitud, que
   acepta exactamente el lenguaje del ejercicio;
2. elige cinco palabras del lenguaje y cinco que no lo son, y una aceptada y una rechazada para el
   paso a paso;
3. con ``--capturar`` ejecuta JFLAP 7.1 (Multiple Run y Step by State con Trace) y guarda las capturas
   en ``evidencias/practica6/jflap/``;
4. guarda lo que respondió JFLAP en ``tests/datos/jflap_p6.json`` (lo usan las pruebas para comparar
   el software con JFLAP) y escribe ``docs/practica6/01-automatas-pila.md``.

Uso: python3 herramientas/p6_pilas.py [--capturar]   (desde la raíz del repositorio)
"""
from __future__ import annotations

import itertools
import json
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from nucleo.pila import FINAL, VACIA, AutomataPila, SimulacionAP  # noqa: E402

PDA = os.path.join(RAIZ, "automatas", "practica6", "pda")
IMG = os.path.join(RAIZ, "evidencias", "practica6", "jflap")
DATOS = os.path.join(RAIZ, "tests", "datos", "jflap_p6.json")
DOC = os.path.join(RAIZ, "docs", "practica6", "01-automatas-pila.md")
CAP = os.environ.get("TC_CAPTURAS", os.path.join(RAIZ, "herramientas", "capturas-jflap"))


def bloques(w, patron):
    return re.fullmatch(patron, w)


def p345(w):
    return bloques(w, "0*1*") is not None and w.count("0") == w.count("1")


def p346(w):
    m = bloques(w, "(a*)(b*)(c*)")
    return m is not None and (len(m[1]) == len(m[2]) or len(m[2]) == len(m[3]))


def p348(w):
    d = 0
    for c in w:
        d += 1 if c == "0" else -1
        if d < 0:
            return False
    return True


def p349(w):
    m = bloques(w, "(a*)(b*)(c*)")
    return m is not None and len(m[1]) + len(m[2]) == len(m[3])


def p357(w):
    m = bloques(w, "(a+)(b+)(a+)")
    return m is not None and len(m[1]) == len(m[3])


def p358(w):
    m = bloques(w, "(a+)(b+)")
    return m is not None and 2 * len(m[1]) == len(m[2])


def p359(w):
    m = bloques(w, "(a+)(b+)(c+)")
    return m is not None and len(m[1]) == len(m[2])


def p361(w):
    m = bloques(w, "(a*)(b*)")
    return m is not None and len(m[2]) < len(m[1])


# id, lenguaje (Markdown), criterio, alfabeto, predicado, longitud máxima de la comprobación, diseño
CATALOGO = [
    ("345", r"$L = \{0^n1^n : n \ge 0\}$", FINAL, "01", p345, 12,
     "Se apila una $X$ por cada 0; cada 1 retira una $X$. Si al terminar se ve otra vez el fondo $Z$, hubo tantos 1 "
     "como 0 y una transición λ lleva al estado final $q_2$. La transición λ directa de $q_0$ a $q_2$ acepta λ ($n = 0$)."),
    ("346", r"$L = \{a^ib^jc^k : i = j \text{ o } j = k\}$", FINAL, "abc", p346, 8,
     "El autómata adivina con una transición λ cuál igualdad va a comprobar. **Rama $i = j$** ($q_1$–$q_3$): apila una "
     "$A$ por cada $a$ y retira una por cada $b$; al ver $Z$ pasa a $q_3$, que lee las $c$ sin tocar la pila. "
     "**Rama $j = k$** ($q_4$–$q_7$): lee las $a$ sin apilar, apila una $B$ por cada $b$ y retira una por cada $c$; al ver "
     "$Z$ pasa a $q_7$. Ningún autómata determinista reconoce este lenguaje: hay que elegir la rama antes de leer."),
    ("347", r"cadenas sobre $\{0,1\}$ con el doble de ceros que de unos", FINAL, "01",
     lambda w: w.count("0") == 2 * w.count("1"), 12,
     "Sea $d = |w|_0 - 2|w|_1$ en el prefijo leído; la palabra está en $L$ si $d = 0$ al final. La pila guarda $|d|$ con "
     "el signo en el símbolo: $P$ si sobran ceros y $N$ si faltan. Un 0 suma 1 (apila $P$ o retira $N$). Un 1 resta 2: "
     "con $N$ o $Z$ en la cima apila dos $N$; con $P$ retira una y el estado auxiliar $q_1$ resta la segunda unidad "
     "(retira otra $P$, o apila una $N$ si ya no quedaban). Con $Z$ al final ($d = 0$) se acepta en $q_2$."),
    ("348", r"$L = \{w : \text{todo prefijo de } w \text{ tiene al menos tantos 0 como 1}\}$", FINAL, "01", p348, 12,
     "La pila cuenta cuántos ceros sobran: cada 0 apila $X$ y cada 1 retira una. Si llega un 1 con $Z$ en la cima, ese "
     "prefijo tiene más unos que ceros y no hay transición: el autómata se bloquea. Como la condición es sobre todos los "
     "prefijos, el único estado es final: se acepta toda palabra que se pueda leer completa."),
    ("349", r"$L = \{a^nb^mc^{n+m} : n, m \ge 0\}$", FINAL, "abc", p349, 9,
     "Se apila una $X$ por cada $a$ ($q_0$) y por cada $b$ ($q_1$); cada $c$ retira una ($q_2$). Las transiciones λ "
     "pasan de una zona a la siguiente sin tocar la pila. Al ver $Z$ se acepta en $q_3$."),
    ("350b", r"$L = \{\omega_1\omega_2 : |\omega_1| = |\omega_2|,\ \omega_1 \ne \omega_2^R\}$", FINAL, "01",
     lambda w: len(w) % 2 == 0 and w != w[::-1], 10,
     "Con mitades de la misma longitud, $\\omega_1 = \\omega_2^R$ equivale a que $w$ sea un palíndromo de longitud par; "
     "$L$ son las palabras de longitud par que no son palíndromos. El autómata apila la primera mitad ($p_0$), adivina "
     "la mitad con una transición λ a $p_1$ y compara cada símbolo con la cima; al primer desacuerdo pasa a $p_2$, donde "
     "sólo retira un símbolo por cada símbolo leído. Acepta en $p_3$ si llegó al fondo después de un desacuerdo. "
     "(Con la lectura literal del enunciado, sin igualdad de longitudes, $L = \\Sigma^+$; ver la Tarea 5.)"),
    ("351", r"$L = \{ab(ab)^nb(ba)^n : n \ge 0\}$", FINAL, "ab",
     lambda w: any(w == "ab" + "ab" * n + "b" + "ba" * n for n in range(8)), 19,
     "Se lee el prefijo $ab$ ($q_0 \\to q_1 \\to q_2$). Cada bloque $ab$ apila una $X$ ($q_2 \\to q_3 \\to q_2$). La $b$ "
     "central lleva a $q_4$. Cada bloque $ba$ retira una $X$ ($q_4 \\to q_5 \\to q_4$). Al ver $Z$ en $q_4$ los bloques "
     "coinciden y se acepta en $q_6$."),
    ("357", r"$L = \{a^nb^ma^n : m, n \ge 1\}$, por pila vacía", VACIA, "ab", p357, 11,
     "Se apila una $A$ por cada $a$ inicial; las $b$ no cambian la pila pero exigen una $A$ en la cima (así $n \\ge 1$); "
     "cada $a$ final retira una $A$. Cuando queda $Z$, la transición $\\lambda, Z/\\lambda$ vacía la pila."),
    ("358", r"$L = \{a^nb^{2n} : n \ge 1\}$, por pila vacía", VACIA, "ab", p358, 15,
     "Cada $a$ apila dos $A$ y cada $b$ retira una. Al ver $Z$ después de las $b$ se vacía la pila."),
    ("359", r"$L = \{a^mb^mc^n : m, n \ge 1\}$, por pila vacía", VACIA, "abc", p359, 9,
     "Se comparan las $a$ con las $b$ como en $a^mb^m$; luego se leen las $c$ (al menos una) sin tocar la pila y al "
     "final $\\lambda, Z/\\lambda$ la vacía."),
    ("360", r"$L = \{a^nb^ma^n : m, n \ge 1\}$, por estado final", FINAL, "ab", p357, 11,
     "El mismo autómata de 357, pero al ver $Z$ en $q_2$ pasa al estado final $q_3$ sin vaciar la pila."),
    ("361b", r"$L = \{a^mb^n : n < m\}$, por pila vacía", VACIA, "ab", p361, 11,
     "Se apila una $A$ por cada $a$ y cada $b$ retira una. Al terminar debe quedar al menos una $A$: la transición "
     "$\\lambda, A/\\lambda$ a $q_2$ exige ver una $A$ en la cima, y en $q_2$ se vacía el resto de la pila."),
    ("361c", r"$L = \{a^mb^n : n < m\}$, por estado final", FINAL, "ab", p361, 11,
     "Igual que 361b, pero con $\\lambda, A/A$ al estado final $q_2$ cuando todavía queda una $A$."),
]


def palabras(alfabeto, n):
    for k in range(n + 1):
        for t in itertools.product(alfabeto, repeat=k):
            yield "".join(t)


def esparcir(lista, k=5):
    if len(lista) <= k:
        return list(lista)
    paso = (len(lista) - 1) / (k - 1)
    return [lista[round(i * paso)] for i in range(k)]


def preparar(clave, criterio, alfabeto, pred, n):
    A = AutomataPila.de_jff(os.path.join(PDA, f"lista5-{clave}.jff"), criterio)
    si, no = [], []
    for w in palabras(alfabeto, n):
        acepta = A.acepta(w)
        assert acepta == pred(w), (clave, w, acepta)
        (si if acepta else no).append(w)
    cortas_si = [w for w in si if len(w) <= 8]
    if len(cortas_si) < 5:                      # lenguajes escasos: se toman las más cortas que haya
        cortas_si = si[:5]
    cortas_no = [w for w in no if 1 <= len(w) <= 7]
    elegidas_si = esparcir(cortas_si)
    # paso a paso: una aceptada de longitud intermedia que use varios símbolos, y la rechazada (de hasta
    # 7 símbolos) cuyo recorrido avanza más antes de atorarse
    candidatas = sorted((w for w in cortas_si if w), key=lambda w: (-len(set(w)), abs(len(w) - 6), w))
    aceptada = candidatas[0]
    rechazada = max(cortas_no, key=lambda w: (A.explorar(w).camino[-1][1].leidos, len(A.explorar(w).camino), -len(w), w))
    elegidas_no = esparcir([w for w in cortas_no if w != rechazada], 4) + [rechazada]
    return A, elegidas_si, elegidas_no, aceptada, rechazada


def capturar(trabajos):
    os.makedirs(IMG, exist_ok=True)
    resultados = {}
    for criterio in (FINAL, VACIA):
        lote = [t for t in trabajos if t["criterio"] == criterio]
        if not lote:
            continue
        lista = os.path.join(IMG, f".multiples-{criterio}.txt")
        with open(lista, "w", encoding="utf-8") as f:
            for t in lote:
                f.write(f"{t['jff']}\t{IMG}/lista5-{t['id']}-multiple.png\t" + "\x1f".join(t["si"] + t["no"]) + "\n")
        res_m = os.path.join(IMG, f".res-multiples-{criterio}.txt")
        subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", "java", f"-Daceptacion={criterio}", "-cp",
                        f"{CAP}/JFLAP7.1.jar{os.pathsep}{CAP}/build", "Captura", lista, res_m, "20000"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1200)
        ordenes = os.path.join(IMG, f".pasos-{criterio}.txt")
        with open(ordenes, "w", encoding="utf-8") as f:
            for t in lote:
                for tipo in ("aceptada", "rechazada"):
                    p = t["pasos"][tipo]
                    f.write(f"pasoap\t{t['jff']}\t{IMG}/lista5-{t['id']}-{tipo}.png\t{p['cadena']}\t{p['n']}\n")
        res_p = os.path.join(IMG, f".res-pasos-{criterio}.txt")
        subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", "java", f"-Daceptacion={criterio}", "-cp",
                        f"{CAP}/JFLAP7.1.jar{os.pathsep}{CAP}/build", "Especial", ordenes, res_p],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1200)
        for linea in open(res_m, encoding="utf-8"):
            ruta, estado, texto = (linea.rstrip("\n").split("\t") + ["", ""])[:3]
            resultados[os.path.basename(ruta)[7:-4] + ":multiple"] = (estado, re.findall("Accept|Reject", texto))
        for linea in open(res_p, encoding="utf-8"):
            ruta, estado, texto = (linea.rstrip("\n").split("\t") + ["", ""])[:3]
            datos = dict(re.findall(r"(\w+)=(\S*)", texto))
            resultados[os.path.basename(ruta)[:-4]] = (estado, datos)
    recortar_trazas()
    return resultados


def recortar_trazas():
    """La ventana Trace de JFLAP es alta; se recorta el espacio vacío de abajo."""
    from PIL import Image
    for f in os.listdir(IMG):
        if f.endswith("-traza.png"):
            ruta = os.path.join(IMG, f)
            im = Image.open(ruta).convert("L")
            w, h = im.size
            zona = im.crop((10, 0, w - 30, h - 6))          # sin bordes ni barra de desplazamiento
            filas = [y for y in range(zona.height) if min(zona.crop((0, y, zona.width, y + 1)).getdata()) < 120]
            if filas and filas[-1] + 24 < h:
                Image.open(ruta).crop((0, 0, w, filas[-1] + 24)).save(ruta)


def componer():
    """Une la ventana de Step by State y la de Trace en una sola imagen (para el documento y el reporte)."""
    from PIL import Image
    for f in sorted(os.listdir(IMG)):
        if not f.endswith("-traza.png"):
            continue
        ventana = Image.open(os.path.join(IMG, f.replace("-traza.png", ".png"))).convert("RGB")
        traza = Image.open(os.path.join(IMG, f)).convert("RGB")
        alto = ventana.height
        traza = traza.resize((round(traza.width * alto / traza.height), alto)) if traza.height > alto else traza
        lienzo = Image.new("RGB", (ventana.width + 16 + traza.width, alto), "white")
        lienzo.paste(ventana, (0, 0))
        lienzo.paste(traza, (ventana.width + 16, 0))
        lienzo.save(os.path.join(IMG, f.replace("-traza.png", "-paso.png")))


# ---------------------------------------------------------------- documento
def md_cadena(w):
    return f"`{w}`" if w else "λ"


def md_pila(p):
    return f"`{p}`" if p else "λ"


def tabla_transiciones(A):
    filas = ["| # | Origen | Lee | Retira | Destino | Apila |", "|---:|---|---|---|---|---|"]
    for i, t in enumerate(A.transiciones, 1):
        filas.append(f"| {i} | {t.origen} | {t.lee or 'λ'} | {t.retira or 'λ'} | {t.destino} | {t.apila or 'λ'} |")
    return "\n".join(filas)


def tabla_recorrido(A, w):
    e = A.explorar(w)
    numero = {t: i for i, t in enumerate(A.transiciones, 1)}
    filas = ["| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |", "|---:|---|---|---|---|"]
    for k, (t, c) in enumerate(e.camino):
        trans = f"{numero[t]}: {t.etiqueta}" if t else "configuración inicial"
        filas.append(f"| {k} | {c.estado} | {md_cadena(c.pendiente(w))} | {md_pila(c.pila)} | {trans} |")
    return "\n".join(filas), e


def tabla_ramas(A, w):
    s = SimulacionAP(A, w)
    s.completar()
    filas = ["| Paso | Configuraciones activas (estado, pendiente, pila) |", "|---:|---|"]
    for p in s.pasos:
        confs = ", ".join(c.texto(w) for c in p.configuraciones) or "ninguna"
        filas.append(f"| {p.numero} | {confs} |")
    return "\n".join(filas), s


def documento(trabajos, jflap):
    criterio_txt = {FINAL: "estado final", VACIA: "pila vacía"}
    partes = [
        "# Ejercicio 1. Autómatas de pila en JFLAP",
        "",
        "Se diseñaron los autómatas de pila de la sección *Autómatas con pila* de la Lista 5 (ejercicios 345 a 351 y "
        "357 a 361). Convenciones, iguales en JFLAP y en el software:",
        "",
        "- Una transición `a, X ; γ` (en JFLAP) o `a, X/γ` (en este documento) lee `a`, retira `X` del tope y apila `γ`, "
        "cuyo primer símbolo queda en el tope. λ en cualquiera de los tres campos significa que no se lee, no se retira "
        "o no se apila nada.",
        "- La pila se escribe con el tope a la **izquierda**; empieza con el símbolo inicial `Z` (el de JFLAP).",
        "- Criterios: por **estado final** se acepta si se consume la palabra y se termina en un estado de aceptación, "
        "con cualquier pila; por **pila vacía**, si se consume la palabra y la pila queda vacía (los autómatas de "
        "pila vacía no tienen estados finales). JFLAP pregunta el criterio al iniciar cada simulación; en cada captura "
        "se usó el que pide el ejercicio.",
        "- Es no determinista: basta que un recorrido acepte.",
        "",
        "Cada autómata se verificó con `herramientas/p6_pilas.py`, que lo simula con el software del Ejercicio 2 y lo "
        "compara con el lenguaje del ejercicio en **todas** las palabras hasta la longitud indicada. Después se "
        "ejecutó JFLAP 7.1 con cinco palabras del lenguaje y cinco que no lo son (*Input → Multiple Run*) y con una "
        "aceptada y una rechazada paso a paso (*Input → Step by State*, con el botón *Trace* para ver todas las "
        "configuraciones del recorrido). Los `.jff` están en `automatas/practica6/pda/`.",
        "",
        "| Ejercicio | Criterio | Tipo | Estados | Transiciones | Comprobado hasta longitud | JFLAP coincide |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for t in trabajos:
        partes.append(f"| [{t['id']}](#ejercicio-{t['id']}) | {criterio_txt[t['criterio']]} | {t['tipo']} | "
                      f"{len(t['A'].estados)} | {len(t['A'].transiciones)} | {t['n']} | {'sí' if t['coincide'] else 'NO'} |")
    for t in trabajos:
        A = t["A"]
        partes += ["", f"## Ejercicio {t['id']}", "", f"**Lenguaje:** {t['lenguaje']}.", "", f"**Diseño.** {t['diseno']}", ""]
        partes += [r"$$\begin{aligned}&" + r",\quad ".join([
            r"Q = \{" + ", ".join(A.estados) + r"\}",
            r"\Sigma = \{" + ", ".join(A.alfabeto) + r"\}",
            r"\Gamma = \{" + ", ".join(A.alfabeto_pila) + r"\}"]) + r",\\ &" + r",\quad ".join([
            r"q_0 = " + A.inicial,
            r"Z_0 = Z",
            r"F = " + (r"\{" + ", ".join(A.orden(A.finales)) + r"\}" if A.finales else r"\varnothing"),
        ]) + r"\end{aligned}$$", "",
            f"Aceptación por **{criterio_txt[t['criterio']]}**. Es {'determinista' if t['tipo'] == 'APD' else 'no determinista'}.",
            "", tabla_transiciones(A), "",
            f"![Multiple Run de {t['id']} en JFLAP (aceptación por {criterio_txt[t['criterio']]}).]"
            f"(../../evidencias/practica6/jflap/lista5-{t['id']}-multiple.png)", "",
            "| Cadena | Software | JFLAP |", "|---|---|---|"]
        for w, jf in t["jflap"]:
            sw = "Accept" if A.acepta(w) else "Reject"
            partes.append(f"| {md_cadena(w)} | {sw} | {jf} |")
        acc, rech = t["pasos"]["aceptada"], t["pasos"]["rechazada"]
        tabla, _ = tabla_recorrido(A, acc["cadena"])
        partes += ["", f"**Paso a paso de {md_cadena(acc['cadena'])} (aceptada).** Recorrido que acepta, calculado por el "
                   "software:", "", tabla, "",
                   f"![JFLAP con {acc['cadena']}: a la izquierda, Step by State después de {acc['n']} pasos; a la derecha, "
                   f"Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-{t['id']}-aceptada-paso.png)", ""]
        ramas, s = tabla_ramas(A, rech["cadena"])
        tabla, e = tabla_recorrido(A, rech["cadena"])
        partes += [f"**Paso a paso de {md_cadena(rech['cadena'])} (rechazada).** Todas las ramas, paso por paso (cada "
                   "configuración aparece una sola vez):", "", ramas, "",
                   "El recorrido que más avanza en la entrada:", "", tabla, "",
                   f"Se detiene en {e.camino[-1][1].texto(rech['cadena'])}: "
                   + motivo(A, e.camino[-1][1], rech["cadena"]), "",
                   f"![JFLAP con {rech['cadena']}: a la izquierda, Step by State después de {rech['n']} pasos; a la derecha, "
                   f"Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-{t['id']}-rechazada-paso.png)"]
    partes += ["", "## Reproducir", "", "```bash",
               "python3 herramientas/p6_pilas.py              # verifica los autómatas y reescribe este documento",
               "python3 herramientas/p6_pilas.py --capturar   # además, vuelve a tomar las capturas de JFLAP",
               "```", "", "Las respuestas de JFLAP quedan en `tests/datos/jflap_p6.json`; `tests/test_pila_jflap.py` "
               "comprueba que el software da lo mismo.", ""]
    os.makedirs(os.path.dirname(DOC), exist_ok=True)
    with open(DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(partes))


def motivo(A, c, w):
    if c.leidos < len(w):
        return (f"no hay ninguna transición desde {c.estado} que lea `{w[c.leidos]}` (o λ) con "
                f"{md_pila(c.pila[:1]) if c.pila else 'la pila vacía'} en el tope, así que la palabra no se consume completa.")
    if A.criterio == FINAL:
        return f"se consumió la palabra, pero {c.estado} no es estado final y no queda ninguna transición λ aplicable."
    return f"se consumió la palabra, pero la pila no quedó vacía ({md_pila(c.pila)}) y no queda ninguna transición λ aplicable."


def main():
    trabajos = []
    for clave, lenguaje, criterio, alfabeto, pred, n, diseno in CATALOGO:
        A, si, no, aceptada, rechazada = preparar(clave, criterio, alfabeto, pred, n)
        pasos = {"aceptada": {"cadena": aceptada, "n": len(A.explorar(aceptada).camino) - 1},
                 "rechazada": {"cadena": rechazada, "n": len(A.explorar(rechazada).camino) - 1}}
        trabajos.append({"id": clave, "lenguaje": lenguaje, "criterio": criterio, "n": n, "diseno": diseno, "A": A,
                         "tipo": A.tipo, "si": si, "no": no, "pasos": pasos,
                         "jff": os.path.join(PDA, f"lista5-{clave}.jff")})
        print(clave, A.tipo, si, no, aceptada, rechazada, flush=True)

    if "--capturar" in sys.argv:
        res = capturar(trabajos)
        datos = {}
        for t in trabajos:
            estado, veredictos = res.get(f"{t['id']}:multiple", ("FALTA", []))
            cadenas = t["si"] + t["no"]
            assert estado == "OK" and len(veredictos) == len(cadenas), (t["id"], estado, veredictos)
            entrada = {"criterio": t["criterio"], "cadenas": [[w, v] for w, v in zip(cadenas, veredictos)], "pasos": {}}
            for tipo in ("aceptada", "rechazada"):
                estado, info = res[f"lista5-{t['id']}-{tipo}"]
                assert estado == "OK", (t["id"], tipo, info)
                entrada["pasos"][tipo] = {"cadena": t["pasos"][tipo]["cadena"], "pasos": t["pasos"][tipo]["n"],
                                          "estado": info.get("estado"), "resto": info.get("resto", ""),
                                          "pila": info.get("pila", ""), "acepta": info.get("acepta") == "true"}
            datos[t["id"]] = entrada
        os.makedirs(os.path.dirname(DATOS), exist_ok=True)
        with open(DATOS, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    datos = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) else {}
    for t in trabajos:
        d = datos.get(t["id"], {"cadenas": [[w, "?"] for w in t["si"] + t["no"]], "pasos": {}})
        t["jflap"] = [tuple(x) for x in d["cadenas"]]
        if d.get("pasos"):
            t["pasos"] = {k: {"cadena": v["cadena"], "n": v["pasos"]} for k, v in d["pasos"].items()}
        t["coincide"] = all((v == "Accept") == t["A"].acepta(w) for w, v in t["jflap"])
    componer()
    documento(trabajos, datos)
    print("discrepancias:", [t["id"] for t in trabajos if not t["coincide"]])


if __name__ == "__main__":
    main()
