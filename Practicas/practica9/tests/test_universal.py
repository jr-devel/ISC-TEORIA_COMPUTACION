"""Pruebas de la Práctica 9: codificación ⟨M, w⟩, decodificación, comodín de JFLAP y la MTU de cuatro cintas."""

import json
import sys

import pytest

from conftest import AUTOMATAS, RAIZ, palabras
from nucleo.errores import DefinicionInvalida, ErrorTC
from nucleo.turing import ACEPTA, BLANCO, INCONCLUSO, RECHAZA, MaquinaTuring
from nucleo.universal import (CodificacionInvalida, cargar_mtu, codificar, decodificar, ejecutar, leer_m,
                              simular_mtu)

sys.path.insert(0, str(RAIZ / "herramientas"))
from p9_maquinas import MAQUINAS, esperado  # noqa: E402

MTU_DIR = AUTOMATAS / "practica9" / "mtu"
DATOS = RAIZ / "tests" / "datos" / "jflap_p9.json"
JFLAP = json.loads(DATOS.read_text(encoding="utf-8")) if DATOS.exists() else {}
CASOS = [(d, w) for d in MAQUINAS for w in d["acepta"] + d["rechaza"]]


def maquina(d):
    return MaquinaTuring.de_texto(d["texto"], d["inicial"], d["finales"], d["sigma"], [], "B", d["clave"],
                                  permitir_s=True)


@pytest.fixture(scope="module")
def mtu():
    return cargar_mtu()


@pytest.fixture(scope="module")
def original():
    return cargar_mtu(MTU_DIR / "copstein-melo-jflap71.jff")


# ---------------------------------------------------------------- comodín de JFLAP (~)
class TestComodin:
    def test_lee_cualquier_simbolo_incluido_el_blanco_y_escribe_el_mismo(self):
        m = MaquinaTuring.de_texto("q0, ~|a > q1, ~|b, R|S\nq1, ~|b > qf, ~|b, S|S", "q0", ["qf"], "ab", permitir_s=True)
        assert m.cintas == 2 and "~" not in m.alfabeto_cinta
        r = m.correr(["ab", "a"])
        assert r.resultado == ACEPTA and list(r.cintas) == ["ab", "b"]      # ~ dejó lo que había en la cinta 1
        r = m.correr(["", "a"])                                       # ~ también coincide con el blanco
        assert r.resultado == ACEPTA and list(r.cintas) == ["", "b"]

    def test_dos_reglas_que_se_traslapan_no_son_deterministas(self):
        with pytest.raises(DefinicionInvalida, match="mismo símbolo"):
            MaquinaTuring.de_texto("q0, ~|a > q0, a|a, R|R\nq0, b|~ > q0, b|b, R|R", "q0", [], "ab")

    def test_la_regla_exacta_y_la_de_comodin_no_chocan_si_difieren_en_otra_cinta(self):
        m = MaquinaTuring.de_texto("q0, ~|a > q1, ~|a, S|S\nq0, a|b > q2, a|b, S|S", "q0", ["q1", "q2"], "ab",
                                   permitir_s=True)
        assert m.correr(["a", "b"]).final.estado == "q2" and m.correr(["b", "a"]).final.estado == "q1"

    def test_la_mtu_se_importa_con_sus_comodines(self, mtu, original):
        assert mtu.cintas == 4 and len(mtu.estados) == 50 and len(mtu.transiciones) == 115
        assert mtu.finales == {"ACEPTA"} and sum(1 for t in mtu.transiciones if "~" in t.lee) > 90
        assert len(original.transiciones) == 89 and original.finales == {"M5"}


