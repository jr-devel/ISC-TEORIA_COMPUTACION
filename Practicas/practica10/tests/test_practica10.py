"""Práctica 10: detención de M1 y M2, la variante V1, los modelos del Ejercicio 2 y los ejemplos del Ejercicio 3."""

import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "herramientas"))

import p10_maquinas as P  # noqa: E402
from nucleo.gramatica import Gramatica  # noqa: E402
from nucleo.problemas import (META_8, HobbitsOgros, Hanoi, Jarrones, Mochila, Rompecabezas, bfs, hanoi,  # noqa: E402
                              hanoi_cadena, hanoi_gramatica, inversiones, tablero)
from nucleo.errores import ErrorTC  # noqa: E402
from nucleo.turing import ACEPTA, INCONCLUSO, RECHAZA  # noqa: E402


# ------------------------------------------------------------------ Ejercicio 1
@pytest.mark.parametrize("clave", ["m1", "m2"])
def test_casos_de_la_guia(clave):
    d, m = P.MAQUINAS[clave], P.maquina(clave)
    for w in d["acepta"]:
        assert m.correr(w).resultado == ACEPTA, w
    for w in d["rechaza"]:
        assert m.correr(w).resultado == RECHAZA, w


@pytest.mark.parametrize("w,pasos,estado", [("", 1, "qa"), ("01", 7, "qa"), ("10", 7, "qa"), ("0110", 17, "qa"),
                                             ("1100", 19, "qa"), ("0", 1, "q1"), ("1", 1, "q2"), ("00", 2, "q1"),
                                             ("011", 7, "q2"), ("1101", 10, "q2")])
def test_pasos_m1_como_en_autech(w, pasos, estado):
    r = P.maquina("m1").correr(w)
    assert (r.pasos, r.final.estado) == (pasos, estado)


@pytest.mark.parametrize("w,pasos,estado", [("", 1, "qa"), ("abc", 8, "qa"), ("aabbcc", 23, "qa"),
                                             ("aaabbbccc", 46, "qa"), ("aaaabbbbcccc", 77, "qa"), ("a", 1, "q1"),
                                             ("abcc", 7, "q5"), ("aabbc", 13, "q2"), ("acb", 1, "q1"),
                                             ("cba", 0, "q0")])
def test_pasos_m2_como_en_autech(w, pasos, estado):
    r = P.maquina("m2").correr(w)
    assert (r.pasos, r.final.estado) == (pasos, estado)


@pytest.mark.parametrize("clave,hasta", [("m1", 12), ("m2", 8)])
def test_decide_y_respeta_la_cota_con_todas_las_cadenas_cortas(clave, hasta):
    m = P.maquina(clave)
    for w in P.palabras(P.MAQUINAS[clave]["sigma"], hasta):
        r = m.correr(w, P.COTA[clave](len(w)) + 1)
        assert r.resultado != INCONCLUSO, w
        assert r.pasos <= P.COTA[clave](len(w)), w
        assert (r.resultado == ACEPTA) == P.ESPERADO[clave](w), w


@pytest.mark.parametrize("clave", ["m1", "m2"])
def test_cota_con_cadenas_largas_al_azar(clave):
    azar = random.Random(10)
    m, sigma = P.maquina(clave), P.MAQUINAS[clave]["sigma"]
    for _ in range(150):
        n = azar.randint(13, 40)
        if clave == "m2" and azar.random() < 0.3:
            k = n // 3
            w = "a" * k + "b" * k + "c" * k
        else:
            w = "".join(azar.choice(sigma) for _ in range(n))
        r = m.correr(w, P.COTA[clave](len(w)) + 1)
        assert r.resultado != INCONCLUSO and r.pasos <= P.COTA[clave](len(w))
        assert (r.resultado == ACEPTA) == P.ESPERADO[clave](w)


def test_cada_pasada_de_m1_marca_dos_simbolos():
    """El argumento de detención: entre dos visitas a q0 en la celda 0, el número de símbolos sin marcar baja en 2."""
    from nucleo.turing import SimulacionMT
    m = P.maquina("m1")
    s = SimulacionMT(m, "011010")
    sin_marcar = [6]                                   # configuración inicial: q0 en la celda 0
    while not s.detenida:
        c = s.avanzar()
        if c.estado == "q0" and c.cabezas[0] == 0:
            sin_marcar.append(sum(1 for x in c.cintas[0].contenido if x in "01"))
    assert sin_marcar == [6, 4, 2, 0]


