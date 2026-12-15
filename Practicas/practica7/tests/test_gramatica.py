"""Pruebas de la Práctica 7: gramáticas, conversión GIC → AP, comparación por cadenas y AP → GIC."""

import json

import pytest

from conftest import AUTOMATAS, RAIZ, palabras
from nucleo.comparacion import COINCIDE, DISCREPA, NO_CONCLUYENTE, comparar, leer_cadenas
from nucleo.errores import DefinicionInvalida, ErrorTC
from nucleo.gramatica import Gramatica, Produccion, ap_a_gramatica, es_variable, simbolos
from nucleo.pila import FINAL, VACIA, AutomataPila

P7 = AUTOMATAS / "practica7"
P6 = AUTOMATAS / "practica6" / "pda"
DATOS = RAIZ / "tests" / "datos" / "jflap_p7.json"
JFLAP = json.loads(DATOS.read_text(encoding="utf-8")) if DATOS.exists() else {}

CLASE = "S -> aSb | λ"
G377 = "S -> aSB | bA | b | d\nA -> bA | b\nB -> c"
G378 = "S -> 0S1 | E\nE -> 1E0 | S | λ"
G379 = "S -> aEE\nE -> aE | bE | a"
G380 = "S -> E1 | S0 | 1S0\nE -> 0F0 | 1E | 1\nF -> 1 | 0 | SE"
GRAMATICAS = {"clase": (CLASE, "ab"), "377": (G377, "abcd"), "378": (G378, "01"), "379": (G379, "ab"), "380": (G380, "01")}


def es_anbn(w):
    n = len(w) // 2
    return w == "a" * n + "b" * n


