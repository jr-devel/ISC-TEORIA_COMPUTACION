"""Genera la MTU corregida (formato de JFLAP 7.1) a partir de la de Copstein y Melo (2016).

Uso: python3 corregir.py original.jff corregida.jff [longitud del código del blanco, 1 por omisión]
"""
import sys
import xml.etree.ElementTree as ET

B = ""          # blanco en el .jff
orig, dest = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 1      # el blanco es X_K (0^K)

r = ET.parse(orig).getroot()
a = r.find("automaton")
# nombres únicos: el grupo que mueve la cabeza (bloques 16-22) se llamaba F1..F7, igual que el que reescribe el símbolo
RENOMBRE = {16: "M1", 17: "M2", 18: "M3", 19: "M4", 20: "M5", 21: "M6", 22: "M7"}
estados = {}
for b in a.findall("block"):
    i = int(b.get("id"))
    estados[i] = dict(nombre=RENOMBRE.get(i, b.get("name")), x=float(b.findtext("x")), y=float(b.findtext("y")),
                      inicial=b.find("initial") is not None)
trans = []
for t in a.findall("transition"):
    g = lambda tag: tuple((e.text or B) for e in sorted(t.findall(tag), key=lambda e: int(e.get("tape"))))
    trans.append([int(t.findtext("from")), int(t.findtext("to")), g("read"), g("write"), g("move")])

def id_de(nombre):
    return next(i for i, e in estados.items() if e["nombre"] == nombre)

def nuevo(nombre, x, y):
    i = max(estados) + 1
    estados[i] = dict(nombre=nombre, x=x, y=y, inicial=False)
    return i

def quitar(origen, lee):
    n = len(trans)
    trans[:] = [t for t in trans if not (t[0] == id_de(origen) and t[2] == lee)]
    assert len(trans) == n - 1, (origen, lee)

def agregar(o, d, lee, esc, mov):
    trans.append([o if isinstance(o, int) else id_de(o), d if isinstance(d, int) else id_de(d), lee, esc, mov])