# ---------------------------------------------------------------- esquema de codificación
class TestCodificacion:
    def test_ejemplo_del_documento(self):
        m = MaquinaTuring.de_texto("q1, a > q2, a, R", "q1", ["q2"], "ab")
        c = codificar(m)
        assert c.con_entrada("ab") == "010101001001110100"         # sección 3, caso C1
        assert c.simbolos == {BLANCO: 3, "a": 1, "b": 2}

    def test_blanco_x3_s_000_y_cero_y_uno_primero(self):
        m = MaquinaTuring.de_texto("v, + > v, B, S\nv, 0 > f, 1, L", "v", ["f"], "+01", permitir_s=True)
        c = codificar(m)
        assert c.simbolos == {BLANCO: 3, "0": 1, "1": 2, "+": 4}
        assert [cod for _, cod in c.transiciones] == ["0100001000101000", "01010010010"]   # (v,+,□,v,S), (v,0,1,f,L)

    def test_varios_estados_de_aceptacion_se_funden_en_q2(self):
        m = MaquinaTuring.de_texto("p, a > x, a, R\np, b > y, b, R\nx, a > p, a, R", "p", ["x", "y"], "ab")
        c = codificar(m)
        assert c.estados == {"p": 1, "x": 2, "y": 2} and len(c.transiciones) == 2   # la que sale de x no se escribe

    def test_estado_inicial_de_aceptacion(self, mtu):
        m = MaquinaTuring.de_texto("p, a > p, a, R", "p", ["p"], "ab")
        c = codificar(m)
        assert all(t.mueve == ("S",) for t, _ in c.transiciones)
        r = ejecutar(c.con_entrada("ba"), mtu, c.nombres(), original=m, w="ba")
        assert r.universal.resultado == ACEPTA and r.coinciden

    def test_solo_una_cinta(self):
        with pytest.raises(ErrorTC, match="una cinta"):
            codificar(MaquinaTuring.de_texto("q0, a|B > q1, a|a, R|R", "q0", ["q1"], "a"))

    def test_ida_y_vuelta(self):
        for d in MAQUINAS:
            m = maquina(d)
            c = codificar(m)
            for w in d["acepta"] + d["rechaza"]:
                m2, w2 = decodificar(c.con_entrada(w), c.nombres())
                assert w2 == w and len(m2.transiciones) == len(c.transiciones)
                # la decodificada es la misma máquina con los estados renombrados
                nombre = {q: f"q{i}" for q, i in c.estados.items()}
                assert {(nombre[t.origen], t.lee, nombre[t.destino], t.escribe, t.mueve) for t, _ in c.transiciones} == \
                    {(t.origen, t.lee, t.destino, t.escribe, t.mueve) for t in m2.transiciones}

    def test_sin_nombres_x1_es_0_y_x2_es_1(self):
        m, w = decodificar("01010100100" + "111" + "0100100")      # δ(q1, X1) = (q2, X1, R); w = X1 X2 X2
        assert w == "011" and {t.lee[0] for t in m.transiciones} == {"0"}


class TestMalFormadas:
    # R1 = δ(q1, X1) = (q2, X1, R) = 01010100100
    @pytest.mark.parametrize("codigo, mensaje, posicion", [
        ("", "vacía", None),
        ("0101x", "0 y 1", 4),
        ("01010100100", "111", None),
        ("111010", "ninguna regla", 0),
        ("01010100111", "5 campos", 0),
        ("0101010010000111", "Movimiento", 9),
        ("01010100100" "11" "01010100100" "111", "no sería determinista", 13),
        ("01010100100" "111" "000", "blanco", 14),
        ("01010100100" "111" "01100", "1 de más", 16),
        ("11" "01010100100" "111", "Separador de reglas", 0),
    ])
    def test_mensaje_y_posicion(self, codigo, mensaje, posicion):
        with pytest.raises(CodificacionInvalida, match=mensaje) as e:
            decodificar(codigo)
        if posicion is not None:
            assert e.value.posicion == posicion and f"carácter {posicion + 1}" in str(e.value)


# ---------------------------------------------------------------- las 18 simulaciones del Ejercicio 2
@pytest.mark.parametrize("d, w", CASOS, ids=[f"{d['clave']}:{w or 'λ'}" for d, w in CASOS])
def test_las_18_simulaciones(d, w, mtu):
    m = maquina(d)
    c = codificar(m)
    r = ejecutar(c.con_entrada(w), mtu, c.nombres(), original=m, w=w)
    resultado, cinta = esperado(d["clave"], w)
    assert r.universal.resultado == r.directa.resultado == resultado
    assert r.coinciden and r.cinta_universal == r.directa.cintas[0]
    if cinta is not None:
        assert r.cinta_universal == cinta                         # la suma
    j = JFLAP.get("corridas", {}).get(f"{d['clave']}:{w}")
    if j:                                                        # lo mismo que respondió JFLAP 7.1
        assert j["mtu"]["resultado"] == r.universal.resultado and j["mtu"]["pasos"] == r.universal.pasos
        assert j["mtu"]["cinta"] == r.cinta_universal and j["directa"]["resultado"] == resultado
        assert {"A": ACEPTA, "R": RECHAZA}[j["lyhng"]["letra"]] == resultado


