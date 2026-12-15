"""Pruebas de la Práctica 5: posición de los estados, trazo de las transiciones y animación.

El cálculo (``nucleo.visual``) está separado del dibujo, así que todo se comprueba sin abrir una ventana.
"""

from pathlib import Path

import pytest

from conftest import AUTOMATAS, palabras
from nucleo.algoritmos import HaciaMinimo
from nucleo.automata import Automata
from nucleo.formatos import Archivos
from nucleo.kleene import ConstruccionThompson
from nucleo.visual import Animacion, Disposicion, Geometria, compactar, cruces, escalar

ARCHIVOS = sorted(p for p in AUTOMATAS.rglob("*.jff") if "<type>fa</type>" in p.read_text(encoding="utf-8"))


def abrir(ruta: Path) -> Automata:
    return Archivos.abrir(ruta)


@pytest.fixture(scope="module")
def automatas():
    return [(p.name, abrir(p)) for p in ARCHIVOS]


def test_hay_automatas_de_prueba(automatas):
    assert len(automatas) >= 20
    tipos = {m.tipo for _, m in automatas}
    assert {"AFD", "AFN", "AFN-λ"} <= tipos


# --------------------------------------------------------------------------------------------- posiciones
@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda p: p.stem)
def test_cada_estado_tiene_una_posicion_unica(ruta):
    m = abrir(ruta)
    pos = Disposicion().calcular(m)
    assert set(pos) == set(m.estados)
    assert len(set(pos.values())) == len(pos), "dos estados comparten posición"


@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda p: p.stem)
def test_los_estados_no_se_enciman_ni_al_escalar(ruta):
    m = abrir(ruta)
    pos = escalar(Disposicion().calcular(m), 900, 520)
    assert len(set(pos.values())) == len(pos)
    g = Geometria.de(m, Disposicion().calcular(m))
    assert g.estados_encimados() == []


def test_el_estado_inicial_va_en_la_primera_capa(automatas):
    for nombre, m in automatas:
        pos = Disposicion().calcular(m)
        assert pos[m.inicial][0] == min(x for x, _ in pos.values()), nombre


def test_capas_por_distancia_desde_el_inicial():
    m = Automata.crear(["a", "b", "c", "d"], ["0"], "a", ["d"],
                       [("a", "0", "b"), ("b", "0", "c"), ("c", "0", "d"), ("a", "0", "c")])
    capas = Disposicion.capas(m)
    assert capas[0] == ["a"] and set(capas[1]) == {"b", "c"} and capas[2] == ["d"]


def test_inaccesibles_al_final():
    m = Automata.crear(["p", "q", "r"], ["0"], "p", ["q"], [("p", "0", "q")])
    assert Disposicion.capas(m)[-1] == ["r"]


def test_el_baricentro_no_aumenta_los_cruces(automatas):
    peor = 0
    for nombre, m in automatas:
        d = Disposicion()
        sin_ordenar = d.capas(m)
        alto = max(len(c) for c in sin_ordenar)
        pos0 = {q: (i * 170.0, (alto - len(c)) * 60 + j * 120.0) for i, c in enumerate(sin_ordenar) for j, q in enumerate(c)}
        if cruces(m, d.calcular(m)) > cruces(m, pos0):
            peor += 1
    assert peor <= len(automatas) // 4


# --------------------------------------------------------------------------------------------- trazo
def test_transiciones_en_ambos_sentidos_se_curvan_a_lados_opuestos():
    m = Automata.crear(["p", "q"], ["a", "b"], "p", ["q"], [("p", "a", "q"), ("q", "b", "p")])
    g = Geometria.de(m, {"p": (0.0, 0.0), "q": (200.0, 0.0)})
    ida = next(a for a in g.aristas if a.clave == ("p", "q"))
    vuelta = next(a for a in g.aristas if a.clave == ("q", "p"))
    assert ida.forma == vuelta.forma == "curva"
    # una pasa arriba y la otra abajo de la recta que une los estados
    assert ida.puntos[1][1] * vuelta.puntos[1][1] < 0
    assert g.etiquetas_encimadas() == []


def test_lazo_sobre_el_estado_y_una_sola_flecha_por_par():
    m = Automata.crear(["p"], ["a", "b"], "p", ["p"], [("p", "a", "p"), ("p", "b", "p")])
    g = Geometria.de(m, {"p": (100.0, 100.0)})
    assert len(g.aristas) == 1
    lazo = g.aristas[0]
    assert lazo.forma == "lazo" and lazo.etiqueta == "a, b"
    assert all(y < 100 for _, y in lazo.puntos) and lazo.etiqueta_en[1] < 100 - g.estados[0].radio


