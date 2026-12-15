"""Pruebas de la Práctica 8: máquinas de Turing (cinta, validación, simulación, JFLAP, reporte y MTU)."""

import json
import sys

import pytest

from conftest import AUTOMATAS, RAIZ, palabras
from nucleo.errores import DefinicionInvalida, ErrorTC
from nucleo.turing import (ACEPTA, BLANCO, INCONCLUSO, RECHAZA, Cinta, MaquinaTuring, SimulacionMT,
                           TransicionMT, procesar_lote)
from nucleo.universal import CodificacionInvalida, codificar, decodificar, ejecutar

sys.path.insert(0, str(RAIZ / "herramientas"))
from p8_catalogo import CATALOGO  # noqa: E402

P8 = AUTOMATAS / "practica8"
DATOS = RAIZ / "tests" / "datos" / "jflap_p8.json"
JFLAP = json.loads(DATOS.read_text(encoding="utf-8")) if DATOS.exists() else {}
SIGMA = {"393": "01", "394": "01", "395": "abc", "396": "01", "397": "01", "398": "01", "399": "1", "400": "ab",
         "401": "1", "402": "a", "403": "01", "404": "01", "405": "1+", "406": "()", "407": "1*", "408": "ab"}

PALINDROMOS = """q0, a > q1, B, R
q0, b > q4, B, R
q0, B > qf, B, R
q1, a > q1, a, R
q1, b > q1, b, R
q1, B > q2, B, L
q2, a > q3, B, L
q2, B > qf, B, R
q3, a > q3, a, L
q3, b > q3, b, L
q3, B > q0, B, R
q4, a > q4, a, R
q4, b > q4, b, R
q4, B > q5, B, L
q5, b > q3, B, L
q5, B > qf, B, R"""


@pytest.fixture
def palindromos():
    return MaquinaTuring.de_texto(PALINDROMOS, "q0", ["qf"], "ab")


def del_catalogo(clave, permitir_s=True):
    c = CATALOGO[clave]
    return MaquinaTuring.de_texto("\n".join(c["transiciones"]), c["inicial"], c["finales"], SIGMA[clave],
                                  permitir_s=permitir_s)


# ---------------------------------------------------------------- cinta
class TestCinta:
    def test_lectura_fuera_del_contenido_es_blanco(self):
        c = Cinta("ab", 0)
        assert c.leer(0) == "a" and c.leer(-1) == BLANCO and c.leer(5) == BLANCO

    def test_crece_a_la_izquierda(self):
        c = Cinta("ab", 0).escribir(-2, "x")
        assert c.inicio == -2 and c.celdas == "x" + BLANCO + "ab" and c.contenido == "x" + BLANCO + "ab"

    def test_crece_a_la_derecha(self):
        c = Cinta("ab", 0).escribir(4, "y")
        assert c.celdas == "ab" + BLANCO * 2 + "y" and c.rango == (0, 4)

    def test_cinta_vacia(self):
        c = Cinta("", 0).escribir(-3, "z")
        assert c.inicio == -3 and c.contenido == "z" and Cinta().rango == (0, -1)

    def test_maquina_que_crece_por_ambos_lados(self):
        # escribe 1 a la izquierda del inicio y 2 a la derecha del final
        m = MaquinaTuring.de_texto("""q0, a > q0, a, R
q0, B > q1, 2, L
q1, a > q1, a, L
q1, B > qf, 1, L""", "q0", ["qf"], "a")
        r = m.correr("aa")
        assert r.resultado == ACEPTA and r.cintas == ["1aa2"] and r.final.cintas[0].inicio == -1
        assert r.final.di() == "qf □1aa2"

    def test_descripcion_instantanea(self, palindromos):
        s = SimulacionMT(palindromos, "aba")
        s.completar()
        dis = s.descripciones()
        assert dis[0] == "q0 aba" and dis[1] == "q1 ba" and dis[-1].startswith("qf")