def test_las_18_codificaciones_del_archivo():
    filas = [ln.split("\t") for ln in (AUTOMATAS / "practica9" / "codificaciones.txt").read_text(encoding="utf-8").splitlines()
             if ln and not ln.startswith("#")]
    assert len(filas) == 18
    for clave, w, resultado, codigo in filas:
        d = next(x for x in MAQUINAS if x["clave"] == clave)
        w = "" if w == "λ" else w
        assert codificar(maquina(d)).con_entrada(w) == codigo and esperado(clave, w)[0] == resultado


# ---------------------------------------------------------------- las correcciones (documento 03)
@pytest.mark.parametrize("reglas, w, ordinaria, en_original, en_corregida", [
    ("q1, a > q2, a, R", "ab", ACEPTA, ("rechaza", "C6", 118), ("acepta", "ACEPTA", 108)),           # C1
    ("q1, a > q3, a, R", "a", RECHAZA, ("acepta", "M5", 69), ("rechaza", "C6", 119)),               # C2
    ("q1, a > q3, a, R\nq3, b > q4, b, L\nq4, a > q2, a, R", "ab", ACEPTA, ("rechaza", "M7", 245),
     ("acepta", "ACEPTA", 474)),                                                                  # C4
    ("q1, a > q3, b, S\nq3, b > q2, b, R", "aa", ACEPTA, ("rechaza", "C6", 187), ("acepta", "ACEPTA", 271)),  # C5
    ("q1, B > q2, B, R", "", ACEPTA, ("rechaza", "C6", 60), ("acepta", "ACEPTA", 124)),               # C6
    ("q1, a > q3, a, L\nq3, B > q2, B, R", "a", ACEPTA, ("rechaza", "M4", 104), ("acepta", "ACEPTA", 258)),  # C9
])
def test_casos_del_documento_de_correcciones(reglas, w, ordinaria, en_original, en_corregida, mtu, original):
    m = MaquinaTuring.de_texto(reglas, "q1", ["q2"], "ab", [], "B", "caso", permitir_s=True)
    x = codificar(m).con_entrada(w)
    assert m.correr(w).resultado == ordinaria
    for u, (resultado, estado, pasos) in ((original, en_original), (mtu, en_corregida)):
        r = u.correr(x, 10_000)
        assert (r.resultado, r.final.estado, r.pasos) == (resultado, estado, pasos)


def test_lamina_225_con_la_cadena_del_informe(original):
    maquina_informe = "010101001001100101010010011001001001000100"
    for w, resultado, estado, pasos in [("0101", RECHAZA, "C6", 419), ("0001", ACEPTA, "M5", 525),
                                        ("1", RECHAZA, "C6", 160), ("0000", ACEPTA, "M5", 477)]:
        x = maquina_informe + "111" + "1".join("0" if s == "0" else "00" for s in w)
        r = original.correr(x, 10_000)
        assert (r.resultado, r.final.estado, r.pasos) == (resultado, estado, pasos)


def test_lamina_225_renumerada_coincide(mtu):
    m = MaquinaTuring.de_texto("q1, 0 > q2, 0, R\nq2, 0 > q2, 0, R\nq2, 1 > q3, 1, R", "q1", ["q3"], "01")
    c = codificar(m)
    assert c.codigo == "010101000100110001010100010011000100100100100"
    for w in ["0101", "0001", "1", "0000", "01", ""]:
        r = ejecutar(c.con_entrada(w), mtu, c.nombres(), original=m, w=w)
        assert r.coinciden, w


