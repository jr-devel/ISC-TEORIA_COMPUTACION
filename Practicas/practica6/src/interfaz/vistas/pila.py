"""Autómatas de pila: definición, dibujo y simulación gráfica (Práctica 6, Ejercicio 2)."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from nucleo.automata import LAMBDA
from nucleo.errores import ErrorTC
from nucleo.pila import CRITERIOS, FINAL, RAMAS, RECORRIDO, VACIA, AnimacionAP, AutomataPila
from nucleo.visual import Geometria, para_lienzo

from ..componentes import Veredicto, tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, Paleta, pantalla
from .base import Vista

# Ejemplo del Anexo 1 de la práctica: a^n b^n (n ≥ 1), con X como fondo de la pila
EJEMPLO = """q0, a, X ; q0, YX
q0, a, Y ; q0, YY
q0, b, Y ; q1, λ
q1, b, Y ; q1, λ
q1, λ, X ; q2, X"""


def criterio_de(ap_finales: frozenset[str]) -> str:
    """Un .jff no guarda el criterio: sin estados finales se supone pila vacía."""
    return FINAL if ap_finales else VACIA


def texto_de(ap: AutomataPila) -> str:
    return "\n".join(f"{t.origen}, {t.lee or LAMBDA}, {t.retira or LAMBDA} ; {t.destino}, {t.apila or LAMBDA}"
                     for t in ap.transiciones)


class Pila(Vista):
    CLAVE = "pila"
    TITULO = "Autómatas de pila"
    ICONO = ft.Icons.LAYERS
    DESCRIPCION = "Defina un autómata de pila, véalo dibujado y siga paso a paso los cambios de estado y de la pila."
    PASOS = [
        "Escriba una transición por renglón: «origen, lee, retira ; destino, apila» (λ o vacío = nada). "
        "Ejemplo: «q0, a, Z ; q0, YZ» lee a con Z en el tope y deja YZ (Y queda en el tope).",
        "Indique el estado inicial, los finales (separados por comas), el símbolo inicial de la pila y el criterio de aceptación; "
        "pulse «Aplicar». También puede abrir un .jff de autómata de pila de JFLAP.",
        "Escriba una palabra y pulse «Preparar». «Un recorrido» sigue un solo camino (el que acepta, o el que más avanza si se rechaza); "
        "«Todas las ramas» avanza todas las configuraciones a la vez.",
        "Avance o retroceda una transición con las flechas. Se resaltan el estado y la transición usada, la entrada pendiente, "
        "el tope y la pila completa.",
        "La palabra se acepta si al menos un recorrido consume toda la entrada y cumple el criterio.",
    ]

    def contenido(self) -> ft.Control:
        self.ap: AutomataPila | None = None
        self.animacion: AnimacionAP | None = None
        self.ejemplos = ft.Dropdown(label="Autómatas de pila en la biblioteca", width=420,
                                    on_select=lambda e: self.ejecutar(self.abrir_ejemplo))
        self.transiciones = ft.TextField(label="Transiciones", value=EJEMPLO, multiline=True, min_lines=6, max_lines=14,
                                         width=420, text_style=ft.TextStyle(font_family=MONO, size=14))
        self.inicial = ft.TextField(label="Estado inicial", value="q0", width=150)
        self.finales = ft.TextField(label="Finales", value="q2", width=150, hint_text="q2, q3")
        self.fondo = ft.TextField(label="Símbolo inicial de pila", value="X", width=190)
        self.criterio = ft.SegmentedButton(selected=[FINAL], segments=[
            ft.Segment(value=FINAL, label=ft.Text("Estado final")),
            ft.Segment(value=VACIA, label=ft.Text("Pila vacía"))],
            on_change=lambda e: self.ejecutar(self.cambiar_criterio))
        self.quintupla = ft.Column(spacing=2)
        self.lienzo = Lienzo(1170, 420)
        self.titulo_dibujo = ft.Text("", weight=ft.FontWeight.W_600)

        self.palabra = ft.TextField(label="Palabra", hint_text="vacío = λ", width=240, value="aabb",
                                    text_style=ft.TextStyle(font_family=MONO),
                                    on_submit=lambda e: self.ejecutar(self.preparar))
        self.modo = ft.SegmentedButton(selected=[RECORRIDO], segments=[
            ft.Segment(value=RECORRIDO, label=ft.Container(ft.Text("Un recorrido", no_wrap=True), width=110)),
            ft.Segment(value=RAMAS, label=ft.Container(ft.Text("Todas las ramas", no_wrap=True), width=135))],
            on_change=lambda e: self.ejecutar(self.preparar))
        self.botones = {
            "inicio": ft.IconButton(ft.Icons.FIRST_PAGE, tooltip="Al inicio", on_click=lambda e: self.ejecutar(lambda: self.ir("inicio"))),
            "atras": ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Retroceder una transición", on_click=lambda e: self.ejecutar(lambda: self.ir("atras"))),
            "adelante": ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Avanzar una transición", on_click=lambda e: self.ejecutar(lambda: self.ir("adelante"))),
            "fin": ft.IconButton(ft.Icons.LAST_PAGE, tooltip="Al final", on_click=lambda e: self.ejecutar(lambda: self.ir("fin"))),
        }
        self.cinta = ft.Row(spacing=4, wrap=True)
        self.pila_visual = ft.Column(spacing=3, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.detalle = ft.Column(spacing=4)
        self.configuraciones = ft.Column(spacing=2)
        self.veredicto = Veredicto()

        definicion = tarjeta(ft.Row([
            ft.Column([self.ejemplos, self.transiciones], spacing=10),
            ft.Column([ft.Row([self.inicial, self.finales, self.fondo], spacing=10, wrap=True), self.criterio,
                       ft.Row([ft.FilledButton("Aplicar", icon=ft.Icons.CHECK, on_click=lambda e: self.ejecutar(self.aplicar)),
                               ft.OutlinedButton("Guardar .jff", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.ejecutar(self.guardar)),
                               ft.TextButton("Recolocar", icon=ft.Icons.AUTO_FIX_HIGH, on_click=lambda e: self.ejecutar(self.dibujar))],
                              spacing=8, wrap=True),
                       self.quintupla], spacing=12, expand=True)],
            spacing=24, vertical_alignment=ft.CrossAxisAlignment.START), "Definición", ft.Icons.EDIT_NOTE)
        dibujo = tarjeta(ft.Column([self.titulo_dibujo, self.lienzo]), "Diagrama (arrastre los estados para reacomodarlos)",
                         ft.Icons.GESTURE)
        tablero = ft.Row([
            ft.Container(ft.Column([ft.Text("Pila", size=13, color=Paleta.TENUE), self.pila_visual],
                                   horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
                         width=130, padding=10, border=ft.Border.all(1, Paleta.BORDE), border_radius=10),
            ft.Column([ft.Row([ft.Text("Entrada:", size=13, color=Paleta.TENUE), self.cinta]), self.detalle,
                       self.configuraciones], spacing=10, expand=True)],
            spacing=20, vertical_alignment=ft.CrossAxisAlignment.START)
        simulacion = tarjeta(ft.Column([
            ft.Row([self.palabra, ft.FilledButton("Preparar", icon=ft.Icons.PLAY_ARROW, on_click=lambda e: self.ejecutar(self.preparar)),
                    *self.botones.values(), self.modo], wrap=True, spacing=8),
            tablero, self.veredicto], spacing=14), "Simulación gráfica", ft.Icons.SLOW_MOTION_VIDEO)
        self._llenar_ejemplos()
        return ft.Column([definicion, dibujo, simulacion], spacing=16)

    def al_mostrar(self) -> None:
        if self.ap is None:
            self.ejecutar(self.aplicar)

    # -- definición ------------------------------------------------------------------------
    def _archivos(self) -> list[Path]:
        raiz = self.sesion.biblioteca
        if not raiz.is_dir():
            return []
        return sorted(p for p in raiz.rglob("*.jff") if "<type>pda</type>" in p.read_text(encoding="utf-8", errors="ignore"))

    def _llenar_ejemplos(self) -> None:
        self.ejemplos.options = [ft.dropdown.Option(str(p), p.stem) for p in self._archivos()]

    def aplicar(self) -> None:
        criterio = (self.criterio.selected or [FINAL])[0]
        finales = [f for f in (self.finales.value or "").replace(";", ",").split(",")]
        self.ap = AutomataPila.de_texto(self.transiciones.value or "", (self.inicial.value or "").strip(), finales,
                                        criterio, (self.fondo.value or "Z").strip() or "Z", "definido")
        self.dibujar()

    def abrir_ejemplo(self) -> None:
        if not self.ejemplos.value:
            return
        self.abrir(Path(self.ejemplos.value))

    def abrir(self, ruta: Path, criterio: str | None = None) -> None:
        ap = AutomataPila.de_jff(ruta, FINAL)
        ap.criterio = criterio or criterio_de(ap.finales)
        self.ap = ap
        self.transiciones.value = texto_de(ap)
        self.inicial.value = ap.inicial
        self.finales.value = ", ".join(ap.orden(ap.finales))
        self.fondo.value = ap.fondo
        self.criterio.selected = [ap.criterio]
        self.dibujar()

    def cambiar_criterio(self) -> None:
        if self.ap is not None:
            self.ap.criterio = (self.criterio.selected or [FINAL])[0]
            self._mostrar_quintupla()
            self.reiniciar()

    def guardar(self) -> None:
        if self.ap is None:
            raise ErrorTC("Primero aplique una definición.")
        destino = self.salida(f"{self.ap.nombre or 'automata-pila'}.jff")
        self.ap.posiciones = dict(self.lienzo.posiciones)
        self.ap.a_jff(destino)
        self.aviso.mostrar(f"Guardado en {destino}. JFLAP no guarda el criterio: al simular elija «{CRITERIOS[self.ap.criterio]}».", "ok")

    def _mostrar_quintupla(self) -> None:
        ap = self.ap
        self.quintupla.controls = [ft.Text(pantalla(f"{ap.tipo} · {len(ap.estados)} estados · {len(ap.transiciones)} transiciones"),
                                           weight=ft.FontWeight.W_600)] + [
            ft.Text(pantalla(linea), font_family=MONO, size=13, selectable=True) for linea in ap.quintupla()]

    # -- dibujo ----------------------------------------------------------------------------
    @staticmethod
    def geometria(ap: AutomataPila):
        etiquetas = lambda p, q, lista: "\n".join(t.etiqueta for t in lista)  # noqa: E731
        return lambda posiciones: Geometria.de(ap, posiciones, etiquetas)

    def dibujar(self) -> None:
        if self.ap is None:
            return
        self.lienzo.cargar(para_lienzo(self.ap, self.lienzo.ancho, self.lienzo.alto, None), self.geometria(self.ap))
        self.titulo_dibujo.value = pantalla(f"{self.ap.nombre}: {self.ap.tipo}, aceptación por {CRITERIOS[self.ap.criterio]}")
        self._mostrar_quintupla()
        self.reiniciar()

    # -- simulación ------------------------------------------------------------------------
    def _texto(self) -> str:
        t = (self.palabra.value or "").strip()
        return "" if t in (LAMBDA, "ε") else t

    def preparar(self) -> None:
        if self.ap is None:
            raise ErrorTC("Primero aplique una definición o abra un autómata.")
        self.animacion = AnimacionAP(self.ap, self._texto(), (self.modo.selected or [RECORRIDO])[0])
        self._pintar()

    def ir(self, a_donde: str) -> None:
        if self.animacion is None:
            self.preparar()
        a = self.animacion
        {"inicio": lambda: a.ir(0), "atras": a.retroceder, "adelante": a.avanzar,
         "fin": lambda: a.ir(len(a.cuadros) - 1)}[a_donde]()
        self._pintar()

    def reiniciar(self) -> None:
        self.animacion = None
        self.veredicto.ocultar()
        self.cinta.controls, self.pila_visual.controls = [], []
        self.detalle.controls, self.configuraciones.controls = [], []
        if self.lienzo.posiciones:
            self.lienzo.resaltar()

    def _celda(self, texto: str, fondo: str, color: str, ancho: int = 32) -> ft.Container:
        return ft.Container(ft.Text(pantalla(texto), font_family=MONO, size=16, weight=ft.FontWeight.BOLD, color=color),
                            width=ancho, height=34, alignment=ft.Alignment.CENTER, border_radius=6, bgcolor=fondo,
                            border=ft.Border.all(1, Paleta.BORDE))

    def _pintar(self) -> None:
        a = self.animacion
        cuadro = a.actual
        self.lienzo.resaltar(cuadro.activos, cuadro.claves)
        c = cuadro.principal
        leidos = c.leidos if c else 0
        self.cinta.controls = [self._celda(s, "#ECE7EA" if i < leidos else Paleta.SUPERFICIE,
                                           Paleta.TENUE if i < leidos else Paleta.TEXTO)
                               for i, s in enumerate(a.palabra)] or [ft.Text("λ (palabra vacía)", color=Paleta.TENUE, font_family=MONO)]
        pila = c.pila if c else ""
        visibles = pila[:12]
        self.pila_visual.controls = ([ft.Text("tope", size=11, color=Paleta.GUINDA)] if pila else []) + [
            self._celda(s, Paleta.GUINDA if i == 0 else Paleta.GUINDA_CLARO, Paleta.SUPERFICIE if i == 0 else Paleta.GUINDA, 70)
            for i, s in enumerate(visibles)] + (
            [ft.Text(f"… {len(pila) - 12} más", size=11, color=Paleta.TENUE)] if len(pila) > 12 else []) + (
            [] if pila else [ft.Text("vacía", color=Paleta.TENUE, font_family=MONO)])
        usada = ", ".join(t.etiqueta + f"  ({t.origen} → {t.destino})" for t in cuadro.usadas) or "—"
        cual = ""
        if a.modo == RAMAS and c is not None:
            cual = (" · se muestra la configuración activa que más ha leído" if cuadro.configuraciones
                    else " · ya no hay configuraciones activas; se muestra la detenida que más leyó")
        filas = [f"Paso {cuadro.numero} de {len(a.cuadros) - 1}{cual}",
                 f"Estado: {c.estado if c else '—'}",
                 f"Entrada pendiente: {c.pendiente(a.palabra) or LAMBDA if c else '—'}",
                 f"Tope: {c.tope or 'pila vacía' if c else '—'}",
                 f"Pila completa (tope a la izquierda): {pila or LAMBDA}",
                 f"Transición usada: {usada if a.modo == RECORRIDO else str(len(cuadro.usadas)) + ' en este paso'}"]
        self.detalle.controls = [ft.Text(pantalla(f), font_family=MONO, size=14, selectable=True) for f in filas]
        if a.modo == RAMAS:
            confs = list(cuadro.configuraciones)
            texto = [ft.Text(pantalla(f"Configuraciones activas ({len(confs)}):"), size=13, color=Paleta.TENUE)]
            texto += [ft.Text(pantalla(x.texto(a.palabra)), font_family=MONO, size=13,
                              color=Paleta.EXITO if a.automata.es_aceptacion(x, a.palabra) else Paleta.TEXTO)
                      for x in confs[:24]]
            if len(confs) > 24:
                texto.append(ft.Text(f"… y {len(confs) - 24} más", size=12, color=Paleta.TENUE))
            if cuadro.detenidas:
                texto.append(ft.Text(pantalla(f"Se detuvieron: " + ", ".join(x.texto(a.palabra) for x in cuadro.detenidas[:10])),
                                     size=12, color=Paleta.TENUE))
            self.configuraciones.controls = texto
        else:
            self.configuraciones.controls = []
        self.botones["inicio"].disabled = self.botones["atras"].disabled = a.al_inicio
        self.botones["adelante"].disabled = self.botones["fin"].disabled = a.al_final
        veredicto = a.veredicto()
        if veredicto is None:
            self.veredicto.ocultar()
        else:
            criterio = CRITERIOS[a.automata.criterio]
            motivo = {"acepta": f"un recorrido consume la palabra y cumple el criterio ({criterio})",
                      "rechaza": f"ningún recorrido consume la palabra cumpliendo el criterio ({criterio})",
                      "inconcluso": "se alcanzó el límite de configuraciones sin aceptar; el resultado no es concluyente"}[veredicto]
            self.veredicto.mostrar(veredicto == "acepta", pantalla(f"«{a.palabra or LAMBDA}»: {motivo}."),
                                   "Inconcluso" if veredicto == "inconcluso" else None)

    # -- capturas reproducibles (TC_DEMO) ----------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """archivo=ruta;criterio=final|vacia;palabra=w;modo=recorrido|ramas;pasos=n;mover=q:x:y"""
        if "archivo" in opciones:
            ruta = Path(opciones["archivo"])
            self.ejecutar(lambda: self.abrir(ruta if ruta.is_absolute() else self.sesion.raiz / ruta, opciones.get("criterio")))
        for movimiento in filter(None, opciones.get("mover", "").split("|")):     # q:x:y|q:x:y
            q, x, y = movimiento.split(":")
            self.lienzo.mover(q, (float(x), float(y)))
        if "modo" in opciones:
            self.modo.selected = [opciones["modo"]]
        if "palabra" in opciones:
            self.palabra.value = opciones["palabra"]
            self.ejecutar(self.preparar)
            pasos = opciones.get("pasos", "0")
            for _ in range(10 ** 4 if pasos == "fin" else int(pasos)):
                if self.animacion.al_final:
                    break
                self.ejecutar(lambda: self.ir("adelante"))