S4 = ("S", "S", "S", "S")
SOLO_FORMATO = K == 0          # 0: sólo cambia el formato (estados en lugar de bloques) y los nombres repetidos
ACEPTA = id_de("M5")
def corregir():
    global ACEPTA
    # ---------------------------------------------------------------- 1. entrada vacía: la cinta 2 empieza con un blanco
    quitar("A6", ("~", "~", "~", "~"))
    agregar("A6", "B1", ("~", "0", "~", "~"), ("~", "0", "~", "~"), S4)
    A7 = nuevo("A7", estados[id_de("A6")]["x"], estados[id_de("A6")]["y"] + 160)
    agregar("A6", A7, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "R", "S", "S")) if K > 1 else \
        agregar("A6", "B1", ("~", B, "~", "~"), ("~", "0", "~", "~"), S4)
    if K > 1:       # escribe el resto de 0^K y regresa al principio
        prev = A7
        for j in range(2, K):
            sig = nuevo(f"A7_{j}", estados[prev]["x"] + 60, estados[prev]["y"]); agregar(prev, sig, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "R", "S", "S")); prev = sig
        A8 = nuevo("A8", estados[prev]["x"] + 60, estados[prev]["y"])
        agregar(prev, A8, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "L", "S", "S"))
        agregar(A8, A8, ("~", "0", "~", "~"), ("~", "0", "~", "~"), ("S", "L", "S", "S"))
        agregar(A8, "B1", ("~", B, "~", "~"), ("~", B, "~", "~"), ("S", "R", "S", "S"))

    # ---------------------------------------------------------------- 2. aceptación: detenerse al entrar a q2
    quitar("C9", ("~", "~", "~", "~"))
    x9, y9 = estados[id_de("C9")]["x"], estados[id_de("C9")]["y"]
    K1, K2, K3 = nuevo("K1", x9 - 160, y9 - 90), nuevo("K2", x9 - 320, y9 - 90), nuevo("K3", x9 - 160, y9 + 90)
    ACEPTA = nuevo("ACEPTA", x9 - 480, y9 - 90)
    agregar("C9", K1, ("~", "~", "0", "~"), ("~", "~", "0", "~"), ("S", "S", "R", "S"))
    agregar(K1, K2, ("~", "~", "0", "~"), ("~", "~", "0", "~"), ("S", "S", "R", "S"))
    agregar(K1, K3, ("~", "~", B, "~"), ("~", "~", B, "~"), ("S", "S", "L", "S"))
    agregar(K2, ACEPTA, ("~", "~", B, "~"), ("~", "~", B, "~"), S4)
    agregar(K2, K3, ("~", "~", "0", "~"), ("~", "~", "0", "~"), ("S", "S", "L", "S"))
    agregar(K3, K3, ("~", "~", "0", "~"), ("~", "~", "0", "~"), ("S", "S", "L", "S"))
    agregar(K3, "C1", ("~", "~", B, "~"), ("~", "~", B, "~"), ("S", "S", "R", "S"))

    # ---------------------------------------------------------------- 3. mover a la derecha al final de la cinta
    quitar("M3", ("~", B, "~", "~"))          # antes iba a M5, el único estado final
    x3, y3 = estados[id_de("M3")]["x"], estados[id_de("M3")]["y"]
    N1 = nuevo("N1", x3, y3 + 200)
    agregar("M3", N1, ("~", B, "~", "~"), ("~", "1", "~", "~"), ("S", "R", "S", "S"))
    def escribir_blanco(desde, x, y, pref, fin_mov="S"):
        """Escribe 0^K en la cinta 2 desde la celda actual hacia la derecha y deja la cabeza al principio."""
        prev = desde
        for j in range(1, K):
            sig = nuevo(f"{pref}_{j}", x + 60 * j, y)
            agregar(prev, sig, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "R", "S", "S")); prev = sig
        if K == 1:
            agregar(prev, "M6", ("~", B, "~", "~"), ("~", "0", "~", "~"), S4)
        else:
            reg = nuevo(f"{pref}_r", x + 60 * K, y)
            agregar(prev, reg, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "L", "S", "S"))
            agregar(reg, reg, ("~", "0", "~", "~"), ("~", "0", "~", "~"), ("S", "L", "S", "S"))
            agregar(reg, "M6", ("~", "1", "~", "~"), ("~", "1", "~", "~"), ("S", "R", "S", "S"))
            agregar(reg, "M6", ("~", B, "~", "~"), ("~", B, "~", "~"), ("S", "R", "S", "S"))
    escribir_blanco(N1, x3, y3 + 200, "N1")

    # ---------------------------------------------------------------- 4. mover a la izquierda desde la primera celda
    x4, y4 = estados[id_de("M4")]["x"], estados[id_de("M4")]["y"]
    N2 = nuevo("N2", x4 + 200, y4 - 200)
    if K == 1:
        agregar("M4", N2, ("~", B, "~", "~"), ("~", "1", "~", "~"), ("S", "L", "S", "S"))
        agregar(N2, "M6", ("~", B, "~", "~"), ("~", "0", "~", "~"), S4)
    else:            # escribe 1 y luego 0^K hacia la izquierda; la cabeza queda en el primer 0
        agregar("M4", N2, ("~", B, "~", "~"), ("~", "1", "~", "~"), ("S", "L", "S", "S"))
        prev = N2
        for j in range(1, K):
            sig = nuevo(f"N2_{j}", x4 + 200 + 60 * j, y4 - 200)
            agregar(prev, sig, ("~", B, "~", "~"), ("~", "0", "~", "~"), ("S", "L", "S", "S")); prev = sig
        agregar(prev, "M6", ("~", B, "~", "~"), ("~", "0", "~", "~"), S4)
    # ---------------------------------------------------------------- 5. llegar a la primera celda al moverse a la izquierda
    agregar("M7", "M6", ("~", B, "~", "~"), ("~", B, "~", "~"), ("S", "R", "S", "S"))

    # ---------------------------------------------------------------- 6. movimiento S (000)
    quitar("M2", ("0", "~", "~", "~"))
    x2, y2 = estados[id_de("M2")]["x"], estados[id_de("M2")]["y"]
    N3 = nuevo("N3", x2, y2 + 200)
    agregar("M2", N3, ("0", "~", "~", "~"), ("0", "~", "~", "~"), ("R", "S", "S", "S"))
    agregar(N3, "M3", ("1", "~", "~", "~"), ("1", "~", "~", "~"), S4)
    agregar(N3, "M6", ("0", "~", "~", "~"), ("0", "~", "~", "~"), S4)

    # ---------------------------------------------------------------- 7. borrar todo el estado anterior de la cinta 3
    quitar("F9", ("~", "~", "~", B))
    xg, yg = estados[id_de("G1")]["x"], estados[id_de("G1")]["y"]
    G0 = nuevo("G0", xg, yg - 200)
    agregar("F9", G0, ("~", "~", "~", B), ("~", "~", "~", B), S4)
    agregar(G0, G0, ("~", "~", "0", "~"), ("~", "~", "0", "~"), ("S", "S", "L", "S"))
    agregar(G0, "G1", ("~", "~", B, "~"), ("~", "~", B, "~"), ("S", "S", "R", "S"))

    # M5 (antes F5, el estado final) ya no se usa
    m5 = id_de("M5")
    assert not any(t[0] == m5 or t[1] == m5 for t in trans)
    del estados[m5]


