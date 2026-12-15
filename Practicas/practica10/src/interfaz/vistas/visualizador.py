"""Visualización de autómatas y simulación gráfica (Práctica 5, Ejercicio 3)."""

from __future__ import annotations

import flet as ft

from nucleo.algoritmos import HaciaMinimo, QuitarLambda
from nucleo.automata import LAMBDA, Automata, conjunto
from nucleo.errores import ErrorTC
from nucleo.kleene import ConstruccionThompson
from nucleo.visual import Animacion, Geometria, para_lienzo

from ..componentes import Veredicto, tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, Paleta, pantalla
from .base import Vista

CONVERSIONES = {
    "ninguna": "Sólo el autómata activo",
    "lambda": "Quitar transiciones λ (Práctica 3)",
    "subconjuntos": "Construcción de subconjuntos (Práctica 3)",
    "minimo": "AFD mínimo (Práctica 3)",
    "thompson": "Expresión regular → AFN-λ → AFD mínimo (Práctica 4)",
}


def convertir(clave: str, automata: Automata | None, expresion: str) -> tuple[Automata | None, Automata | None, str]:
    """Devuelve (original, resultado, descripción) para una de las conversiones."""
    if clave == "thompson":
        if not expresion.strip():
            raise ErrorTC("Escriba una expresión regular.")
        thompson = ConstruccionThompson(expresion.strip()).resolver()
        cadena = thompson.hacia_minimo()
        return thompson.automata, cadena.afd_minimo, "Thompson y, del lado derecho, el AFD mínimo equivalente."
    if automata is None:
        raise ErrorTC("Primero defina un autómata en «Editor» o ábralo en «Biblioteca».")
    if clave == "ninguna":
        return automata, None, ""
    if clave == "lambda":
        if not automata.tiene_lambda:
            raise ErrorTC("El autómata activo no tiene transiciones λ.")
        r = QuitarLambda(automata).resolver()
        return automata, r.salida, r.resumen
    cadena = HaciaMinimo(automata).resolver()
    if clave == "subconjuntos":
        if cadena.determinista is None:
            raise ErrorTC("El autómata activo ya es determinista; no hace falta la construcción de subconjuntos.")
        return automata, cadena.determinista.salida, cadena.determinista.resumen
    return automata, cadena.afd_minimo, cadena.minimo.resumen


