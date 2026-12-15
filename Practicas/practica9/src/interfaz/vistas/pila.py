"""Autómatas de pila: definición, dibujo y simulación gráfica (Práctica 6, Ejercicio 2)."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from nucleo.automata import LAMBDA
from nucleo.errores import ErrorTC
from nucleo.pila import CRITERIOS, FINAL, VACIA, AutomataPila
from nucleo.visual import Geometria, para_lienzo

from ..componentes import tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, pantalla
from ..simulacion_pila import SimuladorPila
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


class Pila(SimuladorPila, Vista):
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
        simulacion = self.tarjeta_simulacion("aabb")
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
