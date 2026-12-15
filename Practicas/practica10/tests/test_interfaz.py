"""Pruebas de humo de la interfaz: cada sección se construye y responde sin abrir una ventana.

Las secciones se crean con una sesión real (carpeta automatas/ del proyecto) y se
ejercitan sus acciones principales llamando a los mismos métodos que los botones.
Como no hay página, ``refrescar`` no hace nada; lo que se comprueba es que la
lógica de la interfaz no lanza excepciones y deja el estado esperado.
"""

import pytest

flet = pytest.importorskip("flet")

from conftest import AUTOMATAS, RAIZ  # noqa: E402
from interfaz.sesion import Sesion  # noqa: E402
from interfaz.vistas import base  # noqa: E402

VISTAS = []
for modulo, clase in [("inicio", "Inicio"), ("cadenas", "Cadenas"), ("cerraduras", "Cerraduras"),
                      ("lenguajes", "Lenguajes"), ("editor", "Editor"), ("biblioteca", "Biblioteca"),
                      ("simulador", "Simulador"), ("transformar", "Transformar"), ("equivalencia", "Equivalencia"),
                      ("lote", "Lote"), ("expresion", "Expresion"), ("automata_a_er", "AutomataAER"),
                      ("validadores", "Validadores"), ("visualizador", "Visualizador"), ("pila", "Pila"),
                      ("gramatica_ap", "GramaticaAP"), ("turing", "Turing"), ("universal", "Universal"),
                      ("problemas", "Problemas")]:
    try:
        VISTAS.append(getattr(__import__(f"interfaz.vistas.{modulo}", fromlist=[clase]), clase))
    except ImportError:          # la sección no forma parte de esta práctica
        pass


@pytest.fixture
def sesion(tmp_path):
    s = Sesion(RAIZ)
    s.salidas = tmp_path
    s.secciones = [(v.CLAVE, v.TITULO, v.ICONO, v.DESCRIPCION) for v in VISTAS]
    return s


def montar(clase, sesion):
    vista = clase(sesion)
    vista.control()
    vista.al_mostrar()
    return vista


@pytest.mark.parametrize("clase", VISTAS, ids=lambda c: c.CLAVE)
def test_cada_seccion_se_construye(clase, sesion):
    vista = montar(clase, sesion)
    assert isinstance(vista, base.Vista) and vista.TITULO and vista.DESCRIPCION
    assert vista.CLAVE == "inicio" or len(vista.PASOS) >= 3


def test_errores_se_muestran_como_aviso(sesion):
    vista = montar(VISTAS[0], sesion)
    vista.ejecutar(lambda: (_ for _ in ()).throw(base.ErrorTC("mensaje de prueba")))
    assert vista.aviso.visible and "mensaje de prueba" in vista.aviso._texto.value


def buscar(nombre):
    return next(c for c in VISTAS if c.__name__ == nombre)


def test_palabras_y_cerraduras(sesion):
    cadenas = montar(buscar("Cadenas"), sesion)
    cadenas.palabra.value = "abc"
    cadenas.operacion.selected = ["subcadenas"]
    cadenas.calcular()
    assert len(cadenas._informe.elementos) == 7
    cadenas.ejecutar(cadenas.guardar)
    assert (sesion.salidas / "palabras-subcadenas.txt").is_file()
    cadenas.palabra.value = "abz"
    cadenas.calcular()
    assert "z" in cadenas.palabra.error

    cerraduras = montar(buscar("Cerraduras"), sesion)
    cerraduras.longitud.value = 17
    cerraduras.prever()
    assert cerraduras.generar_btn.disabled
    cerraduras.longitud.value = 3
    cerraduras.prever()
    cerraduras.ejecutar(cerraduras.generar)
    assert len(cerraduras._informe.elementos) == 15


def test_lenguajes(sesion):
    vista = montar(buscar("Lenguajes"), sesion)
    vista.operacion.value = "concatenacion"
    vista.calcular()
    assert len(vista._informe.elementos) == 5