def l378(w):
    return len(w) % 2 == 0 and all(w[i] != w[-1 - i] for i in range(len(w) // 2))


# ---------------------------------------------------------------- definición
class TestDefinicion:
    def test_simbolos(self):
        assert simbolos("aSb") == ("a", "S", "b")
        assert simbolos("a [q0Zq1] B") == ("a", "[q0Zq1]", "B")
        assert simbolos("λ") == () and simbolos("") == ()

    def test_variables_y_terminales(self):
        g = Gramatica.de_texto(G380)
        assert g.variables == ["S", "E", "F"] and set(g.terminales) == {"0", "1"} and g.inicial == "S"
        assert es_variable("[q0Zq1]") and es_variable("<expr>") and not es_variable("a")

    @pytest.mark.parametrize("texto, mensaje", [
        ("aS -> b", "una sola variable"),
        ("SA -> b", "una sola variable"),
        ("S aSb", "flecha"),
        ("", "al menos una"),
    ])
    def test_errores(self, texto, mensaje):
        with pytest.raises(DefinicionInvalida, match=mensaje):
            Gramatica.de_texto(texto)

    def test_inicial_explicita(self):
        g = Gramatica.de_texto("A -> a\nS -> AA", "S")
        assert g.inicial == "S" and g.pertenece("aa") and not g.pertenece("a")

    def test_texto_ida_y_vuelta(self):
        g = Gramatica.de_texto(G380)
        assert Gramatica.de_texto(g.texto()).producciones == g.producciones

    def test_jff_ida_y_vuelta(self, tmp_path):
        g = Gramatica.de_texto(G378)
        otra = Gramatica.de_jff(g.a_jff(tmp_path / "g.jff"))
        assert set(otra.producciones) == set(g.producciones) and otra.inicial == "S"

    def test_jff_renombra_variables_largas(self, tmp_path):
        g = Gramatica.de_texto("S -> [p]\n[p] -> a[p]b | λ")
        otra = Gramatica.de_jff(g.a_jff(tmp_path / "g.jff"))
        assert all(len(v) == 1 for v in otra.variables)
        assert all(otra.pertenece(w) == es_anbn(w) for w in palabras("ab", 8))


# ---------------------------------------------------------------- análisis
class TestAnalisis:
    def test_anbn_exhaustivo(self):
        g = Gramatica.de_texto(CLASE)
        assert all(g.pertenece(w) == es_anbn(w) for w in palabras("ab", 10))

    def test_ciclo_unitario_y_lambda(self):
        g = Gramatica.de_texto(G378)
        assert all(g.pertenece(w) == l378(w) for w in palabras("01", 10))

    def test_recursion_izquierda(self):
        g = Gramatica.de_texto("S -> Sa | b")
        assert all(g.pertenece(w) == (w[:1] == "b" and set(w[1:]) <= {"a"}) for w in palabras("ab", 8))

    def test_derivacion_mas_a_la_izquierda(self):
        g = Gramatica.de_texto(G380)
        for w in ["11", "110", "01100001", "011101000"]:
            d = g.derivacion(w)
            assert d[0][0] == "S" and d[-1][0] == w
            # cada paso sustituye la variable más a la izquierda con la producción indicada
            for (antes, _), (despues, prod) in zip(d, d[1:]):
                i = next(k for k, s in enumerate(antes) if s.isupper())
                assert antes[i] == prod.izquierda
                assert despues == antes[:i] + "".join(prod.derecha) + antes[i + 1:]

    def test_derivacion_de_lambda(self):
        assert Gramatica.de_texto(CLASE).analizar("").texto() == "S ⇒ λ"

    def test_palabra_no_generada(self):
        a = Gramatica.de_texto(CLASE).analizar("abab")
        assert not a.acepta and a.derivacion == [] and "no se genera" in a.texto()

    def test_simbolo_ajeno(self):
        with pytest.raises(ErrorTC, match="terminal"):
            Gramatica.de_texto(CLASE).analizar("abc")

    def test_simplificar_y_longitudes(self):
        g = Gramatica.de_texto("S -> AB | a\nA -> aA\nB -> b\nC -> c")
        s = g.simplificar()
        assert s.producciones == (Produccion("S", ("a",)),)
        assert Gramatica.de_texto(G379).longitudes_minimas() == {"E": 1, "S": 3}

    def test_gramatica_vacia(self):
        with pytest.raises(ErrorTC, match="no genera"):
            Gramatica.de_texto("S -> aS").simplificar()


# ---------------------------------------------------------------- GIC → AP
class TestGicAAp:
    def test_estructura_de_la_construccion(self):
        c = Gramatica.de_texto(G379).a_automata_pila()
        tipos = [p.tipo for p in c.pasos]
        assert tipos == ["inicial"] + ["produccion"] * 4 + ["terminal"] * 2 + ["salida"]
        assert [p.numero for p in c.pasos] == list(range(1, 9))
        inicial, salida = c.pasos[0].transicion, c.pasos[-1].transicion
        assert (inicial.origen, inicial.lee, inicial.retira, inicial.destino, inicial.apila) == ("q0", "", "Z", "q1", "SZ")
        assert (salida.origen, salida.retira, salida.destino, salida.apila) == ("q1", "Z", "q2", "")
        # cada producción tiene su transición λ y viceversa
        for p in c.pasos[1:5]:
            assert p.transicion.lee == "" and p.transicion.retira == p.produccion.izquierda
            assert p.transicion.apila == "".join(p.produccion.derecha)
            assert c.paso_de(p.transicion) is p
        assert c.automata.criterio == FINAL and c.automata.finales == {"q2"}

    @pytest.mark.parametrize("clave", GRAMATICAS)
    def test_mismo_lenguaje(self, clave):
        texto, alfabeto = GRAMATICAS[clave]
        g = Gramatica.de_texto(texto)
        ap = g.a_automata_pila().automata
        for w in palabras(alfabeto, 7 if len(alfabeto) > 2 else 9):
            assert ap.acepta(w) == g.pertenece(w), w

    @pytest.mark.parametrize("clave", GRAMATICAS)
    def test_tambien_acepta_por_pila_vacia(self, clave):
        texto, alfabeto = GRAMATICAS[clave]
        g = Gramatica.de_texto(texto)
        ap = g.a_automata_pila().automata
        ap.criterio = VACIA
        for w in palabras(alfabeto, 6):
            assert ap.acepta(w) == g.pertenece(w), w

    def test_la_poda_no_cambia_resultados_concluyentes(self):
        g = Gramatica.de_texto(G380)
        ap = g.a_automata_pila().automata
        poda = ap.poda
        for w in palabras("01", 6):
            con = ap.explorar(w).resultado
            ap.poda = None
            sin = ap.explorar(w, limite=3000).resultado
            ap.poda = poda
            assert sin == "inconcluso" or sin == con, w

    def test_sin_poda_la_recursion_izquierda_queda_inconclusa(self):
        g = Gramatica.de_texto("S -> Sa | b")
        ap = g.a_automata_pila().automata
        ap.poda = None
        assert ap.explorar("ab", limite=500).resultado == "inconcluso"
        ap.poda = g.a_automata_pila().poda
        assert ap.explorar("ab").resultado == "rechaza"

    def test_fondo_ocupado(self):
        with pytest.raises(ErrorTC, match="fondo"):
            Gramatica.de_texto("S -> aZ\nZ -> b").a_automata_pila()

    def test_variables_largas_se_renombran(self):
        c = Gramatica.de_texto("S -> [p]\n[p] -> a[p]b | λ").a_automata_pila()
        assert c.nombres["[p]"] != "[p]" and all(len(v) == 1 for v in c.usada.variables)
        assert c.automata.acepta("aabb") and not c.automata.acepta("abb")


# ---------------------------------------------------------------- comparación
class TestComparacion:
    def test_ejemplo_de_clase(self):
        g = Gramatica.de_texto(CLASE)
        r = comparar(g, g.a_automata_pila().automata, leer_cadenas("λ\nab\naabb\nabab\naabbab"))
        assert [(f.cadena, f.gramatica, f.automata) for f in r.filas] == [
            ("", "acepta", "acepta"), ("ab", "acepta", "acepta"), ("aabb", "acepta", "acepta"),
            ("abab", "rechaza", "rechaza"), ("aabbab", "rechaza", "rechaza")]
        assert all(f.estado == COINCIDE for f in r.filas) and not r.discrepancias
        assert "respalda" in r.conclusion() and "aabb" in r.markdown() and r.csv().startswith("cadena,")

    def test_discrepancia_refuta(self):
        g = Gramatica.de_texto(CLASE)
        otro = Gramatica.de_texto("S -> aSb | ab").a_automata_pila().automata     # no acepta λ
        r = comparar(g, otro, ["", "ab"])
        assert r.filas[0].estado == DISCREPA and "NO son equivalentes" in r.conclusion()

    def test_inconcluso_no_cuenta(self):
        g = Gramatica.de_texto("S -> Sa | b")
        ap = g.a_automata_pila().automata
        ap.poda = None
        r = comparar(g, ap, ["ba", "ab"], limite=400)
        assert [f.estado for f in r.filas] == [COINCIDE, NO_CONCLUYENTE] and "no cuentan" in r.conclusion()

    def test_leer_cadenas(self):
        assert leer_cadenas("λ\n ab \n# comentario\n\nε\nba # fin") == ["", "ab", "", "ba"]


# ---------------------------------------------------------------- AP → GIC (puntaje adicional)
KIT = "I, a, Z ; q0, YZ\nq0, a, Y ; q0, YY\nq0, b, Y ; q1, λ\nq1, b, Y ; q1, λ\nq1, λ, Z ; q2, Z\nI, λ, Z ; q2, Z"
AP368 = ("A, 0, Z ; A, 0\nA, 1, Z ; A, 1\nA, 0, 1 ; A, λ\nA, 1, 0 ; B, 00\nA, 0, 1 ; B, λ\n"
         "B, 0, 1 ; A, 10\nB, 1, 0 ; A, 01\nB, 0, 0 ; B, λ\nB, 1, 1 ; B, λ")


def ap_clase(normalizado=True):
    """Kit «Ejemplo ADP⇄GIC 2027-1» (Unidad II, láminas 77 y 218): el normalizado cambia λ, Z/Z por λ, Z/λ."""
    if normalizado:
        return AutomataPila.de_texto(KIT.replace("q2, Z", "q2, λ"), "I", ["q2"], VACIA)
    return AutomataPila.de_texto(KIT, "I", ["q2"], FINAL)


class TestApAGic:
    def test_ejemplo_de_clase(self):
        original, kit = ap_clase(False), ap_clase()
        assert all(original.acepta(w) == kit.acepta(w) == es_anbn(w) for w in palabras("ab", 10))
        for w in ("", "ab", "aabb"):
            assert original.acepta(w) and kit.acepta(w)
        for w in ("abab", "aabbab"):
            assert not original.acepta(w) and not kit.acepta(w)
        c = ap_a_gramatica(original)                         # por estado final: la normaliza el software
        assert "estado final" in c.pasos_normalizacion[0] and c.normalizado.criterio == VACIA
        assert all(len(t.retira) == 1 for t in c.normalizado.transiciones)
        assert all(c.gramatica.pertenece(w) == es_anbn(w) for w in palabras("ab", 10))
        assert len(c.gramatica.producciones) < len(c.completa.producciones)

    def test_tripletas_de_la_lamina_219(self):
        c = ap_a_gramatica(ap_clase())
        assert "pila vacía" in c.pasos_normalizacion[0] and len(c.completa.producciones) == 40
        esperada = Gramatica.de_texto("S -> [IZq2]\n[IZq2] -> a [q0Yq1] [q1Zq2] | λ\n[q0Yq1] -> a [q0Yq1] [q1Yq1] | b\n"
                                      "[q1Yq1] -> b\n[q1Zq2] -> λ")
        assert set(c.gramatica.producciones) == set(esperada.producciones)
        corta = Gramatica.de_texto(CLASE)
        assert all(corta.pertenece(w) == c.gramatica.pertenece(w) for w in palabras("ab", 10))

    def test_reactivo_368_como_en_las_laminas(self):
        ap = AutomataPila.de_texto(AP368, "A", [], VACIA)
        c = ap_a_gramatica(ap)
        assert len(c.completa.producciones) == 22
        assert sorted(set(c.completa.variables) - set(c.gramatica.variables)) == ["[A0A]", "[B0A]", "[B1A]"]
        laminas = Gramatica.de_texto("S -> 10 | 0Q\nQ -> 1VV\nV -> 0 | 1QX\nX -> 1 | 00Q | 00V")
        assert all(laminas.pertenece(w) == ap.acepta(w) for w in palabras("01", 10))
        assert ap.acepta("0100") and not ap.acepta("010101")
        assert [ap.transiciones.index(t) + 1 for t, _ in ap.explorar("0100").camino if t] == [1, 4, 8, 8]       # lámina 239

    def test_copia_erronea_de_la_lamina_240(self):
        ap = AutomataPila.de_texto(AP368, "A", [], VACIA)
        c = ap_a_gramatica(ap)
        correcta, erronea = Produccion("[B0B]", ("1", "[A0B]", "[B1B]")), Produccion("[B0A]", ("1", "[B0B]", "[B1B]"))
        assert correcta in c.completa.producciones and not c.gramatica.pertenece("010101")
        mala = Gramatica([p for p in c.completa.producciones if p != correcta] + [erronea], "S")
        assert mala.pertenece("010101")

    def test_aportacion_de_una_transicion(self):
        ap = AutomataPila.de_texto("p, a, Z ; p, AZ\np, b, A ; q, λ\nq, λ, Z ; q, λ", "p", [], VACIA)
        c = ap_a_gramatica(ap)
        primera = c.aportaciones[0]
        assert primera.original == ap.transiciones[0] and len(primera.producciones) == 4     # 2 estados elegidos 2 veces
        assert Produccion("[pZq]", ("a", "[pAq]", "[qZq]")) in primera.producciones
        assert c.aportaciones[1].producciones == [Produccion("[pAq]", ("b",))]
        assert [p.derecha for p in c.iniciales] == [("[pZp]",), ("[pZq]",)]

    def test_transicion_que_retira_varios(self):
        ap = AutomataPila.de_texto("p, a, Z ; p, AAZ\np, b, AA ; p, λ\np, λ, Z ; p, λ", "p", [], VACIA)
        c = ap_a_gramatica(ap)
        assert any("se parte" in a.motivo for a in c.aportaciones)
        assert all(c.gramatica.pertenece(w) == ap.acepta(w) for w in palabras("ab", 8))

    @pytest.mark.parametrize("archivo", sorted(P6.glob("*.jff")), ids=lambda p: p.stem)
    def test_automatas_de_la_practica_6(self, archivo):
        datos = json.loads((RAIZ / "tests" / "datos" / "jflap_p6.json").read_text(encoding="utf-8"))
        criterio = datos[archivo.stem.removeprefix("lista5-")]["criterio"]
        ap = AutomataPila.de_jff(archivo, criterio)
        g = ap_a_gramatica(ap).gramatica
        for w, _ in datos[archivo.stem.removeprefix("lista5-")]["cadenas"]:
            assert g.pertenece(w) == ap.acepta(w), w

    @pytest.mark.parametrize("clave", ["368", "369"])
    def test_reactivos_368_y_369(self, clave):
        ap = AutomataPila.de_jff(P7 / "ap-gic" / f"{clave}.jff", VACIA)
        g = ap_a_gramatica(ap).gramatica
        assert all(g.pertenece(w) == ap.acepta(w) for w in palabras("01", 9))


# ---------------------------------------------------------------- comparación con JFLAP
@pytest.mark.parametrize("clave", sorted(GRAMATICAS))
def test_mismo_ap_que_jflap(clave):
    """Convert CFG to PDA (LL) de JFLAP produce exactamente las mismas transiciones."""
    ruta = P7 / "gic-ap" / f"{clave}-jflap-ap.jff"
    if not ruta.exists():
        pytest.skip("falta la exportación de JFLAP")
    g = Gramatica.de_jff(P7 / "gic-ap" / f"{clave}.jff")
    jflap = AutomataPila.de_jff(ruta)
    assert set(jflap.transiciones) == set(g.a_automata_pila().automata.transiciones)


@pytest.mark.parametrize("clave", sorted(k for k in JFLAP if "veredictos" in JFLAP[k]))
def test_mismos_veredictos_que_jflap(clave):
    d = JFLAP[clave]
    assert d["estado"] == "OK" and len(d["veredictos"]) == len(d["cadenas"])
    ruta = RAIZ / d["jff"]
    if "<type>grammar</type>" in ruta.read_text(encoding="utf-8"):
        modelo = Gramatica.de_jff(ruta)
        acepta = modelo.pertenece
    else:
        criterio = VACIA if "ap-gic" in str(ruta) and ruta.stem in ("clase", "368", "369", "357") else FINAL
        modelo = AutomataPila.de_jff(ruta, criterio)
        acepta = modelo.acepta
    for w, v in zip(d["cadenas"], d["veredictos"]):
        assert acepta(w) == (v == "Accept"), (clave, w)


@pytest.mark.parametrize("clave", ["clase", "368", "369", "357"])
def test_gramatica_exportada_por_jflap(clave):
    ruta = P7 / "ap-gic" / f"{clave}-jflap-gic.jff"
    if not ruta.exists():
        pytest.skip("falta la exportación de JFLAP")
    gj = Gramatica.de_jff(ruta)
    mia = Gramatica.de_jff(P7 / "ap-gic" / f"{clave}-gic.jff")
    alfabeto = "ab" if clave in ("clase", "357") else "01"
    assert all(gj.pertenece(w) == mia.pertenece(w) for w in palabras(alfabeto, 8) if w)


def test_compactar_conserva_el_lenguaje():
    c = ap_a_gramatica(ap_clase())
    assert c.compacta.texto() == "S -> a [q0Yq1] | λ\n[q0Yq1] -> a [q0Yq1] b | b"
    g = Gramatica.de_texto("S -> A\nA -> aBc | λ\nB -> b\nC -> c")
    assert g.simplificar().compactar().texto() == "S -> abc | λ"
    for archivo in sorted((P7 / "ap-gic").glob("[0-9]*[0-9].jff")):
        ap = AutomataPila.de_jff(archivo, VACIA)
        conv = ap_a_gramatica(ap)
        assert all(conv.compacta.pertenece(w) == conv.gramatica.pertenece(w) for w in palabras("01" if "36" in archivo.stem else "ab", 8))