@pytest.mark.parametrize("clave, sigma, n", [("393", "01", 3), ("398", "01", 3), ("405", "1+", 3), ("406", "()", 4)])
def test_maquinas_de_la_lista_7(clave, sigma, n, mtu):
    m = MaquinaTuring.de_jff(AUTOMATAS / "practica8" / f"lista7-{clave}.jff", sigma)
    c = codificar(m)
    for w in palabras(sigma, n):
        r = ejecutar(c.con_entrada(w), mtu, c.nombres(), original=m, w=w)
        assert r.coinciden, (clave, w)


# ---------------------------------------------------------------- lo que la MTU sabe de M y el límite de pasos
def test_leer_m_entre_pasos(mtu):
    d = MAQUINAS[1]                                   # 0*1*
    c = codificar(maquina(d))
    s = simular_mtu(mtu, c.con_entrada("0011"), 100_000, guardar=True)
    vistos = []
    while not s.al_final:
        s.avanzar()
        if s.actual.estado == "C9":                      # pasa por C9 al empezar cada paso y al saltar reglas
            di = leer_m(s.actual, c.nombres()).di()
            if not vistos or vistos[-1] != di:
                vistos.append(di)
    assert vistos == ["0 q1 011", "00 q1 11", "001 q3 1", "0011 q3 □", "0011 q2 □"]
    assert s.veredicto() == ACEPTA


def test_maquina_que_no_se_detiene(mtu):
    m = MaquinaTuring.de_texto("q1, a > q1, a, R\nq1, B > q1, B, R", "q1", ["q2"], "a")
    c = codificar(m)
    r = ejecutar(c.con_entrada("a"), mtu, c.nombres(), limite_mtu=3000, limite_m=50, original=m, w="a")
    assert r.universal.resultado == INCONCLUSO and r.directa.resultado == INCONCLUSO


# ---------------------------------------------------------------- las Listas 7 y 8 en la MTU (ampliación del Ejercicio 2)
from p9_listas import MAQUINAS as LISTAS, NUMERICAS, PUNTOS, archivo, generador_m, generador_mtu  # noqa: E402

CASOS_LISTAS = [(d, w) for d in LISTAS if d[3] != "generador" for w in d[5] + d[6]]


@pytest.mark.parametrize("d, w", CASOS_LISTAS, ids=[f"{d[0]}:{w or 'λ'}" for d, w in CASOS_LISTAS])
def test_listas_7_y_8_en_la_mtu(d, w, mtu):
    clave, lista, sigma, tipo, _, acepta, _, esperado = d
    m = MaquinaTuring.de_jff(archivo(clave, lista), list(sigma))
    c = codificar(m)
    r = ejecutar(c.con_entrada(w), mtu, c.nombres(), limite_mtu=20_000_000, original=m, w=w)
    acepta_esp, salida = esperado(w)
    assert r.coinciden and r.universal.resultado == r.directa.resultado == (ACEPTA if acepta_esp else RECHAZA)
    if salida is not None:
        cinta = r.cinta_universal
        assert int(cinta, 2) == int(salida, 2) if clave in NUMERICAS else cinta == salida
    j = JFLAP.get("listas", {}).get("corridas", {}).get(f"{clave}:{w}")
    if j:                                                        # lo mismo que respondió JFLAP 7.1
        assert j["mtu"]["resultado"] == r.universal.resultado and j["mtu"]["pasos"] == r.universal.pasos
        assert j["mtu"]["cinta"] == r.cinta_universal and j["directa"]["resultado"] == r.directa.resultado


def test_las_de_calculo_no_rechazan_nada(mtu):
    for clave, lista, sigma, tipo, *_ in LISTAS:
        if tipo == "calculo":
            m = MaquinaTuring.de_jff(archivo(clave, lista), list(sigma))
            assert all(m.acepta(w, 5000) for w in palabras(sigma, 5)), clave


@pytest.mark.parametrize("clave", ["402", "403"])
def test_generadores_despues_de_n_pasos(clave, mtu):
    m = MaquinaTuring.de_jff(archivo(clave, 7), list("a" if clave == "402" else "01"))
    c = codificar(m)
    for objetivo in PUNTOS[clave]:
        n, _ = generador_m(m, objetivo)
        _, cinta = generador_mtu(mtu, c.con_entrada(""), n, c.nombres())
        assert cinta == objetivo