@pytest.mark.skipif(not any(c.__name__ == "Editor" for c in VISTAS), reason="sin autómatas en esta práctica")
def test_editor_simulador_y_biblioteca(sesion):
    editor = montar(buscar("Editor"), sesion)
    editor.cargar_ejemplo("lambda")
    editor.ejecutar(editor.usar)
    assert sesion.automata.tipo == "AFN-λ" and sesion.automata.nombre == "ejemplo-lambda"

    simulador = montar(buscar("Simulador"), sesion)
    simulador.palabra.value = "aab"
    simulador.ejecutar(simulador.validar)
    assert simulador.veredicto.visible and simulador._sim.recorrido.aceptada
    simulador.ejecutar(simulador.preparar)
    simulador.ejecutar(simulador.avanzar)
    assert simulador._sim.indice == 1

    biblioteca = montar(buscar("Biblioteca"), sesion)
    biblioteca.nombre.value = "copia"
    biblioteca.ejecutar(lambda: biblioteca.guardar(None))
    assert sorted(p.suffix for p in sesion.salidas.glob("copia.*")) == [".jff", ".json", ".xml"]
    biblioteca.ejecutar(lambda: biblioteca.previsualizar(sesion.salidas / "copia.json"))
    biblioteca.ejecutar(biblioteca.usar)
    assert sesion.automata.nombre == "ejemplo-lambda"


@pytest.mark.skipif(not any(c.__name__ == "Transformar" for c in VISTAS), reason="sección de la Práctica 3")
def test_transformaciones_equivalencia_y_lote(sesion):
    from nucleo.formatos import Archivos
    m = Archivos.abrir(AUTOMATAS / "practica3" / "casos-de-prueba" / "lista3-199.jff")
    sesion.usar(m)
    vista = montar(buscar("Transformar"), sesion)
    assert all(vista._resultados[k] is not None for k in ("lambda", "subconjuntos", "minimo"))
    vista.selector.selected = ["minimo"]
    vista._mostrar_etapa(refrescar=False)
    vista.visor.mover(1)
    assert vista.visor.indice == 1
    vista.ejecutar(vista.guardar)
    assert list(sesion.salidas.glob("*.jff"))

    equivalencia = montar(buscar("Equivalencia"), sesion)
    equivalencia.segundo.value = str(AUTOMATAS / "practica3" / "casos-de-prueba" / "lista3-199.jff")
    equivalencia.ejecutar(equivalencia.comparar)
    assert "EQUIVALENTES" in equivalencia.veredicto._titulo.value

    lote = montar(buscar("Lote"), sesion)
    lote.texto.value = "01\n0\nλ\n"
    lote.ejecutar(lote.validar)
    assert len(lote._filas) == 3
    lote.ejecutar(lote.guardar)


@pytest.mark.skipif(not any(c.__name__ == "Expresion" for c in VISTAS), reason="sección de la Práctica 4")
def test_expresiones_y_validadores(sesion):
    vista = montar(buscar("Expresion"), sesion)
    vista.entrada.value = "(a + b"
    assert vista.revisar(refrescar=False) is None and vista.marca.visible
    vista.entrada.value = "(ab)*a"
    vista.ejecutar(vista.construir)
    assert len(vista._thompson.etapas) == 6
    vista.palabra.value = "aba"
    vista.ejecutar(vista.probar)
    assert vista.veredicto._titulo.value == "ACEPTADA"
    vista.ejecutar(vista.guardar_todas)

    a_er = montar(buscar("AutomataAER"), sesion)
    a_er.fuente.value = str(AUTOMATAS / "practica4" / "casos-de-prueba" / "lista4-276.jff")
    a_er.ejecutar(a_er.revisar)
    a_er.ejecutar(a_er.convertir)
    assert a_er._expresion is not None
    a_er.otra.value = "(b + ab*ab*a)*"
    a_er.ejecutar(a_er.comparar)
    assert a_er.veredicto._titulo.value == "EQUIVALENTES"

    validadores = montar(buscar("Validadores"), sesion)
    validadores.texto.value = "no es correo"
    validadores.validar(refrescar=False)
    assert validadores.veredicto._titulo.value == "INVÁLIDO"


def test_visualizador_dibuja_arrastra_y_anima(sesion):
    from nucleo.formatos import Archivos
    from interfaz.vistas.visualizador import Visualizador
    sesion.usar(Archivos.abrir(AUTOMATAS / "practica4" / "casos-de-prueba" / "no-determinista-263.jff"))
    v = montar(Visualizador, sesion)
    assert v.izquierda.posiciones and not v.aviso.visible
    q = sesion.automata.estados[-1]
    v.izquierda.mover(q, (120.0, 140.0))
    assert v.izquierda.posiciones[q] == (120.0, 140.0)
    v.palabra.value = sesion.automata.alfabeto[0] * 2
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("fin"))
    assert v.animacion.al_final and v.veredicto.visible
    v.ejecutar(lambda: v.ir("atras"))
    assert v.animacion.actual.numero == 1 and not v.veredicto.visible
    for clave in ("subconjuntos", "minimo"):
        v.conversion.value = clave
        v.ejecutar(v.dibujar)
        assert v.panel_der.visible and v.derecha.posiciones, clave
    v.lado.selected = ["derecha"]
    v.ejecutar(v.preparar)
    assert v.animacion.automata is v.resultado
    v.conversion.value = "thompson"
    v.expresion.value = "(a + b)*abb"
    v.ejecutar(v.dibujar)
    assert v.original.tipo == "AFN-λ" and v.resultado.tipo == "AFD"


