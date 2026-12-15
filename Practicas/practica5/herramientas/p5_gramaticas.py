"""Práctica 5, Ejercicios 1 y 2: gramáticas, .jff, órdenes de captura de JFLAP y verificación.

Uso: python3 p5_gramaticas.py <carpeta de la práctica> [--capturar]
"""
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import tc

P = sys.argv[1]
DIR = os.path.join(P, "automatas", "practica5", "gramaticas")
IMG = os.path.join(P, "evidencias", "practica5", "jflap")
os.makedirs(DIR, exist_ok=True)
os.makedirs(IMG, exist_ok=True)
CAP = os.environ.get("TC_CAPTURAS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "capturas-jflap"))  # JFLAP7.1.jar y clases compiladas

G = tc.Gramatica.de_texto
GRAMATICAS = {
    "341": G("S -> aAbB; A -> aA | a; B -> bB | b"),
    "343": G("S -> abSb | a | aAb; A -> bS | aAAb"),
    "propia": G("S -> SaA | B | λ; A -> bA | b | C; B -> cB | c; C -> Cd; D -> d"),
    "344": G("S -> aAB | bBA; A -> aA | λ; B -> bB | λ"),
}
FNG = {
    "344": G("S -> aAB | aA | aB | a | bBA | bB | bA | b; A -> aA | a; B -> bB | b"),
    "propia": G("S -> aA | cB | c | aAT | cBT | cT; T -> aA | aAT; A -> bA | b; B -> cB | c"),
}
CYK = {"341": "aabbb", "343": "abab", "propia": "cabab"}


def leer_jff(ruta):
    """Gramática de un .jff de JFLAP (incluidas variables como B(a) o D(1))."""
    raiz = ET.parse(ruta).getroot()
    prods = [(p.findtext("left"), p.findtext("right") or "") for p in raiz.findall("production")]
    nombres = {}
    libres = [chr(c) for c in range(0x391, 0x3A9) if chr(c).isupper()]

    def fichas(texto):
        return re.findall(r"[A-Z](?:\([^)]*\))?|.", texto)

    def mapa(v):
        if len(v) == 1:
            return v
        if v not in nombres:
            nombres[v] = libres.pop(0)
        return nombres[v]
    reglas = []
    for izq, der in prods:
        reglas.append((mapa(izq), "".join(mapa(f) if f[0].isupper() else f for f in fichas(der))))
    return tc.Gramatica(reglas, "S"), prods


def elegir5(gr, alfabeto, max_si=7):
    si, no = [], []
    for w in tc.palabras(alfabeto, max(9, max_si), 1):
        (si if gr.pertenece(w) else no).append(w)
    def esparcir(l):
        if len(l) <= 5:
            return l
        paso = (len(l) - 1) / 4
        return [l[round(k * paso)] for k in range(5)]
    # cortas para que la fuerza bruta de JFLAP termine
    return esparcir([w for w in si if len(w) <= max_si]), esparcir([w for w in no if len(w) <= 6])


res = {}
for nombre, g in GRAMATICAS.items():
    g.jff(os.path.join(DIR, f"{nombre}.jff"))
for nombre, g in FNG.items():
    g.jff(os.path.join(DIR, f"{nombre}-fng.jff"))
    mal = tc.comparar(lambda w: GRAMATICAS[nombre].pertenece(w) and w != "", g.pertenece, "abc" if nombre == "propia" else "ab", 8 if nombre == "propia" else 10)
    assert not mal, (nombre, mal[:5])

ordenes, multiples = [], []
for nombre in ("341", "343", "propia"):
    jff = os.path.join(DIR, f"{nombre}.jff")
    ordenes.append(f"transformar\t{jff}\t{IMG}/{nombre}\t{DIR}/{nombre}-fnc.jff")
    ordenes.append(f"tipo\t{jff}\t{IMG}/{nombre}-tipo.png")
for nombre in ("344", "propia"):
    ordenes.append(f"tipo\t{DIR}/{nombre}-fng.jff\t{IMG}/{nombre}-fng-tipo.png")
    ordenes.append(f"tipo\t{DIR}/{nombre}.jff\t{IMG}/{nombre}-tipo.png")

if "--capturar" in sys.argv and "--solo-multiples" not in sys.argv:
    with open(os.path.join(DIR, ".ordenes.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(o for o in ordenes if o.startswith("transformar")) + "\n")
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1400x900x24", "java", "-cp", f"{CAP}/JFLAP7.1.jar:{CAP}/build",
                    "Gramaticas", os.path.join(DIR, ".ordenes.txt"), os.path.join(DIR, ".res-gramaticas.txt")],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)

# equivalencia: las FNC exportadas por JFLAP contra la original (sin λ)
for nombre in ("341", "343", "propia"):
    ruta = os.path.join(DIR, f"{nombre}-fnc.jff")
    if not os.path.exists(ruta):
        print("falta", ruta)
        continue
    fnc, prods = leer_jff(ruta)
    alf = "abcd" if nombre == "propia" else "ab"
    mal = tc.comparar(lambda w: GRAMATICAS[nombre].pertenece(w) and w != "", fnc.pertenece, alf, 8 if nombre == "propia" else 10)
    assert not mal, (nombre, mal[:5])
    res[nombre] = {"fnc": prods}

# corridas de equivalencia (mismas cadenas en original y transformada) y CYK
for nombre, alf in (("341", "ab"), ("343", "ab"), ("propia", "abc"), ("344", "ab")):
    si, no = elegir5(GRAMATICAS[nombre], alf, 10 if nombre == "343" else 7)
    res.setdefault(nombre, {})["cadenas"] = [si, no]
    for sufijo in ("", "-fnc" if nombre != "344" else "-fng"):
        jff = os.path.join(DIR, f"{nombre}{sufijo}.jff")
        multiples.append(f"{jff}\t{IMG}/{nombre}{sufijo}-multiple.png\t" + "\x1f".join(si + no))
    if nombre == "propia":
        jff = os.path.join(DIR, "propia-fng.jff")
        multiples.append(f"{jff}\t{IMG}/propia-fng-multiple.png\t" + "\x1f".join(si + no))
for nombre, w in CYK.items():
    assert GRAMATICAS[nombre].pertenece(w)
    ordenes.append(f"cyk\t{DIR}/{nombre}-fnc.jff\t{IMG}/{nombre}-cyk.png\t{w}")

if "--capturar" in sys.argv:
    if "--solo-multiples" in sys.argv:
        multiples = [m for m in multiples if "/343" in m]
    else:
      with open(os.path.join(DIR, ".ordenes.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(o for o in ordenes if not o.startswith("transformar")) + "\n")
      subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1400x900x24", "java", "-cp", f"{CAP}/JFLAP7.1.jar:{CAP}/build",
                    "Gramaticas", os.path.join(DIR, ".ordenes.txt"), os.path.join(DIR, ".res-gramaticas.txt")],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    with open(os.path.join(DIR, ".multiples.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(multiples) + "\n")
    subprocess.run(["xvfb-run", "-a", "java", "-cp", f"{CAP}/JFLAP7.1.jar:{CAP}/build", "Captura",
                    os.path.join(DIR, ".multiples.txt"), os.path.join(DIR, ".res-multiples.txt"), "20000"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)

json.dump(res, open(os.path.join(DIR, "resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v.get("cadenas") for k, v in res.items()}, ensure_ascii=False))
