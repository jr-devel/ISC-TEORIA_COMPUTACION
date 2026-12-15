"""Práctica 9, Ejercicio 2 (ampliación): las máquinas de una cinta de las Listas 7 y 8 codificadas para la MTU corregida.

Para cada máquina: su codificación ⟨M⟩, seis entradas y la comparación de la MTU con M directa (veredicto y cinta
final), con el software y con JFLAP 7.1.

* Decisores (393, 394, 395, 405, 406): tres entradas que aceptan y tres que no.
* Máquinas de cálculo (396–401, 404 y 409): aceptan todas las entradas válidas, así que las seis entradas aceptan y
  se compara la cinta final con el resultado esperado.
* Generadores (402 y 403): nunca se detienen; se compara la cinta de M con la de la MTU después de N pasos de M,
  en tres valores de N.
* 407 y 408 son multicinta: la MTU sólo simula máquinas de una cinta (se explica en el documento).

Uso (desde la raíz del repositorio):
    python3 herramientas/p9_listas.py              # corridas con el software y documento 05
    python3 herramientas/p9_listas.py --capturar   # además corre todo en JFLAP 7.1 y toma las capturas
"""

import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from nucleo.turing import BLANCO, MaquinaTuring, mostrar  # noqa: E402
from nucleo.universal import cargar_mtu, cinta_de_m, codificar, ejecutar  # noqa: E402
from p8_catalogo import CATALOGO  # noqa: E402
from p9_mtu import IMG, MTU_C, cinta_jflap, decodificar_cinta2, jflap, partir, recortar, tabla_delta  # noqa: E402

DIR7 = os.path.join(RAIZ, "automatas", "practica8")
DIR8 = os.path.join(RAIZ, "automatas", "practica9", "maquinas")
DOC = os.path.join(RAIZ, "docs", "practica9", "02b-listas-7-8.md")
DATOS = os.path.join(RAIZ, "tests", "datos", "jflap_p9.json")
COLOR = {"origen": "blue", "lee": "red", "escribe": "teal", "destino": "purple", "mueve": "orange"}
# Un color por regla (se repiten cada 12; dos reglas seguidas nunca comparten color)
PALETA = ["1F77B4", "D62728", "2CA02C", "9467BD", "E67E00", "8C564B", "C2188B", "0E8C8C", "6B8E23", "1A237E",
          "B8860B", "455A64"]
ANCHO = 56


def binario(n):
    return bin(n)[2:]


def impares_a_cero(w):
    salida, par = [], True
    for s in w:
        if s == "1":
            salida.append("0" if par else "1")
            par = not par
        else:
            salida.append(s)
    return "".join(salida)


def balanceada(w):
    k = 0
    for s in w:
        k += 1 if s == "(" else -1
        if k < 0:
            return False
    return k == 0