def test_v1_reconoce_l1_pero_no_lo_decide():
    v, m = P.maquina("v1"), P.maquina("m1")
    for w in P.palabras("01", 10):
        rv = v.correr(w, 2000)
        if P.en_l1(w):
            assert rv.resultado == ACEPTA and rv.pasos == m.correr(w).pasos
        elif w.count("0") > w.count("1"):
            assert rv.resultado == INCONCLUSO, w           # sobran ceros: corre a la derecha sin fin
            assert rv.final.estado == "qn"
        else:
            assert rv.resultado == RECHAZA and rv.final.estado == "q2"


def test_v1_con_0_avanza_una_celda_por_paso():
    v = P.maquina("v1")
    for limite in (10, 100, 1000):
        r = v.correr("0", limite)
        assert r.resultado == INCONCLUSO and r.final.estado == "qn"
        assert r.final.cabezas[0] == limite             # la cabeza se aleja: nunca repite configuración


def test_tuplas_de_m1_y_m2():
    m1, m2 = P.maquina("m1"), P.maquina("m2")
    assert set(m1.estados) == {"q0", "q1", "q2", "q3", "qa"} and len(m1.transiciones) == 14
    assert set(m2.estados) == {"q0", "q1", "q2", "q3", "q4", "q5", "qa"} and len(m2.transiciones) == 19
    assert "X" in m1.alfabeto_cinta and "X" not in m1.alfabeto
    assert {"X", "Y", "Z"} <= set(m2.alfabeto_cinta)


# ------------------------------------------------------------------ Ejercicio 3: identificadores
def test_afd_de_identificadores():
    for w, esperado in {**P.PRUEBAS_AFD, **P.AUTECH_AFD}.items():
        assert P.IDENTIFICADORES.acepta(w) is esperado, w
    assert P.IDENTIFICADORES.es_completo


@pytest.mark.parametrize("texto,esperado", [("x", True), ("_tmp", True), ("suma2", True), ("a_b_1", True),
                                            ("2x", False), ("", False), ("a-b", False), ("ñ", False)])
def test_identificadores_reales(texto, esperado):
    assert P.es_identificador(texto) is esperado


def test_afd_equivale_a_la_expresion_regular():
    import re
    for w in P.palabras("ld_", 6):
        assert P.IDENTIFICADORES.acepta(w) == bool(re.fullmatch(r"[l_][ld_]*", w)), w


def test_gramatica_de_expresiones():
    g = Gramatica.de_texto("E -> E+T | T\nT -> T*F | F\nF -> (E) | i")
    assert g.pertenece("i+i*i") and g.pertenece("(i+i)*i") and not g.pertenece("i+*i")
    pasos = g.derivacion("i+i*i")
    assert pasos[0][0] == "E" and pasos[-1][0] == "i+i*i"
    assert len(pasos) == 9                                # 8 producciones aplicadas


# ------------------------------------------------------------------ Ejercicio 2: jarrones
def test_jarrones_4_3_2():
    j = Jarrones(4, 3, 2, "a")
    s = j.resolver()
    assert s.longitud == 6 and s.estados[-1] == (2, 3)
    assert j.aplicar(s.acciones) == (2, 3)
    assert len(j.grafica()[0]) == 14
    afd = j.afd()
    assert afd.acepta("".join(s.acciones)) and not afd.acepta("AB")


def test_bezout_decide_lo_mismo_que_la_busqueda():
    for a in range(1, 8):
        for b in range(1, 8):
            for c in range(9):
                for en in ("a", "b", None):
                    j = Jarrones(a, b, c, en)
                    assert (j.resolver() is not None) == j.posible(), (a, b, c, en)


def test_jarrones_imposible():
    j = Jarrones(6, 4, 3, None)
    assert not j.posible() and j.resolver() is None
    with pytest.raises(ErrorTC):
        Jarrones(0, 3, 1)


# ------------------------------------------------------------------ hobbits y ogros
def test_hobbits_y_ogros_3_2():
    p = HobbitsOgros(3, 2)
    s = p.resolver()
    assert s.longitud == 11 and s.estados[-1] == (0, 0, 1)
    assert all(p.seguro(h, o) for h, o, _ in s.estados)
    vertices, _ = p.grafica()
    assert len(vertices) == 16
    afd = p.afd()
    assert p.palabra(s.acciones) == "OoOoHxHoOoO" and afd.acepta(p.palabra(s.acciones))
    assert sorted(afd.alfabeto) == sorted("hoHOx") and not afd.acepta("OoO")


@pytest.mark.parametrize("n,c,longitud", [(4, 2, None), (5, 3, 11), (6, 3, None), (4, 3, 9), (2, 2, 5)])
def test_hobbits_y_ogros_otras_instancias(n, c, longitud):
    s = HobbitsOgros(n, c).resolver()
    assert (s.longitud if s else None) == longitud


