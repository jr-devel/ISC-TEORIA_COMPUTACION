"""Pruebas del autómata de pila (Práctica 6): pila, transiciones λ, criterios, simulación y JFLAP."""

import json
import re

import pytest

from conftest import AUTOMATAS, RAIZ, palabras
from nucleo.errores import DefinicionInvalida, ErrorTC
from nucleo.pila import (FINAL, RAMAS, RECORRIDO, VACIA, AnimacionAP, AutomataPila, Configuracion,
                         SimulacionAP, TransicionAP)

PDA = AUTOMATAS / "practica6" / "pda"
JFLAP = json.loads((RAIZ / "tests" / "datos" / "jflap_p6.json").read_text(encoding="utf-8"))

# a^n b^n (n ≥ 0) por estado final: el ejemplo del Anexo de la práctica
ANBN = """q0, a, Z ; q0, YZ
q0, a, Y ; q0, YY
q0, b, Y ; q1, λ
q1, b, Y ; q1, λ
q1, λ, Z ; q2, Z
q0, λ, Z ; q2, Z"""


@pytest.fixture
def anbn():
    return AutomataPila.de_texto(ANBN, "q0", ["q2"])


def es_anbn(w):
    n = len(w) // 2
    return w == "a" * n + "b" * n


# ---------------------------------------------------------------- operaciones de pila
class TestPila:
    def test_configuracion_inicial(self, anbn):
        c = anbn.inicio()
        assert c == Configuracion("q0", 0, "Z") and c.tope == "Z"

    def test_apilar_deja_el_primer_simbolo_en_el_tope(self, anbn):
        t = TransicionAP("q0", "a", "Z", "q0", "YZ")
        c = anbn.mover(anbn.inicio(), t)
        assert c.pila == "YZ" and c.tope == "Y" and c.leidos == 1

    def test_retirar_y_apilar_cadenas(self):
        ap = AutomataPila(["p"], "a", "XYZ", "p", "Z", [], [("p", "a", "XY", "p", "ZZ")])
        c = ap.mover(Configuracion("p", 0, "XYZ"), ap.transiciones[0])
        assert c.pila == "ZZZ"
        # retirar una cadena exige que esté completa en el tope
        assert ap.aplicables(Configuracion("p", 0, "XZ"), "a") == []

    def test_retirar_lambda_no_toca_la_pila(self):
        ap = AutomataPila(["p"], "a", "AZ", "p", "Z", [], [("p", "a", "", "p", "A")])
        c = ap.mover(ap.inicio(), ap.transiciones[0])
        assert c.pila == "AZ"          # no retira nada y apila A encima de Z

    def test_con_pila_vacia_solo_aplican_transiciones_que_no_retiran(self):
        ap = AutomataPila(["p", "q"], "a", "Z", "p", "Z", [],
                          [("p", "a", "Z", "p", ""), ("p", "a", "", "q", "")])
        vacia = Configuracion("p", 0, "")
        assert [t.destino for t in ap.aplicables(vacia, "a")] == ["q"]

    def test_transicion_lambda_no_consume_entrada(self, anbn):
        t = next(t for t in anbn.transiciones if t.es_lambda and t.origen == "q0")
        c = anbn.mover(anbn.inicio(), t)
        assert c.leidos == 0 and c.estado == "q2" and c.pendiente("ab") == "ab"

    def test_texto_de_configuracion(self, anbn):
        assert Configuracion("q1", 1, "YZ").texto("ab") == "(q1, b, YZ)"
        assert Configuracion("q2", 2, "").texto("ab") == "(q2, λ, λ)"


