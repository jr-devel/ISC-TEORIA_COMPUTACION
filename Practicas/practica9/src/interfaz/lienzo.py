"""Lienzo interactivo (Práctica 5): pinta la geometría de ``nucleo.visual`` y permite arrastrar estados.

No calcula nada del diagrama: recibe una :class:`~nucleo.visual.Geometria` y la
convierte en figuras de ``flet.canvas``. Al arrastrar un estado sólo cambia su
posición; la geometría se vuelve a calcular con las posiciones nuevas.
"""

from __future__ import annotations

from typing import Callable, Iterable, Mapping

import flet as ft
import flet.canvas as cv

from nucleo.visual import Geometria, Punto, TrazoArista, TrazoEstado, escalar

from .tema import FUENTE, RADIO, Paleta, pantalla


class Lienzo(ft.Container):
    """Diagrama arrastrable.

    ``geometria_de(posiciones)`` es una función que devuelve la geometría para
    unas posiciones dadas; así el mismo lienzo sirve para autómatas finitos,
    de pila y máquinas de Turing (cambian sólo las etiquetas).
    """

    def __init__(self, ancho: int = 640, alto: int = 360) -> None:
        self.ancho, self.alto = ancho, alto
        self.lienzo = cv.Canvas(width=ancho, height=alto)
        self.posiciones: dict[str, Punto] = {}
        self._geometria_de: Callable[[Mapping[str, Punto]], Geometria] | None = None
        self._arrastrado: str | None = None
        self.activos: set[str] = set()
        self.claves: set[tuple[str, str]] = set()
        self.al_mover: Callable[[str, Punto], None] | None = None
        self._vacio = ft.Column([ft.Icon(ft.Icons.ACCOUNT_TREE_OUTLINED, size=40, color=Paleta.BORDE),
                                 ft.Text("Aún no hay nada que dibujar.", color=Paleta.TENUE)],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                alignment=ft.MainAxisAlignment.CENTER, width=ancho, height=alto)
        gestos = ft.GestureDetector(content=ft.Stack([self.lienzo, self._vacio], width=ancho, height=alto),
                                    on_pan_start=self._inicio, on_pan_update=self._mover, on_pan_end=self._fin,
                                    drag_interval=20, mouse_cursor=ft.MouseCursor.MOVE)
        super().__init__(gestos, width=ancho, height=alto, bgcolor="#FCFBFB",
                         border=ft.Border.all(1, Paleta.BORDE), border_radius=RADIO)

    # -- datos --------------------------------------------------------------------------------
    def cargar(self, posiciones: Mapping[str, Punto] | None,
               geometria_de: Callable[[Mapping[str, Punto]], Geometria] | None, margen: float = 60.0) -> "Lienzo":
        """Coloca los estados (posiciones del procedimiento propio, escaladas al lienzo).

        ``margen`` deja espacio en los bordes; las máquinas de Turing lo aumentan para que quepan las etiquetas de
        varios renglones de los lazos."""
        self._geometria_de = geometria_de
        self.posiciones = escalar(posiciones, self.ancho, self.alto, margen) if posiciones else {}
        self.activos, self.claves = set(), set()
        return self.repintar()

    def resaltar(self, activos: Iterable[str] = (), claves: Iterable[tuple[str, str]] = ()) -> "Lienzo":
        self.activos, self.claves = set(activos), set(claves)
        return self.repintar()

    def geometria(self) -> Geometria | None:
        if self._geometria_de is None or not self.posiciones:
            return None
        return self._geometria_de(self.posiciones)

    def repintar(self) -> "Lienzo":
        g = self.geometria()
        self._vacio.visible = g is None
        self.lienzo.shapes = [] if g is None else self._figuras(g)
        try:
            self.update()
        except Exception:            # todavía no está en una página (pruebas o antes de montar)
            pass
        return self

    # -- arrastre -----------------------------------------------------------------------------
    def _inicio(self, e: ft.DragStartEvent) -> None:
        g = self.geometria()
        if g is not None:
            self._arrastrado = g.estado_en((e.local_position.x, e.local_position.y))

    def _mover(self, e: ft.DragUpdateEvent) -> None:
        if self._arrastrado is None:
            return
        x = min(max(e.local_position.x, 30), self.ancho - 30)
        y = min(max(e.local_position.y, 30), self.alto - 30)
        self.mover(self._arrastrado, (x, y))

    def _fin(self, e) -> None:
        self._arrastrado = None

    def mover(self, estado: str, punto: Punto) -> None:
        """Cambia la posición de un estado (lo usa el arrastre y las pruebas)."""
        self.posiciones[estado] = punto
        if self.al_mover:
            self.al_mover(estado, punto)
        self.repintar()

    # -- figuras ------------------------------------------------------------------------------
    def _figuras(self, g: Geometria) -> list:
        figuras: list = []
        for a in g.aristas:
            usada = a.clave in self.claves
            color = Paleta.GUINDA if usada else Paleta.ARISTA
            figuras += self._arista(a, color, 2.8 if usada else 1.5)
        for e in g.estados:
            figuras += self._estado(e, e.nombre in self.activos)
        return figuras

    def _arista(self, a: TrazoArista, color: str, grosor: float) -> list:
        trazo = ft.Paint(color=color, stroke_width=grosor, style=ft.PaintingStyle.STROKE)
        if a.forma == "lazo":
            p0, c1, c2, p3 = a.puntos
            figuras = [cv.Path([cv.Path.MoveTo(*p0), cv.Path.CubicTo(*c1, *c2, *p3)], trazo)]
            figuras += self._punta(c2, p3, color)
        else:
            p0, c, p2 = a.puntos
            figuras = [cv.Path([cv.Path.MoveTo(*p0), cv.Path.QuadraticTo(*c, *p2)], trazo)]
            figuras += self._punta(c if a.forma == "curva" else p0, p2, color)
        x, y = a.etiqueta_en
        figuras.append(cv.Text(x, y, pantalla(a.etiqueta), alignment=ft.Alignment.CENTER,
                               style=ft.TextStyle(size=12.5, color=Paleta.ETIQUETA if color == Paleta.ARISTA else color,
                                                  font_family=FUENTE, weight=ft.FontWeight.BOLD, bgcolor="#FCFBFB")))
        return figuras

    def _estado(self, e: TrazoEstado, activo: bool) -> list:
        x, y = e.centro
        borde = Paleta.GUINDA if activo else "#3B3438"
        figuras = [cv.Circle(x, y, e.radio, ft.Paint(color=Paleta.GUINDA_CLARO if activo else Paleta.SUPERFICIE,
                                                     style=ft.PaintingStyle.FILL)),
                   cv.Circle(x, y, e.radio, ft.Paint(color=borde, stroke_width=3 if activo else 1.6,
                                                     style=ft.PaintingStyle.STROKE))]
        if e.final:
            figuras.append(cv.Circle(x, y, e.radio - 4.5, ft.Paint(color=borde, stroke_width=1.4,
                                                                   style=ft.PaintingStyle.STROKE)))
        if e.inicial:
            figuras += self._flecha((x - e.radio - 34, y), (x - e.radio - 1, y), Paleta.TEXTO)
        nombre = pantalla(e.nombre) if len(e.nombre) <= 12 else pantalla(e.nombre)[:10] + "…"
        figuras.append(cv.Text(x, y, nombre, alignment=ft.Alignment.CENTER,
                               style=ft.TextStyle(size=13 if len(e.nombre) < 6 else 10, color=Paleta.TEXTO,
                                                  font_family=FUENTE,
                                                  weight=ft.FontWeight.W_700 if activo else None)))
        return figuras

    def _flecha(self, a: Punto, b: Punto, color: str) -> list:
        trazo = ft.Paint(color=color, stroke_width=1.8, style=ft.PaintingStyle.STROKE)
        return [cv.Line(*a, *b, trazo)] + self._punta(a, b, color)

    @staticmethod
    def _punta(desde: Punto, hasta: Punto, color: str) -> list:
        import math
        (x1, y1), (x2, y2) = desde, hasta
        ang = math.atan2(y2 - y1, x2 - x1)
        largo = 10
        p1 = (x2 - largo * math.cos(ang - 0.42), y2 - largo * math.sin(ang - 0.42))
        p2 = (x2 - largo * math.cos(ang + 0.42), y2 - largo * math.sin(ang + 0.42))
        return [cv.Path([cv.Path.MoveTo(x2, y2), cv.Path.LineTo(*p1), cv.Path.LineTo(*p2), cv.Path.Close()],
                        ft.Paint(color=color, style=ft.PaintingStyle.FILL))]