# ------------------------------------------------------------------ rompecabezas de 8
def test_rompecabezas_paridad_y_bfs():
    r = Rompecabezas.de_texto("123 456 708")
    assert r.resolver().acciones == ["L"]
    imposible = Rompecabezas.de_texto("123 456 870")
    assert not imposible.resoluble() and imposible.resolver() is None
    assert inversiones((1, 2, 3, 4, 5, 6, 8, 7, 0)) == 1


def test_rompecabezas_la_mitad_es_alcanzable():
    r = Rompecabezas(META_8)
    vertices, _ = r.grafica()
    assert len(vertices) == 181440                         # 9!/2
    assert all(Rompecabezas(v).resoluble() for v in vertices[::997])


def test_rompecabezas_mas_dificil_31_movimientos():
    s = Rompecabezas.de_texto("867 254 301").resolver()
    assert s.longitud == 31
    assert tablero(s.estados[-1]) == ["1 2 3", "4 5 6", "7 8 _"]


def test_rompecabezas_entrada_invalida():
    with pytest.raises(ErrorTC):
        Rompecabezas((1, 1, 2, 3, 4, 5, 6, 7, 0))


def test_paridad_coincide_con_bfs_al_azar():
    azar = random.Random(8)
    for _ in range(20):
        fichas = list(range(9))
        azar.shuffle(fichas)
        r = Rompecabezas(fichas)
        assert (bfs(r.inicio, r.sucesores, r.es_meta) is not None) == r.resoluble()


# ------------------------------------------------------------------ mochila
def test_mochila_ejemplo():
    m = Mochila([2, 3, 4, 5], [3, 4, 5, 6], 5, 7)
    assert m.fuerza_bruta()[0] and m.programacion_dinamica()[0] and m.optimo() == 7
    assert not Mochila([2, 3, 4, 5], [3, 4, 5, 6], 5, 8).programacion_dinamica()[0]
    assert m.codigo() == "10#11#100#101;11#100#101#110;101;111"
    assert m.verificar([0, 1]) and not m.verificar([0, 3]) and not m.verificar([7])


def test_mochila_dp_coincide_con_fuerza_bruta():
    azar = random.Random(4)
    for _ in range(200):
        n = azar.randint(0, 8)
        pesos = [azar.randint(1, 12) for _ in range(n)]
        valores = [azar.randint(0, 15) for _ in range(n)]
        m = Mochila(pesos, valores, azar.randint(0, 30), azar.randint(0, 50))
        fb, dp = m.fuerza_bruta(), m.programacion_dinamica()
        assert fb[0] == dp[0]
        if dp[0]:
            assert m.verificar(dp[1]) and m.verificar(fb[1])


def test_mochila_invalida():
    with pytest.raises(ErrorTC):
        Mochila([1, 2], [1], 3, 1)


# ------------------------------------------------------------------ Hanói
@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_hanoi(n):
    movs = hanoi(n)
    assert len(movs) == 2 ** n - 1
    postes = {"A": list(range(n, 0, -1)), "B": [], "C": []}
    for disco, x, y in movs:
        assert postes[x][-1] == disco and (not postes[y] or postes[y][-1] > disco)
        postes[y].append(postes[x].pop())
    assert postes["C"] == list(range(n, 0, -1))


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_gramatica_de_hanoi_genera_solo_la_solucion(n):
    g = hanoi_gramatica(n)
    w = hanoi_cadena(n)
    assert g.pertenece(w)
    assert g.derivacion(w)[-1][0] == w
    if n > 1:
        assert not g.pertenece(w[::-1]) and not g.pertenece(w[:-1])


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_grafica_de_hanoi(n):
    h = Hanoi(n)
    vertices, _ = h.grafica()
    assert len(vertices) == 3 ** n and h.resolver().longitud == 2 ** n - 1


@pytest.mark.parametrize("clave", sorted(P.AUTECH))
def test_coincide_con_lo_que_mostro_autech(clave):
    """Datos leídos de las capturas: el reproductor de AUTECH muestra pasos + 2 cuadros."""
    m = P.maquina(clave)
    for w, (cuadros, estado, veredicto) in P.AUTECH[clave].items():
        r = m.correr(w, P.LIMITE_AUTECH)
        assert (r.pasos + 2, r.final.estado, r.resultado) == (cuadros, estado, veredicto), w
    if clave == "v1":                              # la cabeza de V1 llegó a la celda 500, como en la captura
        assert m.correr("0", P.LIMITE_AUTECH).final.cabezas[0] == 500
