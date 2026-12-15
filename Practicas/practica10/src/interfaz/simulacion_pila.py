"""Simulación gráfica de un autómata de pila sobre el lienzo (compartida por las secciones de las Prácticas 6 y 7).

La sección que la use debe tener ``self.ap`` (el autómata que se simula), ``self.lienzo`` y ``self.ejecutar``.
Puede redefinir ``detalle_extra(cuadro)`` para agregar renglones al panel (la Práctica 7 indica qué producción
corresponde a la transición usada).
"""

from __future__ import annotations

import flet as ft

from nucleo.automata import LAMBDA
from nucleo.errores import ErrorTC
from nucleo.pila import CRITERIOS, RAMAS, RECORRIDO, AnimacionAP

from .componentes import Veredicto, tarjeta
from .tema import MONO, Paleta, pantalla


class SimuladorPila:
    """Mezcla con los controles y la lógica de la tarjeta «Simulación gráfica»."""

    def tarjeta_simulacion(self, palabra: str = "", titulo: str = "Simulación gráfica") -> ft.Control:
        self.animacion: AnimacionAP | None = None
        self.palabra = ft.TextField(label="Palabra", hint_text="vacío = λ", width=240, value=palabra,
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

        tablero = ft.Row([
            ft.Container(ft.Column([ft.Text("Pila", size=13, color=Paleta.TENUE), self.pila_visual],
                                   horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=6),
                         width=130, padding=10, border=ft.Border.all(1, Paleta.BORDE), border_radius=10),
            ft.Column([ft.Row([ft.Text("Entrada:", size=13, color=Paleta.TENUE), self.cinta]), self.detalle,
                       self.configuraciones], spacing=10, expand=True)],
            spacing=20, vertical_alignment=ft.CrossAxisAlignment.START)
        return tarjeta(ft.Column([
            ft.Row([self.palabra, ft.FilledButton("Preparar", icon=ft.Icons.PLAY_ARROW, on_click=lambda e: self.ejecutar(self.preparar)),
                    *self.botones.values(), self.modo], wrap=True, spacing=8),
            tablero, self.veredicto], spacing=14), titulo, ft.Icons.SLOW_MOTION_VIDEO)

    def detalle_extra(self, cuadro) -> list[str]:
        return []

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
                 f"Transición usada: {usada if a.modo == RECORRIDO else str(len(cuadro.usadas)) + ' en este paso'}",
                 *self.detalle_extra(cuadro)]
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
                texto.append(ft.Text(pantalla("Se detuvieron: " + ", ".join(x.texto(a.palabra) for x in cuadro.detenidas[:10])),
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