def test_pila_define_abre_y_simula(sesion):
    from interfaz.vistas.pila import Pila
    v = montar(Pila, sesion)                      # al mostrarse aplica el ejemplo a^n b^n
    assert v.ap is not None and v.lienzo.posiciones and not v.aviso.visible
    assert v.ejemplos.options                     # lista los .jff de autómatas de pila
    v.palabra.value = "aabb"
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("adelante"))
    assert v.animacion.indice == 1 and v.pila_visual.controls
    v.ejecutar(lambda: v.ir("fin"))
    assert v.animacion.al_final and v.veredicto.visible
    ruta = next(p for p in (AUTOMATAS / "practica6" / "pda").glob("lista5-357.jff"))
    v.ejecutar(lambda: v.abrir(ruta))
    assert v.ap.criterio == "vacia" and v.criterio.selected == ["vacia"]   # sin finales → pila vacía
    v.modo.selected = ["ramas"]
    v.palabra.value = "abbaa"
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("fin"))
    assert v.animacion.resultado == "rechaza" and not v.aviso.visible
    v.transiciones.value = "q0, a ; q1"
    v.ejecutar(v.aplicar)
    assert v.aviso.visible                        # error de formato mostrado, sin excepción
    v.transiciones.value = "q0, a, Z ; q0, AZ"
    v.ejecutar(v.aplicar)
    v.ejecutar(v.guardar)
    assert (sesion.salidas / "definido.jff").exists()


def test_gramatica_ap_convierte_simula_y_compara(sesion):
    from interfaz.vistas.gramatica_ap import GramaticaAP
    v = montar(GramaticaAP, sesion)                 # al mostrarse convierte el ejemplo de clase S -> aSb | λ
    assert v.ap is not None and len(v.conversion.pasos) == 6 and v.lienzo.posiciones and not v.aviso.visible
    v.palabra.value = "aabb"
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("adelante"))
    v.ejecutar(lambda: v.ir("adelante"))
    assert any("Paso 2 de la construcción" in c.value for c in v.detalle.controls)
    v.ejecutar(lambda: v.ir("fin"))
    assert v.animacion.al_final and v.veredicto.visible
    v.ejecutar(v.comparar)
    assert not v.comparacion.discrepancias and len(v.comparacion.filas) == 5
    v.ejecutar(v.guardar_reporte)
    assert (sesion.salidas / "comparacion-gic-ap.md").exists() and (sesion.salidas / "comparacion-gic-ap.csv").exists()
    v.gramatica_txt.value = "aS -> b"
    v.ejecutar(v.convertir)
    assert v.aviso.visible                          # error mostrado, sin excepción
    v.ejecutar(lambda: v.convertir_ap(AUTOMATAS / "practica6" / "pda" / "lista5-357.jff"))
    assert not v.aviso.visible and v.inversa.normalizado.criterio == "vacia"
    v.ejecutar(v.usar_inversa)
    assert v.conversion.gramatica.pertenece("aba")


def test_turing_define_simula_y_procesa(sesion):
    from interfaz.vistas.turing import Turing
    v = montar(Turing, sesion)                     # al mostrarse aplica el ejemplo (palíndromos)
    assert v.mt is not None and v.lienzo.posiciones and not v.aviso.visible and v.tabla_delta.controls
    v.palabra.value = "abba"
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("adelante"))
    v.ejecutar(lambda: v.ir("adelante"))
    v.ejecutar(lambda: v.ir("atras"))
    assert v.sim.pasos == 1 and len(v.ids.controls) == 2
    v.ejecutar(lambda: v.ir("fin"))
    assert v.sim.veredicto() == "acepta" and v.veredicto.visible
    v.limite.value = "5"
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("fin"))
    assert v.sim.veredicto() == "inconcluso"
    v.limite.value = "1000"
    v.ejecutar(v.procesar)
    assert len(v.reporte.filas) == 7
    v.ejecutar(v.guardar_reporte)
    assert (sesion.salidas / "reporte-turing.md").exists()
    assert sesion.maquina_turing is v.mt           # la toma la sección «Máquina universal»
    v.ejecutar(lambda: v.abrir(AUTOMATAS / "practica8" / "lista7-393.jff"))
    assert v.aviso.visible and "S" in v.aviso._texto.value and not v.mt.usa_s()   # S convertido a R + L
    v.transiciones.value = "q0, a > q1, b, R\nq0, a > q2, b, L"
    v.ejecutar(v.aplicar)
    assert v.aviso.visible and "determinista" in v.aviso._texto.value


