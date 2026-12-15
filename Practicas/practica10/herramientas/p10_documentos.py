"""Genera lo reproducible de la Práctica 10.

* ``automatas/practica10/``: M1, M2 y V1 (.jff de máquina de Turing) y los AFD de identificadores, jarrones y
  hobbits y ogros (.jff de autómata finito), para abrirlos en el software y en JFLAP.
* ``evidencias/practica10/diagramas/``: diagramas con Graphviz.
* ``docs/practica10/*.md`` a partir de ``docs/practica10/plantillas/*.md``: cada ``{{clave}}`` se reemplaza por una
  tabla o una traza calculada aquí, para que los números del texto salgan del mismo código que prueban las pruebas.

Uso (desde la raíz del repositorio): ``python3 herramientas/p10_documentos.py``
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import deque
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "herramientas"))

import p10_maquinas as P  # noqa: E402
from nucleo.formatos import Archivos  # noqa: E402
from nucleo.gramatica import Gramatica  # noqa: E402
from nucleo.problemas import (META_8, MOVIMIENTO, TERMINAL, HobbitsOgros, Hanoi, Jarrones, Mochila,  # noqa: E402
                              Rompecabezas, hanoi, hanoi_cadena, hanoi_gramatica, hanoi_gramatica_texto,
                              inversiones, tablero)
from nucleo.turing import ACEPTA, BLANCO, INCONCLUSO, SimulacionMT  # noqa: E402

AUT = RAIZ / "automatas" / "practica10"
DIAG = RAIZ / "evidencias" / "practica10" / "diagramas"
AUTECH = RAIZ / "evidencias" / "practica10" / "autech"
DOCS = RAIZ / "docs" / "practica10"
EXPRESIONES = "E -> E+T | T\nT -> T*F | F\nF -> (E) | i"


def b(s: str) -> str:
    """Blanco como □ en los documentos (el software lo guarda como □ y lo escribe B en el texto de las reglas)."""
    return s.replace(BLANCO, "□")


def orden(estados) -> list[str]:
    """q0, q1, …, y al final los estados con nombre (qa, qn)."""
    return sorted(estados, key=lambda q: (not q[1:].isdigit(), int(q[1:]) if q[1:].isdigit() else 0, q))


def gamma(m) -> list[str]:
    """Γ en orden: Σ, los símbolos de trabajo y el blanco al final."""
    resto = sorted(x for x in m.alfabeto_cinta if x not in m.alfabeto and x != BLANCO)
    return list(m.alfabeto) + resto + [BLANCO]


def pasos(n: int) -> str:
    return f"{n} paso" if n == 1 else f"{n} pasos"


def md_w(w: str) -> str:
    return f"`{w}`" if w else "λ"


# --------------------------------------------------------------------------- máquinas de Turing
def tupla(m) -> str:
    g = [b(x) for x in gamma(m)]
    return "\n".join([
        f"- Q = {{{', '.join(orden(m.estados))}}}",
        f"- Σ = {{{', '.join(m.alfabeto)}}}",
        f"- Γ = {{{', '.join(g)}}}",
        f"- q₀ = {m.inicial}, B = □ (□ ∈ Γ, □ ∉ Σ)",
        f"- F = {{{', '.join(m.orden(m.finales))}}}"])


def tabla_delta(m) -> str:
    cols = gamma(m)
    filas = ["| δ | " + " | ".join(b(x) for x in cols) + " |", "|---|" + "---|" * len(cols)]
    for q in orden(m.estados):
        marca = ("→ " if q == m.inicial else "") + ("\\* " if q in m.finales else "")
        celdas = []
        for x in cols:
            t = m.delta.get((q, (x,)))
            celdas.append(f"({t.destino}, {b(t.escribe[0])}, {t.mueve[0]})" if t else "—")
        filas.append(f"| {marca}{q} | " + " | ".join(celdas) + " |")
    return "\n".join(filas)


def reglas(m) -> str:
    filas = ["| # | Regla | Para qué sirve |", "|---|---|---|"]
    for i, t in enumerate(m.transiciones, 1):
        filas.append(f"| {i} | δ({t.origen}, {b(t.lee[0])}) = ({t.destino}, {b(t.escribe[0])}, {t.mueve[0]}) | "
                     f"{PROPOSITO.get((t.origen, t.lee[0]), '')} |")
    return "\n".join(filas)


PROPOSITO = {
    ("q0", "X"): "salta las marcas ya hechas", ("q0", "0"): "marca un 0 y busca un 1",
    ("q0", "1"): "marca un 1 y busca un 0", ("q0", BLANCO): "ya no queda nada sin marcar: acepta",
    ("q1", "0"): "salta ceros buscando un 1", ("q1", "X"): "salta marcas", ("q1", "1"): "marca la pareja y regresa",
    ("q2", "1"): "salta unos buscando un 0", ("q2", "X"): "salta marcas", ("q2", "0"): "marca la pareja y regresa",
    ("q3", "0"): "regresa al principio", ("q3", "1"): "regresa al principio", ("q3", "X"): "regresa al principio",
    ("q3", BLANCO): "llegó al blanco izquierdo: nueva pasada",
    ("q1", BLANCO): "(sólo en V1) no hay 1 para el 0: en vez de rechazar, se va a qn",
    ("qn", BLANCO): "(sólo en V1) avanza a la derecha para siempre",
}
PROPOSITO_M2 = {
    ("q0", "a"): "marca una a (X) y busca su b", ("q0", "Y"): "ya no quedan a: pasa a revisar",
    ("q0", BLANCO): "cadena vacía: acepta", ("q1", "a"): "salta a", ("q1", "Y"): "salta b ya marcadas",
    ("q1", "b"): "marca la b (Y) y busca su c", ("q2", "b"): "salta b", ("q2", "Z"): "salta c ya marcadas",
    ("q2", "c"): "marca la c (Z) y regresa", ("q3", "a"): "regresa", ("q3", "b"): "regresa", ("q3", "Y"): "regresa",
    ("q3", "Z"): "regresa", ("q3", "X"): "encontró la última X: nueva pasada",
    ("q4", "Y"): "revisa que sólo queden Y…", ("q4", "Z"): "…y después sólo Z", ("q4", BLANCO): "acepta",
    ("q5", "Z"): "revisa que sólo queden Z", ("q5", BLANCO): "acepta",
}


def reglas_m2(m) -> str:
    filas = ["| # | Regla | Para qué sirve |", "|---|---|---|"]
    for i, t in enumerate(m.transiciones, 1):
        filas.append(f"| {i} | δ({t.origen}, {b(t.lee[0])}) = ({t.destino}, {b(t.escribe[0])}, {t.mueve[0]}) | "
                     f"{PROPOSITO_M2.get((t.origen, t.lee[0]), '')} |")
    return "\n".join(filas)


def corridas(clave: str) -> str:
    m, d = P.maquina(clave), P.MAQUINAS[clave]
    filas = ["| Entrada | Resultado | Pasos | Estado al detenerse | Cinta al detenerse | Caso |",
             "|---|---|---|---|---|---|"]
    casos = {"": "límite: cadena vacía"}
    casos.update(LIMITES.get(clave, {}))
    for w in d["acepta"] + d["rechaza"]:
        r = m.correr(w)
        cinta = b(r.cintas[0]).strip("□") or "vacía"
        filas.append(f"| {md_w(w)} | {r.resultado} | {r.pasos} | {r.final.estado} | `{cinta}` | {casos.get(w, '')} |")
    return "\n".join(filas)


LIMITES = {
    "m1": {"0": "límite: un solo símbolo", "1": "límite: un solo símbolo", "00": "sin pareja desde el inicio",
           "011": "sobra un 1 al final", "1101": "longitud par pero desbalanceada", "1100": "pares lejanos"},
    "m2": {"a": "un solo símbolo", "abcc": "sobra una c (falla en la revisión final)", "aabbc": "falta una c",
           "acb": "orden incorrecto", "cba": "empieza con c: ninguna regla", "aaaabbbbcccc": "n = 4"},
}


def traza(clave: str, w: str, maximo: int = 60) -> str:
    s = SimulacionMT(P.maquina(clave), w, limite=maximo)
    s.completar()
    ids = s.descripciones()
    lineas = [f"{i:>3}  {b(x)}" for i, x in enumerate(ids)]
    if s.veredicto() == INCONCLUSO:
        lineas.append("  …  (sigue sin detenerse)")
    return "```text\n" + "\n".join(lineas) + "\n```"


def cotas(clave: str, hasta: int) -> str:
    m, sigma = P.maquina(clave), P.MAQUINAS[clave]["sigma"]
    peor, total = {}, {}
    for w in P.palabras(sigma, hasta):
        r = m.correr(w, P.COTA[clave](len(w)) + 1)
        assert r.resultado != INCONCLUSO and (r.resultado == ACEPTA) == P.ESPERADO[clave](w)
        peor[len(w)] = max(peor.get(len(w), 0), r.pasos)
        total[len(w)] = total.get(len(w), 0) + 1
    filas = ["| n = \\|w\\| | Cadenas probadas | Máximo de pasos observado | Cota del argumento |", "|---|---|---|---|"]
    for n in sorted(peor):
        filas.append(f"| {n} | {total[n]} | {peor[n]} | {P.COTA[clave](n)} |")
    return "\n".join(filas)


def total_cotas(clave: str, hasta: int) -> int:
    return sum(len(P.MAQUINAS[clave]["sigma"]) ** n for n in range(hasta + 1))


def v1_comparacion() -> str:
    m, v = P.maquina("m1"), P.maquina("v1")
    filas = ["| Entrada | M1 | V1 (límite 1000 pasos) | ¿w ∈ L₁? |", "|---|---|---|---|"]
    for w in ["", "0", "1", "01", "10", "00", "11", "001", "011", "0110", "0001"]:
        rm, rv = m.correr(w), v.correr(w, 1000)
        tv = "no se detiene (inconcluso)" if rv.resultado == INCONCLUSO else f"{rv.resultado} en {rv.final.estado}, {pasos(rv.pasos)}"
        filas.append(f"| {md_w(w)} | {rm.resultado} en {rm.final.estado}, {pasos(rm.pasos)} | {tv} | "
                     f"{'sí' if P.en_l1(w) else 'no'} |")
    return "\n".join(filas)


def v1_resumen() -> str:
    v = P.maquina("v1")
    cuenta = {"acepta": 0, "rechaza": 0, "inconcluso": 0}
    bien = True
    for w in P.palabras("01", 10):
        r = v.correr(w, 2000).resultado
        cuenta[r] += 1
        esperado = ACEPTA if P.en_l1(w) else ("inconcluso" if w.count("0") > w.count("1") else "rechaza")
        bien &= r == esperado
    assert bien
    return (f"De las {sum(cuenta.values())} cadenas binarias de longitud 0 a 10, V1 acepta {cuenta['acepta']} (exactamente "
            f"las de L₁), rechaza {cuenta['rechaza']} (las que tienen más unos) y no se detiene en 2000 pasos con "
            f"{cuenta['inconcluso']} (las que tienen más ceros).")


# --------------------------------------------------------------------------- diagramas
def dot(nombre: str, texto: str, motor: str = "dot") -> Path:
    DIAG.mkdir(parents=True, exist_ok=True)
    fuente = DIAG / f"{nombre}.dot"
    fuente.write_text(texto, encoding="utf-8")
    png = DIAG / f"{nombre}.png"
    subprocess.run([motor, "-Tpng", "-Gdpi=150", str(fuente), "-o", str(png)], check=True)
    return png


ESTILO = ('  graph [rankdir=LR, fontname="DejaVu Sans", nodesep=0.5, ranksep=0.7, pad=0.2];\n'
          '  node [shape=circle, fontname="DejaVu Sans", fontsize=13, width=0.55, fixedsize=false];\n'
          '  edge [fontname="DejaVu Sans Mono", fontsize=11];\n  inicio [shape=point, width=0.01, label=""];\n')


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def dot_mt(m, nombre: str, rankdir: str = "LR") -> Path:
    grupos: dict = {}
    for t in m.transiciones:
        grupos.setdefault((t.origen, t.destino), []).append(f"{b(t.lee[0])} → {b(t.escribe[0])}, {t.mueve[0]}")
    lineas = ["digraph G {", ESTILO.replace("rankdir=LR", f"rankdir={rankdir}")]
    for q in m.estados:
        forma = "doublecircle" if q in m.finales else "circle"
        lineas.append(f'  "{q}" [shape={forma}];')
    lineas.append(f'  inicio -> "{m.inicial}";')
    for (p, q), etqs in grupos.items():
        lineas.append(f'  "{p}" -> "{q}" [label="{esc(chr(10).join(etqs))}"];')
    lineas.append("}")
    return dot(nombre, "\n".join(lineas))


def dot_afd(afd, nombre: str, etiqueta=None, rankdir: str = "LR", tam: str = "", camino=(), pos=None) -> Path:
    """AFD con Graphviz. ``camino``: estados de una solución, cuyas aristas se resaltan. ``pos``: posiciones fijas
    (estado → (x, y) en pulgadas) para dibujar con neato en lugar de dot."""
    pares = set(zip(camino, camino[1:]))
    grupos: dict = {}
    for a in afd.aristas:
        grupos.setdefault((a.origen, a.destino), []).append(etiqueta(a.simbolo) if etiqueta else a.simbolo)
    lineas = ["digraph G {", ESTILO.replace("rankdir=LR", f"rankdir={rankdir}").replace("DejaVu Sans Mono", "DejaVu Sans")]
    if tam:
        lineas.append(f"  graph [size=\"{tam}\"];")
    if pos:
        lineas.append('  graph [splines=curved]; edge [fontsize=12];')
    for q in afd.estados:
        forma = "doublecircle" if q in afd.finales else "circle"
        extra = ', style=filled, fillcolor="#F6EEF2", color="#6C1D45"' if q in camino else ""
        sitio = f', pos="{pos[q][0]},{pos[q][1]}!"' if pos else ""
        lineas.append(f'  "{q}" [shape={forma}{extra}{sitio}];')
    if pos:
        x, y = pos[afd.inicial]
        lineas.append(f'  inicio [pos="{x - 0.9},{y}!"];')
    lineas.append(f'  inicio -> "{afd.inicial}";')
    for (p, q), etqs in grupos.items():
        estilo = ', color="#6C1D45", fontcolor="#6C1D45", penwidth=2.6' if (p, q) in pares else (
            ', color="#9A9A9A", fontcolor="#666666"' if camino else "")
        lineas.append(f'  "{p}" -> "{q}" [label="{esc(", ".join(etqs))}"{estilo}];')
    lineas.append("}")
    return dot(nombre, "\n".join(lineas), "neato" if pos else "dot")


def dot_arbol(arbol, nombre: str) -> Path:
    lineas = ['digraph G {', '  graph [fontname="DejaVu Sans", nodesep=0.3, ranksep=0.4];',
              '  node [shape=plaintext, fontname="DejaVu Sans", fontsize=14];', '  edge [arrowhead=none];']
    cuenta = [0]

    def nodo(t):
        cuenta[0] += 1
        n = f"n{cuenta[0]}"
        simbolo = t[0]
        estilo = ', fontcolor="#6C1D45", fontname="DejaVu Sans Bold"' if len(t) == 3 else ""
        lineas.append(f'  {n} [label="{esc(simbolo.strip("[]"))}"{estilo}];')
        for h in t[1]:
            lineas.append(f"  {n} -> {nodo(h)};")
        return n

    nodo(arbol)
    lineas.append("}")
    return dot(nombre, "\n".join(lineas))


def diagramas() -> None:
    for clave in ("m1", "m2", "v1"):
        dot_mt(P.maquina(clave), clave)
    dot_afd(P.IDENTIFICADORES, "afd-identificadores")
    j = Jarrones(4, 3, 2, "a")
    camino = [j.nombre_estado(e) for e in j.resolver().estados]
    rejilla = {j.nombre_estado(e): (2.4 * e[0], 2.0 * e[1]) for e in j.grafica()[0]}
    dot_afd(j.afd(), "jarrones-4-3", camino=camino, pos=rejilla)
    h = HobbitsOgros(3, 2)
    dot_afd(h.afd(), "hobbits-3-2", rankdir="LR", camino=[h.nombre_estado(e) for e in h.resolver().estados])
    dot_afd(Hanoi(2).afd(), "hanoi-2", rankdir="TB")
    g = Gramatica.de_texto(EXPRESIONES)
    dot_arbol(g.arbol("i+i*i"), "arbol-expresion")
    dot_arbol(hanoi_gramatica(3).arbol(hanoi_cadena(3)), "arbol-hanoi-3")
    dot("fases-compilador", FASES)
    dot("ocho-vecindad", ocho_vecindad())


FASES = """digraph G {
  graph [rankdir=TB, fontname="DejaVu Sans", nodesep=0.4, ranksep=0.35];
  node [shape=box, style="rounded,filled", fillcolor="#F6EEF2", color="#6C1D45", fontname="DejaVu Sans", fontsize=12, width=3.2];
  edge [color="#6C1D45"];
  fuente [label="programa fuente", shape=plaintext, style=""];
  lex [label="Análisis léxico\\n(expresiones regulares → AFD)"];
  sin [label="Análisis sintáctico\\n(gramática independiente del contexto → autómata de pila)"];
  sem [label="Análisis semántico\\n(gramáticas con atributos, tablas de símbolos;\\nlímite: teorema de Rice)"];
  ci [label="Generación de código intermedio\\n(traducción dirigida por la sintaxis)"];
  opt [label="Optimización\\n(análisis de flujo de datos, aproximación conservadora)"];
  gen [label="Generación de código\\n(selección de instrucciones, asignación de registros)"];
  objeto [label="programa objeto", shape=plaintext, style=""];
  tabla [label="Tabla de símbolos", shape=cylinder, fillcolor="#FFFFFF", width=1.8];
  fuente -> lex -> sin -> sem -> ci -> opt -> gen -> objeto;
  {rank=same; sem; tabla}
  tabla -> sem [dir=both, style=dashed];
}"""


def ocho_vecindad() -> str:
    """Los primeros dos niveles de la búsqueda en anchura desde un tablero."""
    r = Rompecabezas.de_texto("123 4_5 678")
    lineas = ["digraph G {", '  graph [rankdir=TB, nodesep=0.25, ranksep=0.5];',
              '  node [shape=box, fontname="DejaVu Sans Mono", fontsize=12];', '  edge [fontname="DejaVu Sans", fontsize=10];']
    nombre = lambda e: "\\n".join(tablero(e)).replace("_", "·")  # noqa: E731
    vistos = {r.inicio: "s0"}
    lineas.append(f'  s0 [label="{nombre(r.inicio)}", style=filled, fillcolor="#F6EEF2"];')
    frontera = [r.inicio]
    for _ in range(2):
        nueva = []
        for e in frontera:
            for a, s in r.sucesores(e):
                if s in vistos:
                    continue
                vistos[s] = f"s{len(vistos)}"
                lineas.append(f'  {vistos[s]} [label="{nombre(s)}"];')
                lineas.append(f'  {vistos[e]} -> {vistos[s]} [label="{a}"];')
                nueva.append(s)
        frontera = nueva
    lineas.append("}")
    return "\n".join(lineas)


# --------------------------------------------------------------------------- Ejercicio 2
def jarrones_solucion() -> str:
    j = Jarrones(4, 3, 2, "a")
    s = j.resolver()
    filas = ["| Paso | Acción | A (4 L) | B (3 L) |", "|---|---|---|---|", "| 0 | inicio | 0 | 0 |"]
    for k, (a, e) in enumerate(zip(s.acciones, s.estados[1:]), 1):
        filas.append(f"| {k} | `{a}` {j.ACCIONES[a]} | {e[0]} | {e[1]} |")
    return "\n".join(filas)


def jarrones_instancias() -> str:
    filas = ["| a | b | c | jarrón | mcd(a, b) | Bézout | BFS (movimientos) | Estados alcanzables |", "|---|---|---|---|---|---|---|---|"]
    from math import gcd
    for a, bb, c, en in [(4, 3, 2, "a"), (5, 3, 4, "a"), (8, 5, 3, None), (6, 4, 3, None), (6, 4, 2, "b"),
                         (9, 4, 6, "a"), (7, 5, 6, "b"), (12, 8, 2, "a")]:
        j = Jarrones(a, bb, c, en)
        s = j.resolver()
        filas.append(f"| {a} | {bb} | {c} | {en or 'cualquiera'} | {gcd(a, bb)} | {'sí' if j.posible() else 'no'} | "
                     f"{s.longitud if s else 'no hay'} | {len(j.grafica()[0])} |")
    return "\n".join(filas)


def hobbits_solucion() -> str:
    h = HobbitsOgros(3, 2)
    s = h.resolver()
    filas = ["| Paso | Cruzan | Orilla izquierda | Barca | Orilla derecha |", "|---|---|---|---|---|",
             "| 0 | — | 3 H, 3 O | izquierda | — |"]
    for k, (a, (hh, oo, lado)) in enumerate(zip(s.acciones, s.estados[1:]), 1):
        izq = f"{hh} H, {oo} O" if hh + oo else "—"
        der = f"{3 - hh} H, {3 - oo} O" if 6 - hh - oo else "—"
        filas.append(f"| {k} | {a} | {izq} | {'izquierda' if lado == 0 else 'derecha'} | {der} |")
    return "\n".join(filas)


def hobbits_instancias() -> str:
    filas = ["| n | Capacidad c | Estados seguros alcanzables | Cruces de la solución más corta |", "|---|---|---|---|"]
    for n, c in [(1, 1), (2, 2), (3, 2), (4, 2), (4, 3), (5, 3), (6, 3), (6, 4), (10, 4)]:
        p = HobbitsOgros(n, c)
        s = p.resolver()
        filas.append(f"| {n} | {c} | {len(p.grafica()[0])} | {s.longitud if s else 'no hay solución'} |")
    return "\n".join(filas)


def ocho_niveles() -> tuple[str, int]:
    r = Rompecabezas(META_8)
    dist = {META_8: 0}
    cola = deque([META_8])
    while cola:
        e = cola.popleft()
        for _, s in r.sucesores(e):
            if s not in dist:
                dist[s] = dist[e] + 1
                cola.append(s)
    por = {}
    for d in dist.values():
        por[d] = por.get(d, 0) + 1
    filas = ["| Distancia a la meta | Tableros |   | Distancia | Tableros |", "|---|---|---|---|---|"]
    ks = sorted(por)
    mitad = (len(ks) + 1) // 2
    for i in range(mitad):
        a = ks[i]
        der = f"{ks[i + mitad]} | {por[ks[i + mitad]]:,}".replace(",", " ") if i + mitad < len(ks) else " | "
        filas.append(f"| {a} | {por[a]:,} |   | {der} |".replace(",", " "))
    return "\n".join(filas), len(dist)


def ocho_solucion(texto: str) -> str:
    r = Rompecabezas.de_texto(texto)
    s = r.resolver()
    bloques = []
    for k, e in enumerate(s.estados):
        a = s.acciones[k - 1] if k else "inicio"
        bloques.append((f"{k}: {a}", tablero(e)))
    lineas = []
    for i in range(0, len(bloques), 6):
        grupo = bloques[i:i + 6]
        lineas.append("   ".join(f"{t:<9}" for t, _ in grupo))
        for f in range(3):
            lineas.append("   ".join(f"{tb[f]:<9}" for _, tb in grupo))
        lineas.append("")
    return f"```text\n" + "\n".join(lineas).rstrip() + "\n```"


MOCHILA = Mochila([3, 4, 5, 9, 4], [3, 4, 4, 10, 4], 11, 11, ["linterna", "agua", "comida", "tienda", "botiquín"])


def mochila_objetos() -> str:
    filas = ["| i | Objeto | Peso pᵢ | Valor vᵢ |", "|---|---|---|---|"]
    for i, (n, p, v) in enumerate(zip(MOCHILA.nombres, MOCHILA.pesos, MOCHILA.valores), 1):
        filas.append(f"| {i} | {n} | {p} | {v} |")
    return "\n".join(filas)


def mochila_resultado() -> str:
    m = MOCHILA
    si, cert, celdas = m.programacion_dinamica()
    _, cert_fb, probados = m.fuerza_bruta()
    no = Mochila(m.pesos, m.valores, m.capacidad, m.optimo() + 1, m.nombres)
    return "\n".join([
        f"- Codificación de la instancia: `{m.codigo()}`.",
        f"- Valor máximo con peso ≤ {m.capacidad}: **{m.optimo()}**. Con la cota V = {m.cota} la respuesta es **{'sí' if si else 'no'}**; "
        f"el certificado que encuentra la programación dinámica es {{{', '.join(m.nombres[i] for i in cert)}}} "
        f"(peso {sum(m.pesos[i] for i in cert)}, valor {sum(m.valores[i] for i in cert)}).",
        f"- La fuerza bruta, que prueba los subconjuntos por tamaño, encontró {{{', '.join(m.nombres[i] for i in cert_fb)}}} "
        f"tras probar {probados} de los {2 ** m.n} subconjuntos.",
        f"- La programación dinámica llenó (n + 1)(W + 1) = {celdas} celdas.",
        f"- Con V = {no.cota} la respuesta es **{'sí' if no.programacion_dinamica()[0] else 'no'}**: para contestar «no», la "
        f"fuerza bruta tuvo que probar los {no.fuerza_bruta()[2]} subconjuntos; un «sí» se comprueba con un certificado, "
        f"un «no» no tiene un certificado corto conocido."])


def mochila_tabla() -> str:
    m = MOCHILA
    W = m.capacidad
    mejor = [[0] * (W + 1) for _ in range(m.n + 1)]
    for i in range(1, m.n + 1):
        p, v = m.pesos[i - 1], m.valores[i - 1]
        for c in range(W + 1):
            mejor[i][c] = max(mejor[i - 1][c], mejor[i - 1][c - p] + v if p <= c else 0)
    filas = ["| i \\ c | " + " | ".join(str(c) for c in range(W + 1)) + " |", "|---|" + "---|" * (W + 1)]
    for i in range(m.n + 1):
        filas.append(f"| {i} | " + " | ".join(str(x) for x in mejor[i]) + " |")
    return "\n".join(filas)


def mochila_crecimiento() -> str:
    filas = ["| n objetos | Subconjuntos 2ⁿ | Celdas n·W con W = 1 000 | Celdas n·W con W = 10¹² (12 dígitos más) |",
             "|---|---|---|---|"]
    for n in (10, 20, 40, 60, 100):
        filas.append(f"| {n} | {2 ** n:.3e} | {n * 1000:,} | {n * 10 ** 12:.1e} |".replace(",", " "))
    return "\n".join(filas)


def hanoi_derivacion() -> str:
    g = hanoi_gramatica(3)
    pasos = g.derivacion(hanoi_cadena(3))
    filas = ["| Paso | Forma sentencial | Producción aplicada |", "|---|---|---|"]
    for k, (forma, prod) in enumerate(pasos):
        filas.append(f"| {k} | `{forma}` | {('`' + prod.texto + '`') if prod else '—'} |")
    return "\n".join(filas)


def hanoi_movimientos() -> str:
    filas = ["| # | Disco | Movimiento | Terminal |", "|---|---|---|---|"]
    for k, (d, x, y) in enumerate(hanoi(3), 1):
        filas.append(f"| {k} | {d} | {x} → {y} | `{MOVIMIENTO[(x, y)]}` |")
    return "\n".join(filas)


def hanoi_crecimiento() -> str:
    filas = ["| n | Movimientos 2ⁿ − 1 | Configuraciones 3ⁿ | Reglas de la gramática |", "|---|---|---|---|"]
    for n in (1, 2, 3, 4, 5, 8, 10, 20):
        reglas_n = len(hanoi_gramatica_texto(n).splitlines())
        filas.append(f"| {n} | {2 ** n - 1:,} | {3 ** n:,} | {reglas_n} |".replace(",", " "))
    return "\n".join(filas)


# --------------------------------------------------------------------------- Ejercicio 3
def derivacion_expresion() -> str:
    g = Gramatica.de_texto(EXPRESIONES)
    filas = ["| Paso | Forma sentencial | Producción |", "|---|---|---|"]
    for k, (forma, prod) in enumerate(g.derivacion("i+i*i")):
        filas.append(f"| {k} | `{forma}` | {('`' + prod.texto + '`') if prod else '—'} |")
    return "\n".join(filas)


def afd_tabla() -> str:
    a = P.IDENTIFICADORES
    filas = ["| δ | l | d | _ |", "|---|---|---|---|"]
    for q in a.estados:
        marca = ("→ " if q == a.inicial else "") + ("\\* " if q in a.finales else "")
        filas.append(f"| {marca}{q} | " + " | ".join(a.siguiente(q, x) for x in ("l", "d", "_")) + " |")
    return "\n".join(filas)


def identificadores() -> str:
    filas = ["| Texto | Clases | ¿Identificador? |", "|---|---|---|"]
    for t in ["x", "_tmp", "suma2", "a_b_1", "2x", "a-b", "_"]:
        filas.append(f"| `{t}` | `{''.join(P.clase(c) for c in t)}` | {'sí' if P.es_identificador(t) else 'no'} |")
    return "\n".join(filas)


# --------------------------------------------------------------------------- AUTECH
def captura(nombre: str, pie: str, en_tabla: bool = False) -> str:
    """Imagen de AUTECH si ya está en evidencias/practica10/autech; si no, una nota visible."""
    if (AUTECH / nombre).is_file():
        return f"![{pie}](../../evidencias/practica10/autech/{nombre})"
    if en_tabla:
        return f"Captura pendiente: `{nombre}`"
    return f"> **Captura pendiente:** `evidencias/practica10/autech/{nombre}` ({pie})."




CORRIDAS = {
    "m1": [("", "vacia"), ("01", "01"), ("10", "10"), ("1100", "1100"), ("0", "0"), ("1", "1"), ("00", "00"),
           ("1101", "1101")],
    "m2": [("", "vacia"), ("abc", "abc"), ("aabbcc", "aabbcc"), ("aaaabbbbcccc", "aaaabbbbcccc"), ("a", "a"),
           ("abcc", "abcc"), ("aabbc", "aabbc"), ("acb", "acb")],
    "v1": [("1", "1"), ("1", "1-grafo"), ("01", "01"), ("01", "01-grafo")],
    "afd": [("_", "_"), ("ldll", "ldll"), ("dl", "dl"), ("", "vacia")],
}
LIMITE_AUTECH = 500          # AUTECH se detiene a los 500 pasos y declara la simulación «no concluyente»


def mosaico(clave: str) -> str:
    """Une las corridas cortas de AUTECH en una sola imagen (la parte de arriba: veredicto y cinta).

    Si falta alguna captura, deja la lista de las pendientes."""
    from PIL import Image, ImageDraw, ImageFont
    m = P.maquina(clave) if clave in P.MAQUINAS else None
    piezas = [(w, AUTECH / f"{clave}-{nombre}.png") for w, nombre in CORRIDAS[clave]]
    faltan = [r.name for _, r in piezas if not r.is_file()]
    if faltan:
        return "> **Capturas pendientes:** " + ", ".join(f"`{f}`" for f in faltan) + "."
    letra = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    negrita = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
    ancho, alto, pie = 640, (900 if m is None else 560), 74
    filas = (len(piezas) + 3) // 4
    hoja = Image.new("RGB", (ancho * min(4, len(piezas)) + 10 * (min(4, len(piezas)) - 1),
                             (alto + pie) * filas + 10 * (filas - 1)), "white")
    for i, (w, ruta) in enumerate(piezas):
        im = Image.open(ruta).convert("RGB")
        arriba = 380 if m is None else 520 if ruta.stem.endswith("-grafo") else 80   # en Grafo, el diagrama
        im = im.crop((0, arriba, ancho, arriba + alto))
        x, y = (i % 4) * (ancho + 10), (i // 4) * (alto + pie + 10)
        hoja.paste(im, (x, y))
        d = ImageDraw.Draw(hoja)
        pestana = " · Grafo" if ruta.stem.endswith("-grafo") else ""
        d.text((x + 10, y + alto + 6), f"w = {w or 'λ'}{pestana}", font=negrita, fill="#6C1D45")
        if m is None:
            final = P.IDENTIFICADORES.delta_extendida(P.IDENTIFICADORES.inicial, w)
            texto = f"{'acepta' if P.IDENTIFICADORES.acepta(w) else 'rechaza'} en {', '.join(sorted(final))}"
        else:
            r = m.correr(w, LIMITE_AUTECH)
            texto = f"{r.resultado} en {r.final.estado} · {pasos(r.pasos)}"
        d.text((x + 10, y + alto + 40), texto, font=letra, fill="#333333")
    salida = AUTECH / f"{clave}-corridas.png"
    hoja.save(salida, optimize=True)
    if clave == "afd":
        pie_figura = "El AFD de identificadores en AUTECH con _, ldll, dl y la cadena vacía."
    elif clave == "v1":
        pie_figura = "V1 en AUTECH con 1 y 01: termina igual que M1 (pestañas Simulación y Grafo)."
    else:
        pie_figura = (f"Las otras ocho corridas de {clave.upper()} en AUTECH (parte superior de la pestaña Simulación: "
                      f"veredicto, estado y cinta).")
    return f"![{pie_figura}](../../evidencias/practica10/autech/{salida.name})"


def comparacion_autech(clave: str) -> str:
    datos = P.AUTECH.get(clave)
    if not datos:
        return "> **Pendiente:** la comparación con AUTECH se llena con sus capturas."
    m = P.maquina(clave)
    filas = ["| Entrada | AUTECH: cuadros del reproductor | AUTECH: veredicto | Software: pasos | Software: veredicto | ¿Coinciden? |",
             "|---|---|---|---|---|---|"]
    for w, (cuadros, estado, veredicto) in datos.items():
        r = m.correr(w, LIMITE_AUTECH)
        bien = cuadros == r.pasos + 2 and estado == r.final.estado and veredicto == r.resultado
        filas.append(f"| {md_w(w)} | {cuadros} | {veredicto} en {estado} | {r.pasos} | {r.resultado} en "
                     f"{r.final.estado} | {'sí' if bien else '**no**'} |")
    return "\n".join(filas)


# --------------------------------------------------------------------------- principal
def archivos() -> None:
    AUT.mkdir(parents=True, exist_ok=True)
    for clave in ("m1", "m2", "v1"):
        P.maquina(clave).a_jff(AUT / f"{clave}.jff")
    Archivos.guardar(P.IDENTIFICADORES, AUT / "identificadores.jff")
    Archivos.guardar(Jarrones(4, 3, 2, "a").afd("Jarrones 4 y 3, medir 2 en A"), AUT / "jarrones-4-3-2.jff")
    Archivos.guardar(HobbitsOgros(3, 2).afd("Hobbits y ogros 3, barca de 2"), AUT / "hobbits-3-2.jff")


def fragmentos() -> dict[str, str]:
    niveles, total_ocho = ocho_niveles()
    f = {
        "tupla_m1": tupla(P.maquina("m1")), "delta_m1": tabla_delta(P.maquina("m1")), "reglas_m1": reglas(P.maquina("m1")),
        "corridas_m1": corridas("m1"), "traza_m1_0110": traza("m1", "0110"), "traza_m1_011": traza("m1", "011"),
        "cotas_m1": cotas("m1", 12), "probadas_m1": f"{total_cotas('m1', 12):,}".replace(",", " "),
        "tupla_m2": tupla(P.maquina("m2")), "delta_m2": tabla_delta(P.maquina("m2")), "reglas_m2": reglas_m2(P.maquina("m2")),
        "corridas_m2": corridas("m2"), "traza_m2_abc": traza("m2", "abc"), "traza_m2_aabbc": traza("m2", "aabbc"),
        "cotas_m2": cotas("m2", 9), "probadas_m2": f"{total_cotas('m2', 9):,}".replace(",", " "),
        "delta_v1": tabla_delta(P.maquina("v1")), "traza_v1_0": traza("v1", "0", 12), "v1_comparacion": v1_comparacion(),
        "v1_resumen": v1_resumen(),
        "jarrones_solucion": jarrones_solucion(), "jarrones_instancias": jarrones_instancias(),
        "jarrones_estados": str(len(Jarrones(4, 3, 2, "a").grafica()[0])),
        "hobbits_solucion": hobbits_solucion(), "hobbits_instancias": hobbits_instancias(),
        "ocho_niveles": niveles, "ocho_total": f"{total_ocho:,}".replace(",", " "),
        "ocho_solucion": ocho_solucion("123 4_5 678"),
        "ocho_pasos": str(Rompecabezas.de_texto("123 4_5 678").resolver().longitud),
        "ocho_inv": str(inversiones(Rompecabezas.de_texto("123 4_5 678").inicio)),
        "mochila_objetos": mochila_objetos(), "mochila_resultado": mochila_resultado(), "mochila_tabla": mochila_tabla(),
        "mochila_crecimiento": mochila_crecimiento(),
        "hanoi_gramatica": "```text\n" + hanoi_gramatica_texto(3) + "\n```", "hanoi_derivacion": hanoi_derivacion(),
        "hanoi_movimientos": hanoi_movimientos(), "hanoi_crecimiento": hanoi_crecimiento(),
        "hanoi_terminales": ", ".join(f"`{t}` = {m}" for t, m in TERMINAL.items()),
        "derivacion_expresion": derivacion_expresion(), "afd_tabla": afd_tabla(), "identificadores": identificadores(),
    }
    f["comparacion_v1"] = comparacion_autech("v1")
    for clave in ("m1", "m2", "v1", "afd"):
        f[f"mosaico_{clave}"] = mosaico(clave)
    for clave in ("m1", "m2"):
        f[f"autech_{clave}"] = comparacion_autech(clave)
    notas = DOCS / "plantillas" / "_autech-v1.md"
    f["autech_v1"] = notas.read_text(encoding="utf-8").strip() if notas.is_file() else (
        "> **Pendiente:** describir qué hace AUTECH con V1 y la cadena `0` (si tiene un límite de pasos y qué mensaje da).")
    for clave in ("m1", "m2", "v1"):
        f[f"texto_{clave}"] = "```text\n" + P.MAQUINAS[clave]["texto"] + "\n```"
    return f


def pestanas() -> None:
    """Junta, lado a lado, las pestañas Simulación y Grafo de una misma corrida (ocupan la mitad de páginas)."""
    from PIL import Image
    for sim in sorted(AUTECH.glob("*-simulacion.png")):
        grafo = sim.with_name(sim.name.replace("-simulacion", "-grafo"))
        if not grafo.is_file():
            continue
        a, b = Image.open(sim).convert("RGB"), Image.open(grafo).convert("RGB")
        hoja = Image.new("RGB", (a.width + b.width + 20, max(a.height, b.height)), "white")
        hoja.paste(a, (0, 0))
        hoja.paste(b, (a.width + 20, 0))
        hoja.save(sim.with_name(sim.name.replace("-simulacion", "-pestanas")), optimize=True)


def capturas_pendientes(texto: str) -> str:
    """{{autech:archivo.png|pie}} → imagen o nota de captura pendiente."""
    patron = r"\{\{autech:([^|}]+)\|([^}]+)\}\}"
    return "\n".join(re.sub(patron, lambda m: captura(m.group(1), m.group(2), linea.startswith("|")), linea)
                     for linea in texto.split("\n"))


def main() -> None:
    archivos()
    diagramas()
    pestanas()
    f = fragmentos()
    for plantilla in sorted(p for p in (DOCS / "plantillas").glob("*.md") if not p.name.startswith("_")):
        texto = capturas_pendientes(plantilla.read_text(encoding="utf-8"))
        faltan = [k for k in re.findall(r"\{\{(\w+)\}\}", texto) if k not in f]
        if faltan:
            raise SystemExit(f"{plantilla.name}: no hay fragmento para {faltan}")
        texto = re.sub(r"\{\{(\w+)\}\}", lambda m: f[m.group(1)], texto)
        aviso = "<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->\n"
        (DOCS / plantilla.name).write_text(aviso + texto, encoding="utf-8")
        print("escrito", plantilla.name)
    pendientes = sum(1 for p in DOCS.glob("*.md") for _ in re.finditer("Captura pendiente", p.read_text(encoding="utf-8")))
    print(f"capturas de AUTECH pendientes: {pendientes}")


if __name__ == "__main__":
    main()