if not SOLO_FORMATO:
    corregir()

# posiciones de los estados nuevos (en huecos del diagrama original)
POS = {"A7": (820, 600), "A7_2": (960, 600), "A8": (890, 760), "K1": (850, 1090), "K2": (690, 1090), "K3": (850, 1270),
       "ACEPTA": (480, 1090), "N1": (1959, 1967), "N1_1": (2070, 2080), "N1_2": (2190, 2080), "N1_r": (2190, 1960),
       "N2": (2560, 1808), "N2_1": (2560, 1960), "N2_2": (2560, 2110), "N3": (2150, 2240), "G0": (2778, 1370)}
NOMBRES = {"A7_2": "A8", "A8": "A9", "N1": "R1", "N1_1": "R2", "N1_2": "R3", "N1_r": "R4",
           "N2": "L1", "N2_1": "L2", "N2_2": "L3", "N3": "S1"}
for e in estados.values():
    if e["nombre"] in POS:
        e["x"], e["y"] = POS[e["nombre"]]
    if K == 3:
        e["nombre"] = NOMBRES.get(e["nombre"], e["nombre"])

# ---------------------------------------------------------------- escribir en el formato de JFLAP 7.1 (estados, no bloques)
ids = {old: new for new, old in enumerate(sorted(estados))}
xs = [e["x"] for e in estados.values()]; ys = [e["y"] for e in estados.values()]
L = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with JFLAP 7.1.-->', "<structure>",
     "\t<type>turing</type>", "\t<tapes>4</tapes>", "\t<automaton>"]
for old in sorted(estados):
    e = estados[old]
    L.append(f'\t\t<state id="{ids[old]}" name="{e["nombre"]}">')
    L.append(f'\t\t\t<x>{(e["x"] - min(xs)) * 1.0 + 60:.1f}</x>')
    L.append(f'\t\t\t<y>{(e["y"] - min(ys)) * 1.0 + 60:.1f}</y>')
    if e["inicial"]: L.append("\t\t\t<initial/>")
    if old == ACEPTA: L.append("\t\t\t<final/>")
    L.append("\t\t</state>")
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
for o, d, lee, es, mov in sorted(trans, key=lambda t: (estados[t[0]]["nombre"], t[2])):
    L.append("\t\t<transition>")
    L.append(f"\t\t\t<from>{ids[o]}</from>")
    L.append(f"\t\t\t<to>{ids[d]}</to>")
    for k in range(4):
        L.append(f'\t\t\t<read tape="{k+1}">{esc(lee[k])}</read>' if lee[k] else f'\t\t\t<read tape="{k+1}"/>')
        L.append(f'\t\t\t<write tape="{k+1}">{esc(es[k])}</write>' if es[k] else f'\t\t\t<write tape="{k+1}"/>')
        L.append(f'\t\t\t<move tape="{k+1}">{mov[k]}</move>')
    L.append("\t\t</transition>")
L += ["\t</automaton>", "</structure>", ""]
open(dest, "w", encoding="utf-8").write("\n".join(L))
print(len(estados), "estados,", len(trans), "transiciones")
