"""Reacomoda los estados de un .jff de autómata con Graphviz (dot) para que se lean bien en JFLAP."""
import json, subprocess, sys
import xml.etree.ElementTree as ET
from collections import defaultdict


def leer(ruta):
    arbol = ET.parse(ruta)
    raiz = arbol.getroot()
    aut = raiz.find("automaton")
    if aut is None:
        aut = raiz
    estados = {s.get("id"): s for s in aut.findall("state") + aut.findall("block")}
    aristas = defaultdict(list)
    for t in aut.findall("transition"):
        a = t.findtext("from"); b = t.findtext("to"); r = t.findtext("read") or "λ"
        aristas[(a, b)].append(r)
    return arbol, aut, estados, aristas


def posiciones(estados, aristas, rankdir="LR", motor="dot"):
    ini = [i for i, s in estados.items() if s.find("initial") is not None]
    extra = "mode=KK; overlap=false; sep=\"+18\"; esep=\"+8\";" if motor == "neato" else ""
    lineas = [f"digraph G {{ rankdir={rankdir}; nodesep=0.55; ranksep=0.9; {extra} node [shape=circle,width=0.6,fixedsize=true]; edge [len=1.6];"]
    for i, s in estados.items():
        lineas.append(f'"{i}" [label="{s.get("name")}"];')
    for (a, b), rs in aristas.items():
        lineas.append(f'"{a}" -> "{b}" [label="{",".join(rs)}"];')
    if ini and motor == "dot":
        lineas.append(f'{{ rank=min; "{ini[0]}"; }}')
    lineas.append("}")
    salida = subprocess.run([motor, "-Tjson0"], input="\n".join(lineas), capture_output=True, text=True, check=True).stdout
    g = json.loads(salida)
    pos = {}
    for o in g.get("objects", []):
        if "pos" not in o:
            continue
        x, y = map(float, o["pos"].split(","))
        pos[o["name"]] = (x, y)
    x0, y0, x1, y1 = map(float, g["bb"].split(","))
    return pos, (x1 - x0, y1 - y0), y1


def reacomodar(ruta, destino=None):
    arbol, aut, estados, aristas = leer(ruta)
    if not estados:
        return None
    import math
    mejor = None
    # Se prefiere el trazo cuyo rectángulo se parece más a la proporción del lienzo de JFLAP (≈ 1.35:1);
    # dot de izquierda a derecha es el preferido y neato sólo gana cuando el dibujo sería muy alargado.
    for motor, rd, castigo in (("dot", "LR", 0.0), ("dot", "TB", 0.35), ("neato", "LR", 0.6)):
        pos, (w, h), alto = posiciones(estados, aristas, rd, motor)
        costo = abs(math.log((w + 60) / (h + 60) / 1.35)) + castigo
        if mejor is None or costo < mejor[0]:
            mejor = (costo, pos, alto, motor + rd)
    _, pos, alto, eleccion = mejor
    escala = 1.5
    for i, s in estados.items():
        x, y = pos[i]
        for etiqueta, valor in (("x", 80 + x * escala), ("y", 80 + (alto - y) * escala)):
            nodo = s.find(etiqueta)
            if nodo is None:
                nodo = ET.SubElement(s, etiqueta)
            nodo.text = f"{valor:.1f}"
    arbol.write(destino or ruta, encoding="UTF-8", xml_declaration=True)
    return eleccion


if __name__ == "__main__":
    for r in sys.argv[1:]:
        print(r.rsplit("/", 1)[-1], reacomodar(r))