def test_universal_decodifica_simula_la_mtu_y_compara(sesion):
    from interfaz.vistas.turing import Turing
    from interfaz.vistas.universal import Universal
    v = montar(Universal, sesion)
    assert len(v.ejemplos.options) == 18 and v.archivo_mtu.value
    v.ejemplos.value = "ceros-unos\t0011"
    v.ejecutar(v.usar_ejemplo)
    assert v.m is not None and v.w == "0011" and v.tabla.controls and v.lienzo.posiciones and not v.error.controls
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("adelante"))
    v.ejecutar(lambda: v.ir("atras"))
    assert v.sim.pasos == 0 and len(v.cintas_ui.controls) == 4
    v.ejecutar(lambda: v.ir("m"))                  # un paso completo de M: la MTU vuelve a C9
    assert v.sim.actual.estado == "C9" and "0 q1 011" in v.estado_mtu.controls[2].value
    v.ejecutar(lambda: v.ir("fin"))
    assert v.sim.veredicto() == "acepta" and v.veredicto.visible
    v.ejecutar(v.comparar)
    assert any(getattr(c, "value", "").startswith("Coinciden") for c in v.comparacion.controls)
    v.limite_mtu.value = "300"                     # sin llegar al final: inconcluso, no rechazo
    v.ejecutar(v.preparar)
    v.ejecutar(lambda: v.ir("fin"))
    assert v.sim.veredicto() == "inconcluso"
    v.codigo.value = "0101x"                       # mal formada: mensaje con la posición
    v.ejecutar(v.decodificar)
    assert v.m is None and "carácter 5" in v.error.controls[0].value and "[x]" in v.error.controls[1].value
    v.ejecutar(v.preparar)
    assert v.aviso.visible and "no es válida" in v.aviso._texto.value
    t = montar(Turing, sesion)                     # traer la máquina de «Máquinas de Turing» (palíndromos)
    v.ejecutar(v.traer)
    v.entrada.value = "aba"
    v.ejecutar(v.codificar)
    v.limite_mtu.value = "2000000"
    v.ejecutar(v.comparar)
    assert v.w == "aba" and t.mt is v.original
    assert any(getattr(c, "value", "").startswith("Coinciden") for c in v.comparacion.controls)


def test_problemas_decide_y_recorre_la_solucion(sesion):
    from interfaz.vistas.problemas import Problemas
    v = montar(Problemas, sesion)
    v.ejecutar(v.decidir)                          # jarrones 4 3 2 a
    assert v.veredicto.visible and v.solucion.longitud == 6 and v.lienzo.posiciones
    v.ejecutar(lambda: v.ir(3))
    assert v.lienzo.activos == {"1-0"} and "Paso 3 de 6" in v.actual.controls[0].value
    v.instancia.value = "6 4 3 *"
    v.ejecutar(v.decidir)
    assert v.solucion is None and v.veredicto._titulo.value == "No"
    v.ejecutar(lambda: v.elegir("hobbits"))
    v.ejecutar(v.decidir)
    assert v.solucion.longitud == 11 and len(v.lienzo.posiciones) == 16
    v.instancia.value = "4 2"
    v.ejecutar(v.decidir)
    assert v.solucion is None
    v.ejecutar(lambda: v.elegir("ocho"))
    v.instancia.value = "123 456 078"
    v.ejecutar(v.decidir)
    assert v.solucion.longitud == 2 and not v.lienzo.posiciones
    v.instancia.value = "123 456 870"
    v.ejecutar(v.decidir)
    assert v.solucion is None and "impar" in v.datos.controls[1].controls[1].value
    v.ejecutar(lambda: v.elegir("mochila"))
    v.ejecutar(v.decidir)
    assert v.veredicto._titulo.value == "Sí"
    v.instancia.value = "2 3 4 5 / 3 4 5 6 / 5 / 8"
    v.ejecutar(v.decidir)
    assert v.veredicto._titulo.value == "No"
    v.instancia.value = "2 3 / 3"
    v.ejecutar(v.decidir)
    assert v.aviso.visible
    v.ejecutar(lambda: v.elegir("hanoi"))
    v.ejecutar(v.decidir)
    assert v.solucion.longitud == 7 and not v.lienzo.posiciones and "27 estados" in v.nota_lienzo.value
    v.instancia.value = "2"
    v.ejecutar(v.decidir)
    assert len(v.lienzo.posiciones) == 9
    v.demostrar({"problema": "hanoi", "instancia": "4", "paso": "fin"})
    assert v.solucion.longitud == 15 and v.indice == 15