# ---------------------------------------------------------------- definición
class TestDefinicion:
    def test_de_texto_deduce_alfabetos(self, anbn):
        assert anbn.alfabeto == ("a", "b") and set(anbn.alfabeto_pila) == {"Y", "Z"}
        assert anbn.estados == ("q0", "q1", "q2") and anbn.finales == {"q2"}

    @pytest.mark.parametrize("texto, mensaje", [
        ("q0, a ; q1, Z", "formato"),
        ("q0, a, Z ; q1", "formato"),
    ])
    def test_de_texto_rechaza_lineas_mal_escritas(self, texto, mensaje):
        with pytest.raises(DefinicionInvalida, match=mensaje):
            AutomataPila.de_texto(texto, "q0", [])

    def test_estado_inicial_desconocido(self):
        with pytest.raises(DefinicionInvalida, match="inicial"):
            AutomataPila(["q0"], "a", "Z", "q9", "Z", [], [])

    def test_simbolo_de_pila_desconocido(self):
        with pytest.raises(DefinicionInvalida, match="Γ"):
            AutomataPila(["q0"], "a", "Z", "q0", "Z", [], [("q0", "a", "Z", "q0", "XZ")])

    def test_lee_simbolo_fuera_de_sigma(self):
        with pytest.raises(DefinicionInvalida, match="Σ"):
            AutomataPila(["q0"], "a", "Z", "q0", "Z", [], [("q0", "b", "Z", "q0", "Z")])

    def test_palabra_con_simbolos_fuera_de_sigma(self, anbn):
        with pytest.raises(ErrorTC, match="Σ"):
            anbn.explorar("abc")

    def test_criterio_invalido(self):
        with pytest.raises(DefinicionInvalida, match="criterio"):
            AutomataPila(["q0"], "a", "Z", "q0", "Z", [], [], criterio="otro")

    def test_determinismo(self, anbn):
        # q0 tiene «a, Z» y «λ, Z»: no es determinista
        assert anbn.tipo == "APND"
        sin_lambda = AutomataPila.de_texto(ANBN.rsplit("\n", 1)[0], "q0", ["q2"])
        assert sin_lambda.tipo == "APD"

    def test_ida_y_vuelta_jff(self, anbn, tmp_path):
        ruta = anbn.a_jff(tmp_path / "anbn.jff")
        otro = AutomataPila.de_jff(ruta)
        assert set(otro.transiciones) == set(anbn.transiciones)
        assert otro.inicial == "q0" and otro.finales == {"q2"}
        assert all(otro.acepta(w) == anbn.acepta(w) for w in palabras("ab", 8))

    def test_de_jff_rechaza_otros_tipos(self):
        fa = next(p for p in AUTOMATAS.rglob("*.jff") if "<type>fa</type>" in p.read_text(encoding="utf-8"))
        with pytest.raises(DefinicionInvalida, match="pila"):
            AutomataPila.de_jff(fa)

    def test_ida_y_vuelta_dict(self, anbn):
        assert AutomataPila.de_dict(anbn.a_dict()).a_dict() == anbn.a_dict()


# ---------------------------------------------------------------- aceptación
class TestAceptacion:
    def test_anbn_exhaustivo(self, anbn):
        for w in palabras("ab", 10):
            assert anbn.acepta(w) == es_anbn(w), w

    def test_mismo_lenguaje_con_pila_vacia(self):
        # a^n b^n, n ≥ 1, por pila vacía
        ap = AutomataPila.de_texto("""q0, a, Z ; q0, YZ
q0, a, Y ; q0, YY
q0, b, Y ; q1, λ
q1, b, Y ; q1, λ
q1, λ, Z ; q1, λ""", "q0", [], criterio=VACIA)
        for w in palabras("ab", 10):
            assert ap.acepta(w) == (es_anbn(w) and w != ""), w

    def test_el_criterio_cambia_el_lenguaje(self, anbn):
        # con pila vacía este autómata nunca vacía la pila (q2 conserva Z): no acepta nada
        anbn.criterio = VACIA
        assert not any(anbn.acepta(w) for w in palabras("ab", 8))

    def test_estado_final_exige_consumir_toda_la_entrada(self, anbn):
        e = anbn.explorar("aab")
        assert e.resultado == "rechaza"

    def test_inconcluso_si_una_transicion_lambda_apila_sin_fin(self):
        ap = AutomataPila.de_texto("q0, λ, Z ; q0, XZ\nq0, λ, X ; q0, XX\nq0, a, X ; q1, X", "q0", ["q2"])
        # la rama λ crece sin fin y ninguna acepta: no se puede afirmar que rechaza
        assert ap.explorar("", limite=500).resultado == "inconcluso"
        assert ap.explorar("a", limite=500).resultado == "inconcluso"
        s = SimulacionAP(ap, "", max_activas=50)
        s.completar(maximo=200)
        assert s.veredicto() in ("inconcluso", None)

    def test_ciclo_lambda_que_no_crece_termina(self):
        ap = AutomataPila.de_texto("q0, λ, Z ; q1, Z\nq1, λ, Z ; q0, Z", "q0", ["q2"])
        assert ap.explorar("").resultado == "rechaza"
        s = SimulacionAP(ap, "")
        s.completar()
        assert s.veredicto() == "rechaza" and len(s.pasos) <= 4

    def test_recorrido_que_acepta_es_el_mas_corto(self, anbn):
        e = anbn.explorar("aabb")
        assert [c.estado for _, c in e.camino] == ["q0", "q0", "q0", "q1", "q1", "q2"]
        assert e.camino[-1][1] == Configuracion("q2", 4, "Z")

    def test_rechazo_muestra_el_recorrido_que_mas_avanza(self, anbn):
        e = anbn.explorar("aaab")
        assert e.resultado == "rechaza" and e.camino[-1][1] == Configuracion("q1", 4, "YYZ")