# ---------------------------------------------------------------- validación
class TestValidacion:
    def test_formato_de_texto(self):
        with pytest.raises(DefinicionInvalida, match="formato"):
            MaquinaTuring.de_texto("q0, a, q1, b, R", "q0", [])

    def test_movimiento_invalido(self):
        with pytest.raises(DefinicionInvalida, match="L o R"):
            MaquinaTuring.de_texto("q0, a > q1, b, S", "q0", [], "a")

    def test_s_permitido_al_importar(self):
        assert MaquinaTuring.de_texto("q0, a > q1, b, S", "q0", [], "a", permitir_s=True).usa_s()

    def test_no_determinista(self):
        with pytest.raises(DefinicionInvalida, match="determinista"):
            MaquinaTuring.de_texto("q0, a > q1, b, R\nq0, a > q2, a, L", "q0", [], "a")

    def test_blanco_en_sigma(self):
        with pytest.raises(DefinicionInvalida, match="blanco"):
            MaquinaTuring(["q0"], ["a", BLANCO], ["a"], BLANCO, "q0", [], [])

    def test_simbolo_fuera_de_gamma(self):
        t = TransicionMT("q0", ("a",), "q0", ("z",), ("R",))
        with pytest.raises(DefinicionInvalida, match="Γ"):
            MaquinaTuring(["q0"], ["a"], ["a", BLANCO], BLANCO, "q0", [], [t])

    def test_sigma_dentro_de_gamma(self):
        m = MaquinaTuring(["q0"], ["a", "b"], [BLANCO], BLANCO, "q0", [], [])
        assert set(m.alfabeto) <= set(m.alfabeto_cinta)

    def test_estado_inicial_y_finales(self):
        with pytest.raises(DefinicionInvalida, match="inicial"):
            MaquinaTuring(["q0"], ["a"], ["a"], BLANCO, "q9", [], [])
        with pytest.raises(DefinicionInvalida, match="aceptación"):
            MaquinaTuring(["q0"], ["a"], ["a"], BLANCO, "q0", ["qf"], [])

    def test_entrada_fuera_de_sigma(self, palindromos):
        with pytest.raises(ErrorTC, match="Σ"):
            palindromos.correr("abc")

    def test_varias_cintas_inconsistentes(self):
        with pytest.raises(DefinicionInvalida, match="cinta"):
            MaquinaTuring.de_texto("q0, a|B > q0, a|a, R|R\nq0, b > q1, b, R", "q0", [], "ab")


# ---------------------------------------------------------------- simulación
class TestSimulacion:
    def test_palindromos(self, palindromos):
        for w in palabras("ab", 8):
            assert palindromos.acepta(w) == (w == w[::-1]), w

    def test_avanzar_y_retroceder(self, palindromos):
        s = SimulacionMT(palindromos, "ab")
        s.avanzar()
        s.avanzar()
        c2 = s.actual
        s.avanzar()
        s.retroceder()
        assert s.actual == c2 and s.pasos == 2 and s.usada.origen == "q1"
        s.ir(0)
        assert s.pasos == 0 and s.usada is None

    def test_no_avanza_despues_de_detenerse(self, palindromos):
        s = SimulacionMT(palindromos, "ab")
        s.completar()
        assert s.veredicto() == RECHAZA and s.al_final
        with pytest.raises(ErrorTC, match="detuvo"):
            s.avanzar()

    def test_maquina_que_no_se_detiene_es_inconclusa(self):
        m = MaquinaTuring.de_texto("q0, a > q0, a, R\nq0, B > q0, B, R", "q0", ["qf"], "a")
        r = m.correr("a", limite=500)
        assert r.resultado == INCONCLUSO and r.pasos == 500
        s = SimulacionMT(m, "a", limite=20)
        s.completar()
        assert s.veredicto() == INCONCLUSO
        with pytest.raises(ErrorTC, match="límite"):
            s.avanzar()

    def test_se_detiene_al_entrar_a_un_estado_de_aceptacion(self):
        # qf tiene una transición, pero al entrar a qf la máquina ya se detuvo (como en JFLAP)
        m = MaquinaTuring.de_texto("q0, a > qf, a, R\nqf, B > qf, B, R", "q0", ["qf"], "a")
        r = m.correr("a")
        assert r.resultado == ACEPTA and r.pasos == 1

    def test_dos_cintas(self):
        m = del_catalogo("407")
        r = m.correr("11*111")
        assert r.resultado == ACEPTA and r.cintas[1] == "1" * 6
        assert m.correr("1*1*1").resultado == RECHAZA

    def test_reporte_por_lotes(self, palindromos):
        rep = procesar_lote(palindromos, ["", "aba", "ab"], limite=100)
        assert [f.resultado for f in rep.filas] == [ACEPTA, ACEPTA, RECHAZA]
        assert rep.resumen() == {ACEPTA: 2, RECHAZA: 1, INCONCLUSO: 0}
        assert "| aba | acepta |" in rep.markdown() and rep.csv().splitlines()[0] == "cadena,resultado,pasos,cinta_final"


# ---------------------------------------------------------------- formatos y S
class TestFormatos:
    @pytest.mark.parametrize("clave", sorted(CATALOGO))
    def test_jff_del_ejercicio_1(self, clave):
        m = MaquinaTuring.de_jff(P8 / f"lista7-{clave}.jff", SIGMA[clave])
        assert set(m.transiciones) == set(del_catalogo(clave).transiciones)
        assert m.inicial == CATALOGO[clave]["inicial"] and sorted(m.finales) == CATALOGO[clave]["finales"]

    def test_ida_y_vuelta_jff(self, palindromos, tmp_path):
        otra = MaquinaTuring.de_jff(palindromos.a_jff(tmp_path / "p.jff"), "ab")
        assert set(otra.transiciones) == set(palindromos.transiciones)
        dos = del_catalogo("408")
        otra2 = MaquinaTuring.de_jff(dos.a_jff(tmp_path / "d.jff"), "ab")
        assert otra2.cintas == 2 and set(otra2.transiciones) == set(dos.transiciones)

    @pytest.mark.parametrize("clave", [c for c in sorted(CATALOGO) if CATALOGO[c]["cintas"] == 1])
    def test_sin_movimiento_s_es_equivalente(self, clave):
        m = del_catalogo(clave)
        sin = m.sin_movimiento_s()
        assert not sin.usa_s()
        for w in list(palabras(SIGMA[clave], 5))[:120]:
            a, b = m.correr(w, 3000), sin.correr(w, 3000)
            assert a.resultado == b.resultado and a.cintas == b.cintas, w


