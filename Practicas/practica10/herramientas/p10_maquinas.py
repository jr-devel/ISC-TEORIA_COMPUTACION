"""Máquinas del Ejercicio 1 (M1, M2 y la variante V1) y el autómata de identificadores del Ejercicio 3.

Son las mismas que se capturaron en AUTECH (``evidencias/practica10/autech/guia-autech.md``). Las usan
``herramientas/p10_documentos.py`` (tablas, diagramas y corridas) y ``tests/test_practica10.py``.
"""
from __future__ import annotations

import sys
from itertools import product
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ / "src") not in sys.path:
    sys.path.insert(0, str(RAIZ / "src"))

from nucleo.automata import AFD  # noqa: E402
from nucleo.turing import MaquinaTuring  # noqa: E402

# Ejercicio 393: cadenas binarias con tantos 0 como 1.
M1 = """q0, X > q0, X, R
q0, 0 > q1, X, R
q0, 1 > q2, X, R
q0, B > qa, B, R
q1, 0 > q1, 0, R
q1, X > q1, X, R
q1, 1 > q3, X, L
q2, 1 > q2, 1, R
q2, X > q2, X, R
q2, 0 > q3, X, L
q3, 0 > q3, 0, L
q3, 1 > q3, 1, L
q3, X > q3, X, L
q3, B > q0, B, R"""

# Ejercicio 395: a^n b^n c^n, n >= 0.
M2 = """q0, a > q1, X, R
q0, Y > q4, Y, R
q0, B > qa, B, R
q1, a > q1, a, R
q1, Y > q1, Y, R
q1, b > q2, Y, R
q2, b > q2, b, R
q2, Z > q2, Z, R
q2, c > q3, Z, L
q3, a > q3, a, L
q3, b > q3, b, L
q3, Y > q3, Y, L
q3, Z > q3, Z, L
q3, X > q0, X, R
q4, Y > q4, Y, R
q4, Z > q5, Z, R
q4, B > qa, B, R
q5, Z > q5, Z, R
q5, B > qa, B, R"""

# V1: M1 más dos reglas. Con un 0 sin pareja, en vez de detenerse en q1 corre a la derecha para siempre.
V1 = M1 + """
q1, B > qn, B, R
qn, B > qn, B, R"""

MAQUINAS = {
    "m1": dict(nombre="M1: tantos 0 como 1", ejercicio=393, texto=M1, sigma=["0", "1"],
               lenguaje="L₁ = { w ∈ {0,1}* : |w|₀ = |w|₁ }",
               acepta=["", "01", "10", "0110", "1100"], rechaza=["0", "1", "00", "011", "1101"],
               capturas=["0110", "011"]),
    "m2": dict(nombre="M2: aⁿbⁿcⁿ", ejercicio=395, texto=M2, sigma=["a", "b", "c"],
               lenguaje="L₂ = { aⁿbⁿcⁿ : n ≥ 0 }",
               acepta=["", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc"],
               rechaza=["a", "abcc", "aabbc", "acb", "cba"], capturas=["aabbcc", "aabbc"]),
    "v1": dict(nombre="V1: reconoce L₁ sin decidirlo", ejercicio=393, texto=V1, sigma=["0", "1"],
               lenguaje="L₁ = { w ∈ {0,1}* : |w|₀ = |w|₁ }",
               acepta=["01"], rechaza=["1"], no_para=["0"], capturas=["0"]),
}


def maquina(clave: str) -> MaquinaTuring:
    d = MAQUINAS[clave]
    return MaquinaTuring.de_texto(d["texto"], "q0", ["qa"], alfabeto=d["sigma"], nombre=d["nombre"])


def en_l1(w: str) -> bool:
    return w.count("0") == w.count("1")


def en_l2(w: str) -> bool:
    n = len(w) // 3
    return w == "a" * n + "b" * n + "c" * n


ESPERADO = {"m1": en_l1, "m2": en_l2, "v1": en_l1}


def cota_m1(n: int) -> int:
    """Cota de pasos de M1 con |w| = n: a lo más n/2 + 1 pasadas de ida y vuelta, cada una de ≤ 2n + 2 pasos."""
    return (n // 2 + 1) * (2 * n + 2)


def cota_m2(n: int) -> int:
    """Cota de pasos de M2 con |w| = n: a lo más n/3 + 1 pasadas, cada una de ≤ 2n + 2 pasos, más la revisión final."""
    return (n // 3 + 1) * (2 * n + 2) + n + 1


COTA = {"m1": cota_m1, "m2": cota_m2}


def palabras(sigma, hasta: int):
    for n in range(hasta + 1):
        for t in product(sigma, repeat=n):
            yield "".join(t)


# Lo que mostró AUTECH en cada corrida capturada: (cuadros del reproductor, estado final, mensaje).
# El reproductor cuenta la configuración inicial y la del veredicto además de las transiciones: cuadros = pasos + 2.
AUTECH = {
    "m1": {"": (3, "qa", "acepta"), "01": (9, "qa", "acepta"), "10": (9, "qa", "acepta"),
           "0110": (19, "qa", "acepta"), "1100": (21, "qa", "acepta"), "0": (3, "q1", "rechaza"),
           "1": (3, "q2", "rechaza"), "00": (4, "q1", "rechaza"), "011": (9, "q2", "rechaza"),
           "1101": (12, "q2", "rechaza")},
    "m2": {"": (3, "qa", "acepta"), "abc": (10, "qa", "acepta"), "aabbcc": (25, "qa", "acepta"),
           "aaabbbccc": (48, "qa", "acepta"), "aaaabbbbcccc": (79, "qa", "acepta"), "a": (3, "q1", "rechaza"),
           "abcc": (9, "q5", "rechaza"), "aabbc": (15, "q2", "rechaza"), "acb": (3, "q1", "rechaza"),
           "cba": (2, "q0", "rechaza")},
    # V1 con 0: AUTECH para a los 500 pasos y dice «Simulación no concluyente».
    "v1": {"0": (502, "qn", "inconcluso"), "1": (3, "q2", "rechaza"), "01": (9, "qa", "acepta")},
}
LIMITE_AUTECH = 500


# Ejercicio 3: identificadores. Clases de símbolos: l = letra, d = dígito, _ = guion bajo.
IDENTIFICADORES = AFD(["q0", "q1", "q2"], ["l", "d", "_"], "q0", ["q1"],
                      [("q0", "l", "q1"), ("q0", "_", "q1"), ("q0", "d", "q2"),
                       ("q1", "l", "q1"), ("q1", "d", "q1"), ("q1", "_", "q1"),
                       ("q2", "l", "q2"), ("q2", "d", "q2"), ("q2", "_", "q2")],
                      nombre="Identificadores (l | _)(l | d | _)*")
REGEX_IDENTIFICADORES = "(l + _)(l + d + _)*"
PRUEBAS_AFD = {"l_d": True, "_": True, "ldl": True, "dl": False, "": False}
# Lo que respondió AUTECH (Expresiones regulares → Construir). En lugar de ldl se probó ldll.
AUTECH_AFD = {"l_d": True, "_": True, "ldll": True, "dl": False, "": False}


def clase(c: str) -> str:
    """Convierte un carácter real a su clase (l, d, _) para el AFD; otro carácter queda igual y el AFD lo rechaza."""
    if c == "_":
        return "_"
    if c.isascii() and c.isalpha():
        return "l"
    if c.isascii() and c.isdigit():
        return "d"
    return c


def es_identificador(texto: str) -> bool:
    w = "".join(clase(c) for c in texto)
    return bool(w) and set(w) <= {"l", "d", "_"} and IDENTIFICADORES.acepta(w)