class Visualizador(Vista):
    CLAVE = "visualizador"
    TITULO = "Visualizador"
    ICONO = ft.Icons.GESTURE
    DESCRIPCION = "Dibuje un autómata, reacomode sus estados arrastrándolos y vea cómo procesa una palabra."
    USA_AUTOMATA = True
    PASOS = [
        "Elija qué dibujar: el autómata activo o el resultado de una conversión de las Prácticas 3 y 4 (se ven los dos lado a lado).",
        "Los estados se colocan por capas desde el estado inicial; arrástrelos con el ratón para reacomodarlos.",
        "Escriba una palabra y pulse «Preparar». Avance o retroceda símbolo por símbolo con las flechas, o vaya al inicio o al final.",
        "Se resaltan el estado (o el conjunto de estados, en un AFN) activo y las transiciones usadas en cada paso.",
        "Al terminar la palabra aparece si se acepta o se rechaza.",
    ]

    def contenido(self) -> ft.Control:
        self.conversion = ft.Dropdown(label="Qué dibujar", value="ninguna", width=420,
                                      options=[ft.dropdown.Option(k, v) for k, v in CONVERSIONES.items()],
                                      on_select=lambda e: self.ejecutar(self.dibujar))
        self.expresion = ft.TextField(label="Expresión regular", hint_text="(a + b)*abb", width=300,
                                      text_style=ft.TextStyle(font_family=MONO), visible=False,
                                      on_submit=lambda e: self.ejecutar(self.dibujar))
        self.lado = ft.SegmentedButton(selected=["izquierda"], segments=[
            ft.Segment(value="izquierda", label=ft.Text("Simular en el original")),
            ft.Segment(value="derecha", label=ft.Text("Simular en el resultado"))],
            on_change=lambda e: self.ejecutar(self.reiniciar))
        self.izquierda = Lienzo(1170, 400)
        self.derecha = Lienzo(1170, 400)
        self.titulo_izq = ft.Text("Original", weight=ft.FontWeight.W_600)
        self.titulo_der = ft.Text("Resultado", weight=ft.FontWeight.W_600)
        self.nota = ft.Text("", size=13, color=Paleta.TENUE)
        self.panel_der = ft.Column([self.titulo_der, self.derecha], visible=False)
        self.palabra = ft.TextField(label="Palabra", hint_text="vacío = λ", width=260,
                                    text_style=ft.TextStyle(font_family=MONO),
                                    on_submit=lambda e: self.ejecutar(self.preparar))
        self.cinta = ft.Row(spacing=4, wrap=True)
        self.estado = ft.Text("", font_family=MONO, size=14, selectable=True)
        self.veredicto = Veredicto()
        self.botones = {
            "inicio": ft.IconButton(ft.Icons.FIRST_PAGE, tooltip="Al inicio", on_click=lambda e: self.ejecutar(lambda: self.ir("inicio"))),
            "atras": ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Retroceder un símbolo", on_click=lambda e: self.ejecutar(lambda: self.ir("atras"))),
            "adelante": ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Avanzar un símbolo", on_click=lambda e: self.ejecutar(lambda: self.ir("adelante"))),
            "fin": ft.IconButton(ft.Icons.LAST_PAGE, tooltip="Al final", on_click=lambda e: self.ejecutar(lambda: self.ir("fin"))),
        }
        self.animacion: Animacion | None = None
        self.original: Automata | None = None
        self.resultado: Automata | None = None
        eleccion = tarjeta(ft.Column([ft.Row([self.conversion, self.expresion,
                                              ft.FilledButton("Dibujar", icon=ft.Icons.BRUSH,
                                                              on_click=lambda e: self.ejecutar(self.dibujar)),
                                              ft.TextButton("Recolocar", icon=ft.Icons.AUTO_FIX_HIGH,
                                                            on_click=lambda e: self.ejecutar(self.dibujar))],
                                             wrap=True, spacing=10), self.nota]), "Autómata", ft.Icons.ACCOUNT_TREE)
        dibujos = ft.Column([ft.Column([self.titulo_izq, self.izquierda]), self.panel_der], spacing=16)
        simulacion = tarjeta(ft.Column([
            ft.Row([self.palabra, ft.FilledButton("Preparar", icon=ft.Icons.PLAY_ARROW,
                                                  on_click=lambda e: self.ejecutar(self.preparar)),
                    *self.botones.values(), self.lado], wrap=True, spacing=8),
            ft.Row([ft.Text("Cinta:", size=13, color=Paleta.TENUE), self.cinta]),
            ft.Row([ft.Text("Paso:", size=13, color=Paleta.TENUE), self.estado]),
            self.veredicto], spacing=12), "Simulación gráfica", ft.Icons.SLOW_MOTION_VIDEO)
        return ft.Column([eleccion, tarjeta(dibujos, "Diagrama (arrastre los estados para reacomodarlos)", ft.Icons.GESTURE), simulacion], spacing=16)

    def al_mostrar(self) -> None:
        self.ejecutar(self.dibujar)

    # ------------------------------------------------------------------
    @staticmethod
    def _geometria(m: Automata):
        return lambda posiciones: Geometria.de(m, posiciones)

    def dibujar(self) -> None:
        clave = self.conversion.value or "ninguna"
        self.expresion.visible = clave == "thompson"
        if clave != "thompson" and self.sesion.automata is None:
            self.izquierda.cargar(None, None)
            self.panel_der.visible = False
            self.nota.value = "Sin autómata activo: ábralo en «Biblioteca» o elija la conversión de una expresión."
            return
        self.original, self.resultado, descripcion = convertir(clave, self.sesion.automata, self.expresion.value or "")
        self.izquierda.cargar(para_lienzo(self.original, self.izquierda.ancho, self.izquierda.alto),
                              self._geometria(self.original))
        self.titulo_izq.value = pantalla(f"{'AFN-λ de Thompson' if clave == 'thompson' else 'Original'}: "
                                         f"{self.original.tipo}, {len(self.original.estados)} estados")
        self.panel_der.visible = self.resultado is not None
        if self.resultado is not None:
            self.derecha.cargar(para_lienzo(self.resultado, self.derecha.ancho, self.derecha.alto),
                                self._geometria(self.resultado))
            self.titulo_der.value = pantalla(f"Resultado: {self.resultado.tipo}, {len(self.resultado.estados)} estados")
        self.nota.value = pantalla(descripcion)
        self.reiniciar()

    def _lienzo_y_automata(self) -> tuple[Lienzo, Automata]:
        if (self.lado.selected or ["izquierda"])[0] == "derecha" and self.resultado is not None:
            return self.derecha, self.resultado
        if self.original is None:
            raise ErrorTC("Primero pulse «Dibujar».")
        return self.izquierda, self.original

    def _texto(self) -> str:
        t = (self.palabra.value or "").strip()
        return "" if t in (LAMBDA, "ε") else t

    def preparar(self) -> None:
        lienzo, m = self._lienzo_y_automata()
        self.animacion = Animacion(m, self._texto())
        self._pintar()

    def ir(self, a_donde: str) -> None:
        if self.animacion is None:
            self.preparar()
        anim = self.animacion
        {"inicio": lambda: anim.ir(0), "atras": anim.retroceder, "adelante": anim.avanzar,
         "fin": lambda: anim.ir(len(anim.cuadros) - 1)}[a_donde]()
        self._pintar()

    def reiniciar(self) -> None:
        self.animacion = None
        self.veredicto.ocultar()
        self.cinta.controls = []
        self.estado.value = ""
        for lienzo in (self.izquierda, self.derecha):
            if lienzo.posiciones:
                lienzo.resaltar()

    def _pintar(self) -> None:
        lienzo, m = self._lienzo_y_automata()
        otro = self.derecha if lienzo is self.izquierda else self.izquierda
        if otro.posiciones:
            otro.resaltar()
        anim = self.animacion
        cuadro = anim.actual
        lienzo.resaltar(cuadro.activos, cuadro.claves)
        celdas = []
        for i, c in enumerate(anim.palabra):
            leido = i < cuadro.numero
            actual = i == cuadro.numero - 1
            celdas.append(ft.Container(
                ft.Text(c, font_family=MONO, size=16, weight=ft.FontWeight.BOLD,
                        color=Paleta.SUPERFICIE if actual else (Paleta.TENUE if leido else Paleta.TEXTO)),
                width=32, height=36, alignment=ft.Alignment.CENTER, border_radius=6,
                bgcolor=Paleta.GUINDA if actual else ("#ECE7EA" if leido else Paleta.SUPERFICIE),
                border=ft.Border.all(1, Paleta.BORDE)))
        self.cinta.controls = celdas or [ft.Text("λ (palabra vacía)", color=Paleta.TENUE, font_family=MONO)]
        lectura = "inicio" if cuadro.simbolo is None else f"lee «{cuadro.simbolo}»"
        self.estado.value = pantalla(f"{cuadro.numero}/{len(anim.cuadros) - 1} · {lectura} · leído «{cuadro.leido or LAMBDA}» · "
                                     f"activos {conjunto(cuadro.activos, m.estados)}")
        self.botones["inicio"].disabled = self.botones["atras"].disabled = anim.al_inicio
        self.botones["adelante"].disabled = self.botones["fin"].disabled = anim.al_final
        veredicto = anim.veredicto()
        if veredicto is None:
            self.veredicto.ocultar()
        else:
            motivo = ("contiene un estado de aceptación" if anim.aceptada else
                      "no quedan estados activos" if not cuadro.activos else "ningún estado activo es de aceptación")
            self.veredicto.mostrar(anim.aceptada, pantalla(f"«{anim.palabra or LAMBDA}»: {motivo}."))

    # -- capturas reproducibles (TC_DEMO) ----------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """Deja la sección en un estado dado: conversión, expresión, palabra, lado y número de pasos."""
        self.conversion.value = opciones.get("conversion", self.conversion.value)
        self.expresion.value = opciones.get("expresion", "")
        self.ejecutar(self.dibujar)
        if "lado" in opciones:
            self.lado.selected = [opciones["lado"]]
        if "mover" in opciones:                      # estado:x:y
            q, x, y = opciones["mover"].split(":")
            lienzo = self.derecha if opciones.get("lado") == "derecha" else self.izquierda
            lienzo.mover(q, (float(x), float(y)))
        if "palabra" in opciones:
            self.palabra.value = opciones["palabra"]
            self.ejecutar(self.preparar)
            for _ in range(int(opciones.get("pasos", "0"))):
                self.ejecutar(lambda: self.ir("adelante"))