# ---------------------------------------------------------------- comparación con JFLAP
@pytest.mark.parametrize("clave", sorted(k for k in JFLAP if "multiple" in JFLAP[k]))
def test_mismos_resultados_que_jflap(clave):
    """Las mismas cadenas que se corrieron en JFLAP (Multiple Run) dan el mismo resultado en el software."""
    d = JFLAP[clave]["multiple"]
    assert d["estado"] == "OK" and len(d["veredictos"]) == len(d["cadenas"])
    m = MaquinaTuring.de_jff(P8 / f"lista7-{clave}.jff", SIGMA[clave])
    for w, v in zip(d["cadenas"], d["veredictos"]):
        assert (m.correr(w).resultado == ACEPTA) == (v == "Accept"), (clave, w)


@pytest.mark.parametrize("clave", sorted(k for k in JFLAP if JFLAP[k].get("pasos")))
def test_paso_a_paso_de_jflap(clave):
    """Con el número de pasos que se dio en JFLAP con Step, el software llega a una máquina detenida
    (o, en los generadores, sigue sin detenerse)."""
    m = MaquinaTuring.de_jff(P8 / f"lista7-{clave}.jff", SIGMA[clave])
    for tipo, p in JFLAP[clave]["pasos"].items():
        r = m.correr(p["cadena"], p["pasos"])
        esperado = {"aceptada": ACEPTA, "rechazada": RECHAZA, "generada": INCONCLUSO}[tipo]
        assert r.resultado == esperado and r.pasos == p["pasos"], (clave, tipo)


# ---------------------------------------------------------------- máquina universal (puntaje adicional)
class TestUniversal:
    def test_ejemplo_a_mano(self):
        # (q1, X2, X2, q1, R), (q1, X3, X3, q1, R), (q1, X1, X1, q2, R) con la entrada X2 X2 X3:
        # recorre la entrada y acepta al llegar al blanco (X1)
        codigo = "11".join(["010010010100", "01000100010100", "01010100100"]) + "111" + "001001000"
        m, w = decodificar(codigo)
        assert len(m.transiciones) == 3 and w == "aab"
        r = m.correr(w)
        assert r.resultado == ACEPTA and r.pasos == 4 and r.final.estado == "q2"

    @pytest.mark.parametrize("clave", ["393", "395", "398", "405", "406"])
    def test_ida_y_vuelta_y_misma_ejecucion(self, clave):
        m = del_catalogo(clave)
        c = codificar(m)
        assert set(c.codigo) <= {"0", "1"} and "111" not in c.codigo
        for w in list(palabras(SIGMA[clave], 4))[:25]:
            r = ejecutar(c.con_entrada(w), c.tabla_simbolos(), original=m, w=w)
            assert r.coinciden and r.entrada == w, (clave, w)

    def test_decodificar_reconstruye_la_maquina(self, palindromos):
        c = codificar(palindromos)
        m, w = decodificar(c.con_entrada("abba"), c.tabla_simbolos())
        assert w == "abba" and len(m.transiciones) == len(palindromos.transiciones)
        assert m.inicial == "q1" and m.finales == {"q2"}
        assert all(m.acepta(x) == palindromos.acepta(x) for x in palabras("ab", 6))

    @pytest.mark.parametrize("codigo, mensaje", [
        ("", "vacía"),
        ("0102", "0 y 1"),
        ("010010001001", "111"),
        ("1110", "ninguna transición"),
        ("01001000100100011101", "Movimiento"),
        ("0100100010010110100100010010111", "no sería determinista"),
        ("010010001001111", "5 campos"),
        ("0100100010010111010", "blanco"),
        ("01001000100101110110", "separador"),
    ])
    def test_codificaciones_mal_formadas(self, codigo, mensaje):
        with pytest.raises(CodificacionInvalida, match=mensaje):
            decodificar(codigo)

    def test_posicion_del_error(self):
        with pytest.raises(CodificacionInvalida) as e:
            decodificar("01001000100100011101")
        assert e.value.posicion == 12 and "carácter 13" in str(e.value)

    def test_mtu_con_una_maquina_que_no_se_detiene(self):
        m = MaquinaTuring.de_texto("q0, a > q0, a, R\nq0, B > q0, B, R", "q0", ["qf"], "a")
        c = codificar(m)
        r = ejecutar(c.con_entrada("a"), c.tabla_simbolos(), limite=300, original=m, w="a")
        assert r.universal.resultado == INCONCLUSO and r.coinciden