# (clave, lista, Σ, tipo, nombre, entradas, función que da (veredicto, cinta esperada o None), cómo se compara)
MAQUINAS = [
    ("393", 7, "01", "decisor", "Mismo número de 0 y de 1", ["01", "1100", "0110"], ["0", "011", "11010"],
     lambda w: (w.count("0") == w.count("1"), None)),
    ("394", 7, "01", "decisor", "$n$ ceros y $n + 1$ unos", ["1", "011", "10101"], ["1101", "01", "0011"],
     lambda w: (w.count("1") == w.count("0") + 1, None)),
    ("395", 7, "abc", "decisor", "$a^nb^nc^n$", ["", "abc", "aabbcc"], ["aabbc", "abcabc", "acb"],
     lambda w: (w == "a" * (len(w) // 3) + "b" * (len(w) // 3) + "c" * (len(w) // 3), None)),
    ("396", 7, "01", "calculo", "Sumar 100 (4) a un número binario", ["0", "1", "11", "101", "111", "1011"], [],
     lambda w: (True, binario(int(w or "0", 2) + 4))),
    ("397", 7, "01", "calculo", "Sumar 11 (3) a un número binario", ["0", "1", "10", "101", "111", "1011"], [],
     lambda w: (True, binario(int(w or "0", 2) + 3))),
    ("398", 7, "01", "calculo", "$w$ seguida de $w$ al revés", ["", "0", "01", "011", "10", "110"], [],
     lambda w: (True, w + w[::-1])),
    ("399", 7, "1", "calculo", "De unario a binario", ["", "1", "11", "111", "1111", "11111"], [],
     lambda w: (True, binario(len(w)))),
    ("400", 7, "ab", "calculo", "Invertir una cadena", ["", "a", "ab", "abb", "ba", "aab"], [],
     lambda w: (True, w[::-1])),
    ("401", 7, "1", "calculo", "Residuo de $n$ entre 3", ["1", "11", "111", "1111", "11111", "111111"], [],
     lambda w: (True, binario(len(w) % 3))),
    ("402", 7, "a", "generador", "Generador de $a^{2i}$", [], [], None),
    ("403", 7, "01", "generador", "Generador de $\\{0, 1\\}^*$ en orden", [], [], None),
    ("404", 7, "01", "calculo", "Quíntuplas del ejercicio 404", ["1", "11", "101", "1101", "0110", "1011"], [],
     lambda w: (True, impares_a_cero(w))),
    ("405", 7, "1+", "decisor", "Suma en unario", ["11+111", "+11", "1+"], ["", "111", "1+1+1"],
     lambda w: (w.count("+") == 1, "1" * w.count("1") if w.count("+") == 1 else None)),
    ("406", 7, "()", "decisor", "Paréntesis balanceados", ["", "()", "(())"], ["(()", "())()", ")("],
     lambda w: (balanceada(w), None)),
    ("409", 8, "01", "calculo", "Duplicar cada carácter", ["", "0", "1", "01", "10", "0100"], [],
     lambda w: (True, "".join(s + s for s in w))),
]
# Generadores: la cinta de M en la que se compara (la primera vez que M la deja así, con la cabeza donde quede)
PUNTOS = {"402": ["aa#", "aa#aaaa#", "aa#aaaa#aaaaaa#"], "403": ["##0#", "##0#1#", "##0#1#00#"]}
NUMERICAS = {"396", "397", "399", "401"}        # el resultado se compara como número (puede llevar ceros a la izquierda)

IDEA_409 = ("**Idea.** Se recorre la entrada de izquierda a derecha. Cada símbolo se marca ($0 \\to A$, $1 \\to C$) y se "
            "escribe dos veces al final de la cinta con marcas de copia ($x$ por 0, $y$ por 1). Cuando ya no quedan símbolos "
            "sin marcar, se borran los originales, las copias $x$, $y$ se convierten en $0$, $1$ y la cabeza queda al "
            "inicio del resultado. Por ejemplo, $0100$ deja $00110000$.")


def archivo(clave, lista):
    return os.path.join(DIR7 if lista == 7 else DIR8, f"lista{lista}-{clave}.jff")


def cargar(clave, lista, sigma):
    return MaquinaTuring.de_jff(archivo(clave, lista), list(sigma))


# ======================================================================== corridas con el software
def generador_m(m, objetivo, limite=5000):
    """Pasos de M hasta que su cinta (sin blancos de los extremos) es ``objetivo`` por primera vez."""
    c = m.inicio("")
    for n in range(limite):
        if c.cintas[0].contenido.strip(BLANCO) == objetivo:
            return n, c
        c = m.mover(c, m.transicion(c))
    raise RuntimeError(objetivo)


def generador_mtu(mtu, x, n_m, nombres, limite=20_000_000):
    """Corre la MTU hasta que M completó n_m pasos: cada paso de M termina con la transición M6 → C7."""
    c = mtu.inicio(x)
    hechos = pasos = 0
    while hechos < n_m:
        t = mtu.transicion(c)
        c = mtu.mover(c, t)
        pasos += 1
        if t.origen == "M6" and t.destino == "C7":
            hechos += 1
        if pasos > limite:
            raise RuntimeError("límite")
    return pasos, cinta_de_m(c, nombres)


def correr_software(mtu):
    filas = []
    for clave, lista, sigma, tipo, nombre, acepta, rechaza, esperado in MAQUINAS:
        m = cargar(clave, lista, sigma)
        c = codificar(m)
        if tipo == "generador":
            for objetivo in PUNTOS[clave]:
                n, conf = generador_m(m, objetivo)
                k, cinta = generador_mtu(mtu, c.con_entrada(""), n, c.nombres())
                assert cinta == objetivo, (clave, objetivo, cinta)
                filas.append(dict(clave=clave, w="", n=n, objetivo=objetivo, mtu_pasos=k, cinta=cinta, coinciden=True))
                print(clave, objetivo, n, k, flush=True)
            continue
        for w in acepta + rechaza:
            x = c.con_entrada(w)
            r = ejecutar(x, mtu, c.nombres(), limite_mtu=20_000_000, original=m, w=w)
            esp, salida = esperado(w)
            esp = "acepta" if esp else "rechaza"
            assert r.coinciden, (clave, w)
            assert r.universal.resultado == esp == r.directa.resultado, (clave, w, r.universal.resultado, esp)
            cinta = r.directa.cintas[0].strip(BLANCO)
            if salida is not None:
                ok = int(cinta, 2) == int(salida, 2) if clave in NUMERICAS else cinta == salida
                assert ok, (clave, w, cinta, salida)
            filas.append(dict(clave=clave, w=w, esperado=esp, salida=salida, codigo=x, mtu=r.universal.resultado,
                              mtu_pasos=r.universal.pasos, m=r.directa.resultado, m_pasos=r.directa.pasos,
                              cinta=cinta, cinta_mtu=r.cinta_universal, coinciden=r.coinciden))
            print(clave, repr(w), r.universal.resultado, r.universal.pasos, flush=True)
    return filas


# ======================================================================== JFLAP
def correr_jflap(filas):
    lineas = []
    for f in filas:
        if "codigo" in f:
            lineas += [f"{MTU_C}\t{f['codigo']}\t30000000", f"{archivo(f['clave'], lista_de(f['clave']))}\t{f['w']}\t100000"]
    r = jflap("CorrerTM", lineas, "listas-corridas")
    datos, i = {}, 0
    for f in filas:
        if "codigo" not in f:
            continue
        u, mm = r[i], r[i + 1]
        i += 2
        c = codificar(cargar(f["clave"], lista_de(f["clave"]), sigma_de(f["clave"])))
        datos[f"{f['clave']}:{f['w']}"] = dict(
            mtu=dict(resultado=u[2], pasos=int(u[3]), estado=u[4], cinta=decodificar_cinta2(cinta_jflap(u[5], 1)[0], c.nombres())),
            directa=dict(resultado=mm[2], pasos=int(mm[3]), estado=mm[4], cinta=cinta_jflap(mm[5], 0)[0].strip(BLANCO)))
    return datos


def capturas(filas, corridas):
    pasos_mtu, pasos_m, multiples = [], [], []
    for clave, lista, sigma, tipo, nombre, acepta, rechaza, esperado in MAQUINAS:
        mias = [f for f in filas if f["clave"] == clave]
        c = codificar(cargar(clave, lista, sigma))
        if tipo == "generador":
            f = mias[1]                                      # el punto de en medio
            pasos_mtu.append(f"pasotm\t{MTU_C}\t{IMG}/listas-{clave}-mtu.png\t{c.con_entrada('')}\t{f['mtu_pasos']}")
            pasos_m.append(f"pasotm\t{archivo(clave, lista)}\t{IMG}/listas-{clave}-m.png\t\t{f['n']}")
            continue
        clave_pasos = lambda f: corridas.get(f"{clave}:{f['w']}", {}).get("mtu", {}).get("pasos", f["mtu_pasos"])  # noqa: E731
        si = sorted((f for f in mias if f["esperado"] == "acepta"), key=clave_pasos)
        no = sorted((f for f in mias if f["esperado"] == "rechaza"), key=clave_pasos)
        elegidas = [("aceptada", si[0]), ("rechazada", no[0])] if no else [("aceptada", si[0]), ("aceptada2", si[1])]
        for etiqueta, f in elegidas:
            pasos_mtu.append(f"pasotm\t{MTU_C}\t{IMG}/listas-{clave}-mtu-{etiqueta}.png\t{f['codigo']}\t{clave_pasos(f)}")
        multiples.append(f"{archivo(clave, lista)}\t{IMG}/listas-{clave}-multiple.png\t" + "\x1f".join(acepta + rechaza))
    jflap("Especial", pasos_mtu, "listas-pasos-mtu", ("-Despera=0",))
    recortar([ln.split("\t")[2] for ln in pasos_mtu])
    jflap("Especial", pasos_m, "listas-pasos-m", ("-Despera=0",))
    r = jflap("Captura", multiples, "listas-multiples")
    return {fila[0].rsplit("/", 1)[-1][:-4]: fila[2] if len(fila) > 2 else "" for fila in r}


def lista_de(clave):
    return next(d[1] for d in MAQUINAS if d[0] == clave)


def sigma_de(clave):
    return next(d[2] for d in MAQUINAS if d[0] == clave)


# ======================================================================== principal
def main():
    capturar = "--capturar" in sys.argv
    mtu = cargar_mtu(MTU_C)
    filas = correr_software(mtu)
    datos = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) else {}
    if capturar:
        corridas = correr_jflap(filas)
        datos["listas"] = dict(corridas=corridas, multiples=capturas(filas, corridas))
        with open(DATOS, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    escribir_doc(filas, datos.get("listas", {}))


# ======================================================================== documento
def md_w(w):
    return f"`{w}`" if w else "λ"


def tex(s):
    return s.replace("(", "\\texttt{(}").replace(")", "\\texttt{)}")


def color_regla(cod):
    """Cada campo de la regla en su color; los 1 que separan, en gris."""
    campos = cod.split("1")
    partes = [f"\\color{{{COLOR[k]}}}{{\\texttt{{{c}}}}}" for k, c in zip(COLOR, campos)]
    return "$" + "\\color{gray}{\\texttt{1}}".join(partes) + "$"


def color_id(k):
    return f"\\color[HTML]{{{PALETA[(k - 1) % len(PALETA)]}}}"


def chip(k):
    return f"${color_id(k)}{{\\textbf{{{k}}}}}$"


def codigo_coloreado(c):
    """⟨M⟩ con cada regla en su color y los 11 que separan las reglas en gris, en renglones de ANCHO símbolos."""
    trozos = []
    for k, (_, cod) in enumerate(c.transiciones, 1):
        if k > 1:
            trozos.append(("11", "\\color{gray}"))
        trozos.append((cod, color_id(k)))
    renglones, actual, n = [], [], 0
    for texto, col in trozos:
        while texto:
            cabe = ANCHO - n
            parte, texto = texto[:cabe], texto[cabe:]
            actual.append(f"{col}{{\\texttt{{{parte}}}}}")
            n += len(parte)
            if n == ANCHO:
                renglones.append(actual)
                actual, n = [], 0
    if actual:
        renglones.append(actual)
    return "\n".join(["| ⟨M⟩ |", "|---|"] + ["| $" + "".join(r) + "$ |" for r in renglones])


def veredicto(v):
    return {"acepta": "$\\color{teal}{\\textsf{acepta}}$", "rechaza": "$\\color{red}{\\textsf{no acepta}}$"}.get(v, v)


def pasos(n):
    return "—" if n is None else f"{n:,}".replace(",", " ")


def leyenda():
    return ("**Colores de cada regla.** " + ", ".join(
        f"$\\color{{{c}}}{{\\textsf{{{n}}}}}$" for n, c in
        (("estado de origen", "blue"), ("símbolo leído", "red"), ("símbolo escrito", "teal"),
         ("estado destino", "purple"), ("movimiento", "orange"))) + "; en gris, los 1 que separan los campos.")


def escribir_doc(filas, jf):
    corridas = jf.get("corridas", {})
    s = ["# Ejercicio 2 (ampliación). Las Listas 7 y 8 en la MTU corregida", "",
         "Todas las máquinas de una cinta de la Lista 7 (393 a 406) y la de la Lista 8 (409) se codificaron con el esquema "
         "de codificación del Ejercicio 2 y se corrieron en la MTU corregida, con el software y con JFLAP 7.1. En cada corrida se compara "
         "la MTU con la máquina M corrida directamente: el veredicto y el contenido final de la cinta de M (la cinta 2 de la "
         "MTU, decodificada).", "",
         "- **Decisores** (393, 394, 395, 405 y 406): tres entradas que M acepta y tres que no acepta.",
         "- **Máquinas de cálculo** (396 a 401, 404 y 409): aceptan **todas** las entradas válidas. Se comprobó con todas "
         "las palabras de longitud ≤ 5: ninguna se rechaza, así que no existen tres rechazos. Se usan seis entradas "
         "aceptadas y, en cada una, se comprueba que la cinta final sea el resultado esperado, calculado a partir del "
         "enunciado y no de la máquina.",
         "- **Generadores** (402 y 403): empiezan con la cinta vacía y nunca se detienen, así que no aceptan ni rechazan. "
         "Se compara la cinta de M con la de la MTU después de N pasos de M, en tres valores de N.",
         "- **Multicinta** (407 y 408): la MTU sólo simula máquinas de una cinta. La sección final explica por qué quedan "
         "fuera y cómo se convertirían a una cinta.", "",
         "Convenciones del esquema: $q_1$ es el estado inicial y $q_2$ el de aceptación (los estados finales de M se "
         "funden en $q_2$); los símbolos son $X_1, X_2, \\ldots$ con el blanco $X_3$ = `000`; L = `0`, R = `00` y "
         "S = `000`. Las reglas que salen de un estado de aceptación no se codifican, porque M se detiene al entrar en él.",
         "", leyenda(), ""]
    # resumen
    s += ["## Resumen", "", "| Lista | Máquina | Tipo | Estados | Reglas | Longitud de ⟨M⟩ | Corridas | MTU = M |",
          "|---|------------|-----|---:|---:|----:|---:|----|"]
    tipos = {"decisor": "decisor", "calculo": "cálculo", "generador": "generador"}
    for clave, lista, sigma, tipo, nombre, *_ in MAQUINAS:
        m = cargar(clave, lista, sigma)
        c = codificar(m)
        mias = [f for f in filas if f["clave"] == clave]
        bien = sum(1 for f in mias if f["coinciden"] and (not corridas or "codigo" not in f or
                                                          corridas.get(f"{clave}:{f['w']}", {}).get("mtu", {}).get("resultado") == f["mtu"]))
        s.append(f"| {lista} | {clave}. {nombre} | {tipos[tipo]} | {len(m.estados)} | {len(c.transiciones)} | {len(c.codigo)} | "
                 f"{len(mias)} | {bien} de {len(mias)} |")
    total = len(filas)
    s += ["", f"En las {total} corridas la MTU coincide con M. "
          f"La MTU dio en total {pasos(sum(f['mtu_pasos'] for f in filas))} pasos.", ""]
    for clave, lista, sigma, tipo, nombre, acepta, rechaza, esperado in MAQUINAS:
        s += seccion(clave, lista, sigma, tipo, nombre, [f for f in filas if f["clave"] == clave], corridas)
    s += [open(os.path.join(RAIZ, "docs", "practica9", "plantillas", "02b-multicinta.md"), encoding="utf-8").read().rstrip(), "",
          "## Reproducir", "", "```bash", "python3 herramientas/p9_listas.py              # corridas con el software y este documento",
          "python3 herramientas/p9_listas.py --capturar   # además corre todo en JFLAP 7.1 (TC_CAPTURAS)", "```", ""]
    with open(DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(s))


def seccion(clave, lista, sigma, tipo, nombre, filas, corridas):
    m = cargar(clave, lista, sigma)
    c = codificar(m)
    idea = IDEA_409 if clave == "409" else CATALOGO[clave]["idea"]
    if not idea.startswith("**"):
        idea = "**Idea.** " + idea
    ruta = os.path.relpath(archivo(clave, lista), RAIZ)
    finales = ", ".join(m.orden(m.finales)) if m.finales else ""
    s = ["", f"## Lista {lista}, ejercicio {clave}. {nombre}", "", idea, "",
         f"$M = (Q, \\Sigma, \\Gamma, \\delta, {m.inicial}, \\square, F)$ con "
         f"$Q = \\{{{', '.join(m.estados)}\\}}$, $\\Sigma = \\{{{', '.join(tex(mostrar(x)) for x in m.alfabeto)}\\}}$, "
         f"$\\Gamma = \\{{{', '.join(tex(mostrar(x)).replace('B', chr(92) + 'square').replace('#', chr(92) + '#') for x in m.alfabeto_cinta)}\\}}$, "
         f"$F = \\{{{finales}\\}}$. El archivo es `{ruta}`.", "", tabla_delta(m), "",
         "**Codificación.** Números de los estados y de los símbolos:", "",
         "| Estado de M | Número | Código | | Símbolo | Número | Código |", "|------|-----|-----------|-|-----|-----|-----------|"]
    est = [(q, t.split(" = ")) for q, t in c.tabla_estados()]
    sim = [(mostrar(x).replace("B", "□"), t.split(" = ")) for x, t in c.tabla_simbolos()]
    for k in range(max(len(est), len(sim))):
        e = f"{est[k][0]} | {est[k][1][0]} | `{est[k][1][1]}`" if k < len(est) else " | | "
        x = f"{sim[k][0]} | {sim[k][1][0]} | `{sim[k][1][1]}`" if k < len(sim) else " | | "
        s.append(f"| {e} | | {x} |")
    s += ["", "| # | Regla de M | Con los números del código | Código |", "|--|-----------|-----------|----------------------------|"]
    for k, (t, cod) in enumerate(c.transiciones, 1):
        e, x = c.estados, c.simbolos
        s.append(f"| {chip(k)} | δ({t.origen}, {mostrar(t.lee[0]).replace('B', '□')}) = ({t.destino}, "
                 f"{mostrar(t.escribe[0]).replace('B', '□')}, {t.mueve[0]}) | "
                 f"δ(q{e[t.origen]}, X{x[t.lee[0]]}) = (q{e[t.destino]}, X{x[t.escribe[0]]}, {t.mueve[0]}) | {color_regla(cod)} |")
    s += ["", f"⟨M⟩ tiene {len(c.codigo)} símbolos: las {len(c.transiciones)} reglas en este orden, cada una en el color de "
          "su número y separadas por `11` (en gris):", "", codigo_coloreado(c), ""]
    if tipo == "generador":
        s += [f"**Corridas.** M empieza con la cinta vacía, así que ⟨M, λ⟩ = ⟨M⟩`111`. Se corrió M hasta que su cinta quedó "
              "como indica la tabla y la MTU hasta que M completó ese mismo número de pasos (cada paso de M termina cuando "
              "la MTU pasa de M6 a C7).", "",
              "| Cinta de M | Pasos de M | Pasos de la MTU | Cinta 2 de la MTU, decodificada | Igual |",
              "|------------|----:|-----:|------------|----|"]
        for f in filas:
            s.append(f"| `{f['objetivo']}` | {f['n']} | {pasos(f['mtu_pasos'])} | `{f['cinta']}` | sí |")
        f = filas[1]
        s += ["", f"![M ({clave}) en JFLAP después de {f['n']} pasos con Step: la cinta es {f['objetivo']}.]"
                  f"(../../evidencias/practica9/jflap/listas-{clave}-m.png)", "",
              f"![La MTU corregida con ⟨M⟩111 después de {pasos(f['mtu_pasos'])} pasos con Step: M lleva {f['n']} pasos; "
              f"la cinta 2 tiene, codificada, la cinta {f['objetivo']}.](../../evidencias/practica9/jflap/listas-{clave}-mtu.png)", ""]
        return s
    s += ["**Seis entradas.** «Esperado» sale del enunciado, no de la máquina."
          + (" Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis." if tipo == "calculo" else "")
          + " M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de "
          "pasos y la misma cinta final.", "",
          "| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |", "|----|-------|--------|------|---------|------|"]
    for f in filas:
        j = corridas.get(f"{clave}:{f['w']}", {})
        jm, ju = j.get("directa", {}), j.get("mtu", {})
        if j:
            assert ju["pasos"] == f["mtu_pasos"] and jm["pasos"] == f["m_pasos"] and ju["cinta"] == f["cinta_mtu"], (clave, f["w"])
        cola = f["codigo"][len(c.codigo):]
        sal = (f" ({'`' + f['salida'] + '`' if f['salida'] else 'vacía'})" if f.get("salida") is not None and tipo == "calculo" else "")
        s.append(f"| {md_w(f['w'])} | `{cola}` | {veredicto(f['esperado'])}{sal} | {veredicto(f['m'])}, {pasos(f['m_pasos'])} | "
                 f"{veredicto(f['mtu'])} en {ju.get('estado', '—')}, {pasos(f['mtu_pasos'])} | "
                 f"{md_w(f['cinta_mtu']) if f['cinta_mtu'] else 'vacía'} |")
    s += ["", f"![M ({clave}) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-{clave}-multiple.png)", ""]
    for etiqueta in ("aceptada", "aceptada2", "rechazada"):
        img = os.path.join(IMG, f"listas-{clave}-mtu-{etiqueta}.png")
        orden = os.path.join(IMG, ".listas-pasos-mtu.txt")
        if not os.path.exists(img) or not os.path.exists(orden):
            continue
        x = next((ln.split("\t")[3] for ln in open(orden, encoding="utf-8") if f"listas-{clave}-mtu-{etiqueta}.png" in ln), None)
        f = next((g for g in filas if g["codigo"] == x), None)
        if f is None:
            continue
        ju = corridas.get(f"{clave}:{f['w']}", {}).get("mtu", {})
        texto = "acepta" if f["mtu"] == "acepta" else "no acepta"
        s += [f"![La MTU corregida con {md_w(f['w'])} ({texto}): JFLAP después de {pasos(ju.get('pasos', f['mtu_pasos']))} pasos "
              f"con Step; termina en {ju.get('estado', '—')}. Cinta 2: la cinta de M "
              f"({md_w(f['cinta_mtu']) if f['cinta_mtu'] else 'vacía'}); cinta 3: el estado de M.]"
              f"(../../evidencias/practica9/jflap/listas-{clave}-mtu-{etiqueta}.png)", ""]
    return s


if __name__ == "__main__":
    main()