# ---------------------------------------------------------------- simulación por ramas
class TestSimulacion:
    def test_ramas_del_ejemplo(self, anbn):
        s = SimulacionAP(anbn, "ab")
        assert s.actual.configuraciones == (Configuracion("q0", 0, "Z"),)
        s.avanzar()
        assert set(s.actual.configuraciones) == {Configuracion("q0", 1, "YZ"), Configuracion("q2", 0, "Z")}
        s.completar()
        assert s.veredicto() == "acepta"

    def test_retroceder(self, anbn):
        s = SimulacionAP(anbn, "aabb")
        s.avanzar(); s.avanzar()
        antes = s.actual
        s.avanzar(); s.retroceder()
        assert s.actual is antes
        s.retroceder(); s.retroceder(); s.retroceder()
        assert s.indice == 0

    def test_no_avanza_despues_de_terminar(self, anbn):
        s = SimulacionAP(anbn, "ba")
        s.completar()
        assert s.veredicto() == "rechaza"
        with pytest.raises(ErrorTC):
            s.avanzar()

    @pytest.mark.parametrize("archivo", sorted(PDA.glob("*.jff")), ids=lambda p: p.stem)
    def test_ramas_y_busqueda_coinciden(self, archivo):
        clave = archivo.stem.removeprefix("lista5-")
        ap = AutomataPila.de_jff(archivo, JFLAP[clave]["criterio"])
        for w, _ in JFLAP[clave]["cadenas"]:
            s = SimulacionAP(ap, w)
            s.completar()
            assert (s.veredicto() == "acepta") == ap.acepta(w), w


# ---------------------------------------------------------------- comparación con JFLAP
@pytest.mark.parametrize("clave", sorted(JFLAP), ids=str)
def test_mismos_veredictos_que_jflap(clave):
    datos = JFLAP[clave]
    ap = AutomataPila.de_jff(PDA / f"lista5-{clave}.jff", datos["criterio"])
    for w, veredicto in datos["cadenas"]:
        assert ap.acepta(w) == (veredicto == "Accept"), (clave, w)


@pytest.mark.parametrize("clave", sorted(JFLAP), ids=str)
def test_paso_a_paso_igual_que_jflap(clave):
    """JFLAP, después de n pasos con Step by State, llegó a la misma configuración que el recorrido del software."""
    datos = JFLAP[clave]
    ap = AutomataPila.de_jff(PDA / f"lista5-{clave}.jff", datos["criterio"])
    for tipo, paso in datos["pasos"].items():
        e = ap.explorar(paso["cadena"])
        final = e.camino[-1][1]
        assert len(e.camino) - 1 == paso["pasos"]
        assert final.estado == paso["estado"]
        assert final.pendiente(paso["cadena"]) == paso["resto"]
        # JFLAP escribe la pila con el tope a la izquierda, igual que el software
        assert final.pila == paso["pila"]
        assert (e.resultado == "acepta") == paso["acepta"] == (tipo == "aceptada")


@pytest.mark.parametrize("clave, patron, alfabeto, maximo", [
    ("345", r"(0*)(1*)", "01", 12),
    ("358", r"(a+)(b+)", "ab", 12),
])
def test_lenguaje_exhaustivo_de_dos_ejercicios(clave, patron, alfabeto, maximo):
    ap = AutomataPila.de_jff(PDA / f"lista5-{clave}.jff", JFLAP[clave]["criterio"])
    for w in palabras(alfabeto, maximo):
        m = re.fullmatch(patron, w)
        if clave == "345":
            esperado = m is not None and len(m[1]) == len(m[2])
        else:
            esperado = m is not None and 2 * len(m[1]) == len(m[2])
        assert ap.acepta(w) == esperado, w


# ---------------------------------------------------------------- animación
class TestAnimacion:
    def test_recorrido_avanza_una_transicion_por_cuadro(self, anbn):
        a = AnimacionAP(anbn, "aabb", RECORRIDO)
        assert len(a.cuadros) == 6 and a.al_inicio and a.veredicto() is None
        a.avanzar()
        assert a.actual.usadas == (TransicionAP("q0", "a", "Z", "q0", "YZ"),)
        assert a.actual.claves == {("q0", "q0")} and a.actual.principal.pila == "YZ"
        a.ir(99)
        assert a.al_final and a.veredicto() == "acepta" and a.aceptada
        a.retroceder()
        assert a.veredicto() is None

    def test_ramas_coinciden_con_la_simulacion(self, anbn):
        a = AnimacionAP(anbn, "aabb", RAMAS)
        s = SimulacionAP(anbn, "aabb")
        s.completar()
        assert a.secuencia() == [p.estados for p in s.pasos[:s.indice + 1]]

    def test_ramas_rechazo_muestra_la_detenida(self, anbn):
        a = AnimacionAP(anbn, "aaab", RAMAS)
        a.ir(99)
        assert a.veredicto() == "rechaza"
        assert not a.actual.configuraciones and a.actual.principal == Configuracion("q1", 4, "YYZ")

    def test_modo_invalido(self, anbn):
        with pytest.raises(ErrorTC):
            AnimacionAP(anbn, "ab", "otro")