def test_la_recta_que_cruzaria_un_estado_se_curva():
    m = Automata.crear(["p", "q", "r"], ["a"], "p", ["r"], [("p", "a", "r"), ("p", "a", "q"), ("q", "a", "r")])
    g = Geometria.de(m, {"p": (0.0, 0.0), "q": (150.0, 0.0), "r": (300.0, 0.0)})
    assert next(a for a in g.aristas if a.clave == ("p", "r")).forma == "curva"
    assert next(a for a in g.aristas if a.clave == ("p", "q")).forma == "recta"


def test_etiquetas_compactas():
    assert compactar(list("0123456789")) == "0–9"
    assert compactar(["a", "", "b"]) == "a, b, λ"


def test_las_etiquetas_no_se_enciman_en_los_casos_de_prueba(automatas):
    pequenos = [(n, m) for n, m in automatas if len(m.estados) <= 6]
    assert pequenos
    for nombre, m in pequenos:
        g = Geometria.de(m, Disposicion().calcular(m))
        assert g.etiquetas_encimadas(ancho_caracter=6.0, alto=12.0) == [], nombre


def test_arrastrar_cambia_solo_el_estado_movido():
    m = Automata.crear(["p", "q"], ["a"], "p", ["q"], [("p", "a", "q")])
    pos = Disposicion().calcular(m)
    g1 = Geometria.de(m, pos)
    pos2 = dict(pos)
    pos2["q"] = (pos["q"][0] + 40, pos["q"][1] + 90)
    g2 = Geometria.de(m, pos2)
    assert g2.posiciones()["p"] == g1.posiciones()["p"] and g2.posiciones()["q"] != g1.posiciones()["q"]
    assert g2.estado_en(pos2["q"]) == "q" and g2.estado_en((-500.0, -500.0)) is None


# --------------------------------------------------------------------------------------------- animación
@pytest.mark.parametrize("ruta", ARCHIVOS, ids=lambda p: p.stem)
def test_lo_resaltado_coincide_con_el_recorrido_del_simulador(ruta):
    m = abrir(ruta)
    for w in list(palabras(m.alfabeto, 4))[:60]:
        anim = Animacion(m, w)
        r = m.recorrer(w)
        esperado = [r.inicio_cerrado] + [p.despues for p in r.pasos]
        assert anim.secuencia() == esperado
        # las transiciones resaltadas al leer cada símbolo salen de los estados activos anteriores
        for antes, cuadro in zip(anim.cuadros, anim.cuadros[1:]):
            for a in cuadro.aristas:
                if not a.es_lambda:
                    assert a.origen in antes.activos and a.simbolo == cuadro.simbolo
        assert anim.aceptada == m.acepta(w)


def test_avanzar_y_retroceder():
    m = Automata.crear(["p", "q"], ["a"], "p", ["q"], [("p", "a", "q"), ("q", "a", "p")])
    anim = Animacion(m, "aaa")
    assert anim.al_inicio and anim.veredicto() is None
    vistos = [anim.actual.activos]
    while not anim.al_final:
        vistos.append(anim.avanzar().activos)
    assert vistos == [{"p"}, {"q"}, {"p"}, {"q"}] and anim.veredicto() == "ACEPTADA"
    assert anim.retroceder().activos == {"p"} and anim.actual.leido == "aa" and anim.actual.pendiente == "a"
    anim.ir(-5)
    assert anim.al_inicio and anim.retroceder().numero == 0
    anim.ir(99)
    assert anim.al_final and anim.avanzar().numero == 3


def test_afn_lambda_resalta_conjuntos_y_transiciones_lambda():
    m = ConstruccionThompson("(a + b)*abb").resolver().automata
    anim = Animacion(m, "aabb")
    assert len(anim.cuadros[0].activos) > 1                      # la cerradura λ del inicio
    assert any(a.es_lambda for a in anim.cuadros[0].aristas)
    assert anim.aceptada


def test_el_resultado_coincide_con_las_practicas_anteriores():
    """El veredicto de la animación coincide con el AFD mínimo de las Prácticas 3 y 4."""
    for expresion in ["(a + b)*abb", "a*b*", "(ab + ba)*", "(0 + 1)*00"]:
        afn = ConstruccionThompson(expresion).resolver().automata
        minimo = HaciaMinimo(afn).resolver().afd_minimo
        for w in palabras(sorted(afn.alfabeto), 6):
            assert Animacion(afn, w).aceptada == Animacion(minimo, w).aceptada == afn.acepta(w)


def test_palabra_vacia_tiene_un_solo_cuadro():
    m = Automata.crear(["p"], ["a"], "p", ["p"], [])
    anim = Animacion(m, "")
    assert len(anim.cuadros) == 1 and anim.al_final and anim.veredicto() == "ACEPTADA"
