"""Las tres máquinas del Ejercicio 2 de la Práctica 9 y sus seis entradas (tres que aceptan y tres que no).

Las usan ``herramientas/p9_mtu.py`` (codificaciones, corridas y capturas de JFLAP) y ``tests/test_universal.py``.
"""

PALINDROMOS = """q0, a > q1, B, R
q0, b > q4, B, R
q0, B > qf, B, S
q1, a > q1, a, R
q1, b > q1, b, R
q1, B > q2, B, L
q2, a > q3, B, L
q2, B > qf, B, S
q3, a > q3, a, L
q3, b > q3, b, L
q3, B > q0, B, R
q4, a > q4, a, R
q4, b > q4, b, R
q4, B > q5, B, L
q5, b > q3, B, L
q5, B > qf, B, S"""

CEROS_UNOS = """q0, 0 > q0, 0, R
q0, 1 > q1, 1, R
q0, B > qf, B, S
q1, 1 > q1, 1, R
q1, B > qf, B, S"""

SUMA = """v0, 0 > v1, 0, R
v0, 1 > v1, 1, R
v1, 0 > v1, 0, R
v1, 1 > v1, 1, R
v1, + > v2, +, R
v2, 0 > v3, 0, R
v2, 1 > v3, 1, R
v3, 0 > v3, 0, R
v3, 1 > v3, 1, R
v3, B > d0, B, L
d0, 0 > d0, 1, L
d0, 1 > i0, 0, L
d0, + > z0, B, R
i0, 0 > i0, 0, L
i0, 1 > i0, 1, L
i0, + > i1, +, L
i1, 1 > i1, 0, L
i1, 0 > r0, 1, R
i1, B > r0, 1, R
r0, 0 > r0, 0, R
r0, 1 > r0, 1, R
r0, + > r0, +, R
r0, B > d0, B, L
z0, 1 > z0, B, R
z0, B > qf, B, S"""

MAQUINAS = [
    dict(clave="palindromos", nombre="Palíndromos sobre {a, b}", tipo="formato", texto=PALINDROMOS, inicial="q0",
         finales=["qf"], sigma=["a", "b"], acepta=["", "aba", "abba"], rechaza=["ab", "aab", "abbb"],
         idea="Borra el primer símbolo y recuerda cuál era (q1 para a, q4 para b); va al final, comprueba que el "
              "último símbolo sea el mismo y lo borra (q2 o q5); regresa al principio (q3) y repite. Acepta cuando "
              "ya no queda nada o queda un solo símbolo; si el último no coincide, se detiene en q2 o q5 sin aceptar."),
    dict(clave="ceros-unos", nombre="El lenguaje regular 0*1*", tipo="regular", texto=CEROS_UNOS, inicial="q0",
         finales=["qf"], sigma=["0", "1"], acepta=["", "0011", "111"], rechaza=["10", "0101", "110"],
         idea="Es un AFD escrito como máquina de Turing: q0 lee ceros, q1 lee unos, y un 0 después de un 1 no tiene "
              "regla. Al llegar al blanco pasa a qf sin mover la cabeza (movimiento S)."),
    dict(clave="suma-binaria", nombre="Suma en binario x+y", tipo="aritmética", texto=SUMA, inicial="v0",
         finales=["qf"], sigma=["0", "1", "+"], acepta=["1+1", "10+11", "111+0"], rechaza=["1+", "+1", "1+1+1"],
         idea="v0–v3 revisan el formato: al menos un bit, un solo +, al menos un bit y el final; una entrada mal "
              "formada se detiene sin aceptar. Después repite: resta 1 a y (d0, con préstamo hacia la izquierda), "
              "regresa al + (i0), suma 1 a x (i1, con acarreo) y vuelve al final (r0). Cuando y ya era 0, d0 "
              "llega al + con todos los bits de y en 1: z0 los borra junto con el + y acepta. En la cinta queda x + y."),
]


def esperado(clave: str, w: str) -> tuple[str, str]:
    """Resultado y cinta final esperados según la definición (no según la máquina)."""
    import re
    if clave == "palindromos":
        return ("acepta" if w == w[::-1] else "rechaza"), None
    if clave == "ceros-unos":
        return ("acepta" if re.fullmatch("0*1*", w) else "rechaza"), None
    partes = w.split("+")
    if len(partes) == 2 and all(p and set(p) <= {"0", "1"} for p in partes):
        return "acepta", bin(int(partes[0], 2) + int(partes[1], 2))[2:]
    return "rechaza", None
