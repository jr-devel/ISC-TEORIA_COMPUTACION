"""Gramáticas y autómatas de pila: conversión, simulación y comparación (Práctica 7, Ejercicio 2)."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from nucleo.automata import LAMBDA
from nucleo.comparacion import COINCIDE, DISCREPA, comparar, leer_cadenas
from nucleo.errores import ErrorTC
from nucleo.gramatica import ConversionAPGIC, ConversionGICAP, Gramatica, ap_a_gramatica, unir
from nucleo.pila import CRITERIOS, FINAL, RECORRIDO, VACIA, AutomataPila
from nucleo.visual import Geometria

from ..componentes import tarjeta
from ..lienzo import Lienzo
from ..simulacion_pila import SimuladorPila
from ..tema import MONO, Paleta, pantalla
from .base import Vista
from .pila import criterio_de

# El ejemplo de clase: a^n b^n con n ≥ 0 (acepta λ, ab, aabb; rechaza abab, aabbab)
EJEMPLO = "S -> aSb | λ"
CADENAS = "λ\nab\naabb\nabab\naabbab"

# Un color por paso de la construcción, en el mismo orden que los diagramas y la documentación
# (blue, red, teal, purple, orange, brown, magenta, olive, violet, black); se repite si hay más pasos.
COLORES = ["#0000FF", "#FF0000", "#008080", "#800080", "#FFA500", "#A52A2A", "#FF00FF", "#808000", "#EE82EE", "#000000"]


def color_paso(paso) -> str:
    return COLORES[(paso.numero - 1) % len(COLORES)]


class GramaticaAP(SimuladorPila, Vista):
    CLAVE = "gramatica"
    TITULO = "Gramática ↔ AP"
    ICONO = ft.Icons.SWAP_HORIZ
    DESCRIPCION = ("Convierta una gramática independiente del contexto en un autómata de pila, procese la misma cadena con los "
                   "dos modelos y compare sus resultados. También convierte un AP en gramática.")
    PASOS = [
        "Escriba la gramática, una variable por renglón: «S -> aSb | λ». Las mayúsculas (o nombres entre corchetes, como "
        "[q0Zq1]) son variables; lo demás son terminales.",
        "«Convertir a AP» construye el autómata como JFLAP (Convert CFG to PDA (LL)): una transición inicial, una λ por "
        "producción, una de lectura por terminal y la salida. La tabla muestra qué paso produjo cada transición, con su número y color.",
        "Escriba una palabra y pulse «Preparar»: el analizador de la gramática muestra una derivación si la genera y el AP se "
        "recorre transición por transición en el diagrama.",
        "En «Comparación por cadenas», escriba una cadena por renglón (λ es la vacía) y pulse «Comparar»: cada cadena se "
        "procesa con los dos modelos. «Guardar reporte» escribe el resultado en salidas/.",
        "Puntaje adicional: elija un AP de la biblioteca y su criterio, y pulse «Convertir a gramática» (construcción [pXq]).",
    ]

    def contenido(self) -> ft.Control:
        self.ap: AutomataPila | None = None
        self.conversion: ConversionGICAP | None = None
        self.inversa: ConversionAPGIC | None = None
        self.comparacion = None
        self.gramatica_txt = ft.TextField(label="Gramática", value=EJEMPLO, multiline=True, min_lines=4, max_lines=12,
                                          width=420, text_style=ft.TextStyle(font_family=MONO, size=14))
        self.inicial = ft.TextField(label="Variable inicial", hint_text="la del primer renglón", width=180)
        self.gramaticas = ft.Dropdown(label="Gramáticas en la biblioteca (.jff)", width=420,
                                      on_select=lambda e: self.ejecutar(self.abrir_gramatica))
        self.resumen = ft.Column(spacing=2)
        self.correspondencia = ft.Column(spacing=4)
        self.lienzo = Lienzo(1170, 400)
        self.titulo_dibujo = ft.Text("", weight=ft.FontWeight.W_600)
        self.derivacion = ft.Column(spacing=4)

        self.cadenas = ft.TextField(label="Cadenas (una por renglón; λ = vacía)", value=CADENAS, multiline=True,
                                    min_lines=5, max_lines=12, width=300, text_style=ft.TextStyle(font_family=MONO))
        self.podar = ft.Checkbox(label="Podar configuraciones imposibles (pila más larga que la entrada pendiente)", value=True)
        self.limite = ft.TextField(label="Límite de configuraciones", value="20000", width=200)
        self.resultados = ft.Column(spacing=6)

        self.aps = ft.Dropdown(label="Autómata de pila (.jff)", width=420, on_select=lambda e: self.ejecutar(self._criterio_del_archivo))
        self.criterio_ap = ft.SegmentedButton(selected=[FINAL], segments=[
            ft.Segment(value=FINAL, label=ft.Text("Estado final", no_wrap=True)), ft.Segment(value=VACIA, label=ft.Text("Pila vacía", no_wrap=True))])
        self.salida_inversa = ft.Column(spacing=6)

        gramatica = tarjeta(ft.Row([
            ft.Column([self.gramaticas, self.gramatica_txt], spacing=10),
            ft.Column([self.inicial,
                       ft.Row([ft.FilledButton("Convertir a AP", icon=ft.Icons.ARROW_FORWARD, on_click=lambda e: self.ejecutar(self.convertir)),
                               ft.OutlinedButton("Guardar .jff", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.ejecutar(self.guardar))],
                              spacing=8, wrap=True),
                       self.resumen], spacing=12, expand=True)],
            spacing=24, vertical_alignment=ft.CrossAxisAlignment.START), "Gramática independiente del contexto", ft.Icons.TEXT_FIELDS)
        corresp = tarjeta(self.correspondencia, "Correspondencia: cada paso de la construcción y su transición", ft.Icons.TABLE_ROWS)
        dibujo = tarjeta(ft.Column([self.titulo_dibujo, self.lienzo]), "Autómata de pila equivalente (arrastre los estados)",
                         ft.Icons.GESTURE)
        simulacion = self.tarjeta_simulacion("aabb", "Misma cadena en la gramática y en el AP")
        comparacion = tarjeta(ft.Column([
            ft.Row([self.cadenas, ft.Column([self.podar, self.limite,
                                             ft.Row([ft.FilledButton("Comparar", icon=ft.Icons.COMPARE_ARROWS, on_click=lambda e: self.ejecutar(self.comparar)),
                                                     ft.OutlinedButton("Guardar reporte", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.ejecutar(self.guardar_reporte))])],
                                            spacing=10, expand=True)], vertical_alignment=ft.CrossAxisAlignment.START),
            self.resultados], spacing=12), "Comparación por cadenas", ft.Icons.FACT_CHECK)
        inversa = tarjeta(ft.Column([
            ft.Row([self.aps, self.criterio_ap,
                    ft.FilledButton("Convertir a gramática", icon=ft.Icons.ARROW_BACK, on_click=lambda e: self.ejecutar(self.convertir_ap))],
                   wrap=True, spacing=10),
            self.salida_inversa], spacing=12), "Puntaje adicional: de un AP a una gramática", ft.Icons.UNDO)
        self._llenar_listas()
        return ft.Column([gramatica, corresp, dibujo, simulacion, comparacion, inversa], spacing=16)

    def al_mostrar(self) -> None:
        if self.conversion is None:
            self.ejecutar(self.convertir)

    # -- archivos ---------------------------------------------------------------------------
    def _jff(self, tipo: str) -> list[Path]:
        raiz = self.sesion.biblioteca
        if not raiz.is_dir():
            return []
        return sorted(p for p in raiz.rglob("*.jff") if f"<type>{tipo}</type>" in p.read_text(encoding="utf-8", errors="ignore"))

    def _llenar_listas(self) -> None:
        self.gramaticas.options = [ft.dropdown.Option(str(p), p.stem) for p in self._jff("grammar")]
        self.aps.options = [ft.dropdown.Option(str(p), p.stem) for p in self._jff("pda")]

    def abrir_gramatica(self, ruta: Path | None = None) -> None:
        ruta = ruta or (Path(self.gramaticas.value) if self.gramaticas.value else None)
        if ruta is None:
            return
        g = Gramatica.de_jff(ruta)
        self.gramatica_txt.value = g.texto()
        self.inicial.value = g.inicial
        self.convertir()

    def guardar(self) -> None:
        if self.conversion is None:
            raise ErrorTC("Primero convierta la gramática.")
        base = self.conversion.gramatica.nombre or "gramatica"
        g = self.salida(f"{base}.jff")
        a = self.salida(f"{base}-ap.jff")
        self.conversion.gramatica.a_jff(g)
        self.ap.posiciones = dict(self.lienzo.posiciones)
        self.ap.a_jff(a)
        self.aviso.mostrar(f"Guardados {g.name} y {a.name} en {g.parent}.", "ok")

    # -- conversión GIC → AP -------------------------------------------------------------------
    def convertir(self) -> None:
        g = Gramatica.de_texto(self.gramatica_txt.value or "", self.inicial.value, "gramatica")
        self.conversion = g.a_automata_pila()
        self.ap = self.conversion.automata
        self._mostrar_conversion()
        numero = {p.transicion: p.numero for p in self.conversion.pasos}
        etiquetas = lambda p, q, lista: "\n".join(f"{numero[t]}: {t.etiqueta}" for t in sorted(lista, key=numero.get))  # noqa: E731
        ap = self.ap
        self.lienzo.cargar(self._posiciones(), lambda posiciones: Geometria.de(ap, posiciones, etiquetas))
        self.lienzo.posiciones = self._posiciones()        # sin reescalar: q1 baja para que quepa la etiqueta del lazo
        self.lienzo.repintar()
        self.titulo_dibujo.value = pantalla(f"{len(self.ap.transiciones)} transiciones · acepta por estado final (q2) y, "
                                            "como q2 se alcanza con la pila vacía, también por pila vacía")
        self.reiniciar()
        self.derivacion.controls = []

    def _posiciones(self) -> dict:
        """Los tres estados en fila, tan abajo como haga falta para que quepa la etiqueta del lazo de q1."""
        ancho, alto = self.lienzo.ancho, self.lienzo.alto
        lazo = sum(1 for t in self.ap.transiciones if t.origen == t.destino == "q1")
        y = min(alto - 45, max(alto * 0.55, 16 * lazo + 110))
        return {"q0": (ancho * 0.18, y), "q1": (ancho * 0.5, y), "q2": (ancho * 0.82, y)}

    def _chip(self, paso) -> ft.Control:
        return ft.Container(ft.Text(str(paso.numero), size=12, color="#FFFFFF", weight=ft.FontWeight.BOLD),
                            width=26, height=22, border_radius=11, bgcolor=color_paso(paso), alignment=ft.Alignment.CENTER)

    def _mostrar_conversion(self) -> None:
        c = self.conversion
        g = c.usada
        renombre = [f"{v} = {k}" for k, v in c.nombres.items() if k != v]
        self.resumen.controls = [ft.Text(pantalla(t), font_family=MONO, size=13, selectable=True) for t in [
            f"V = {{{', '.join(g.variables)}}}", f"T = {{{', '.join(g.terminales)}}}", f"S = {g.inicial}",
            f"{len(g.producciones)} producciones", *(["Variables renombradas: " + ", ".join(renombre)] if renombre else [])]]
        filas = [ft.Row([ft.Text("#", width=30, color=Paleta.TENUE), ft.Text("Paso de la construcción", width=260, color=Paleta.TENUE),
                         ft.Text("Transición", width=260, color=Paleta.TENUE), ft.Text("Qué hace", color=Paleta.TENUE)])]
        for p in c.pasos:
            t = p.transicion
            filas.append(ft.Row([
                ft.Container(self._chip(p), width=30),
                ft.Text(pantalla(p.origen), width=260, font_family=MONO, size=13, color=color_paso(p), weight=ft.FontWeight.W_600),
                ft.Text(pantalla(f"{t.origen} → {t.destino}: {t.etiqueta}"), width=260, font_family=MONO, size=13),
                ft.Text(pantalla(p.explicacion), size=13, expand=True)], vertical_alignment=ft.CrossAxisAlignment.CENTER))
        self.correspondencia.controls = filas

    # -- simulación -----------------------------------------------------------------------------
    def preparar(self) -> None:
        if self.ap is None:
            raise ErrorTC("Primero convierta la gramática.")
        w = self._texto()
        analisis = self.conversion.usada.analizar(w)
        if analisis.acepta:
            pasos = [ft.Text(pantalla(f"La gramática genera «{w or LAMBDA}». Derivación más a la izquierda:"), size=13,
                             color=Paleta.EXITO, weight=ft.FontWeight.W_600)]
            for k, (forma, prod) in enumerate(analisis.derivacion):
                pasos.append(ft.Text(pantalla(("   " if k == 0 else " ⇒ ") + forma + (f"      [{prod.texto}]" if prod else "")),
                                     font_family=MONO, size=13))
        else:
            pasos = [ft.Text(pantalla(f"La gramática no genera «{w or LAMBDA}»."), size=13, color=Paleta.ERROR,
                             weight=ft.FontWeight.W_600)]
        self.derivacion.controls = pasos
        self.ap.poda = self.conversion.poda if self.podar.value else None
        SimuladorPila.preparar(self)          # _pintar pone la derivación arriba de las configuraciones

    def _pintar(self) -> None:
        SimuladorPila._pintar(self)
        if self.derivacion.controls:
            self.configuraciones.controls = self.derivacion.controls + [
                c for c in self.configuraciones.controls if c not in self.derivacion.controls]

    def detalle_extra(self, cuadro) -> list[str]:
        if self.conversion is None or self.animacion is None or self.animacion.modo != RECORRIDO:
            return []
        lineas = []
        for t in cuadro.usadas:
            paso = self.conversion.paso_de(t)
            if paso is not None:
                lineas.append(f"Paso {paso.numero} de la construcción: {paso.origen}")
        return lineas

    # -- comparación ----------------------------------------------------------------------------
    def comparar(self) -> None:
        if self.conversion is None:
            raise ErrorTC("Primero convierta la gramática.")
        try:
            limite = int(self.limite.value or "20000")
        except ValueError:
            raise ErrorTC("El límite de configuraciones debe ser un número entero.") from None
        self.ap.poda = self.conversion.poda if self.podar.value else None
        self.comparacion = comparar(self.conversion.usada, self.ap, leer_cadenas(self.cadenas.value or ""), limite)
        self._mostrar_comparacion(self.comparacion, self.resultados)

    def _mostrar_comparacion(self, comp, destino: ft.Column) -> None:
        colores = {COINCIDE: Paleta.EXITO, DISCREPA: Paleta.ERROR}
        filas = [ft.Row([ft.Text(h, width=a, color=Paleta.TENUE, size=13) for h, a in
                         (("Cadena", 120), ("Gramática", 90), ("AP", 100), ("Config.", 70), ("Resultado", 130), ("Derivación", 400))])]
        for f in comp.filas:
            filas.append(ft.Row([
                ft.Text(pantalla(f.cadena or LAMBDA), width=120, font_family=MONO, size=13),
                ft.Text(f.gramatica, width=90, size=13), ft.Text(f.automata, width=100, size=13),
                ft.Text(str(f.configuraciones), width=70, size=13),
                ft.Text(f.estado, width=130, size=13, weight=ft.FontWeight.W_600, color=colores.get(f.estado, Paleta.INFO)),
                ft.Text(pantalla(f.derivacion or "—"), width=400, size=12, font_family=MONO, no_wrap=False)]))
        filas.append(ft.Text(pantalla(comp.conclusion()), size=13, weight=ft.FontWeight.W_600,
                             color=Paleta.ERROR if comp.discrepancias else Paleta.TEXTO))
        destino.controls = filas

    def guardar_reporte(self) -> None:
        if self.comparacion is None:
            self.comparar()
        md, csv = self.salida("comparacion-gic-ap.md"), self.salida("comparacion-gic-ap.csv")
        titulo = "Comparación gramática / autómata de pila"
        texto = self.comparacion.markdown(titulo).replace(
            f"# {titulo}\n", f"# {titulo}\n\nGramática:\n\n```text\n{self.conversion.usada.texto()}\n```\n", 1)
        md.write_text(texto, encoding="utf-8")
        csv.write_text(self.comparacion.csv(), encoding="utf-8")
        self.aviso.mostrar(f"Reporte guardado en {md} y {csv.name}.", "ok")

    # -- puntaje adicional: AP → GIC --------------------------------------------------------------
    def _criterio_del_archivo(self) -> None:
        """Un .jff no guarda el criterio: se propone pila vacía si el AP no tiene estados finales."""
        if self.aps.value:
            self.criterio_ap.selected = [criterio_de(AutomataPila.de_jff(Path(self.aps.value)).finales)]

    def convertir_ap(self, ruta: Path | None = None, criterio: str | None = None) -> None:
        if ruta is None:
            if not self.aps.value:
                raise ErrorTC("Elija un autómata de pila de la lista.")
            ruta, criterio = Path(self.aps.value), criterio or (self.criterio_ap.selected or [None])[0]
        ap = AutomataPila.de_jff(ruta, FINAL)
        ap.criterio = criterio or criterio_de(ap.finales)
        self.criterio_ap.selected = [ap.criterio]
        self.inversa = ap_a_gramatica(ap)
        inv = self.inversa
        controles = [ft.Text(pantalla(f"{ap.nombre}: aceptación por {CRITERIOS[ap.criterio]}."), weight=ft.FontWeight.W_600)]
        controles += [ft.Text(pantalla(p), size=13) for p in inv.pasos_normalizacion]
        controles.append(ft.Text(pantalla("Regla inicial: " + " | ".join(unir(p.derecha) for p in inv.iniciales).join(["S → ", ""])),
                                 font_family=MONO, size=13))
        for a in inv.aportaciones:
            t = a.transicion
            origen = f"de {a.original.etiqueta} ({a.original.origen} → {a.original.destino})" if a.original else "auxiliar"
            prods = [p for p in a.producciones]
            muestra = "; ".join(p.texto for p in prods[:4]) + (f"; … ({len(prods)} en total)" if len(prods) > 4 else "")
            controles.append(ft.Text(pantalla(f"{a.numero}. δ({t.origen}, {t.lee or LAMBDA}, {t.retira}) ∋ ({t.destino}, {t.apila or LAMBDA}) "
                                              f"[{origen}] aporta: {muestra}"), font_family=MONO, size=12))
        controles.append(ft.Text(pantalla(f"Producciones de la construcción: {len(inv.completa.producciones)}; "
                                          f"sin símbolos inútiles: {len(inv.gramatica.producciones)}; forma compacta (se sustituyen las "
                                          f"variables de una sola producción): {len(inv.compacta.producciones)}."), weight=ft.FontWeight.W_600))
        controles.append(ft.Text(pantalla(inv.compacta.texto()), font_family=MONO, size=13, selectable=True))
        comp = comparar(inv.compacta, ap, leer_cadenas(self.cadenas.value or ""))
        resultado = ft.Column(spacing=4)
        self._mostrar_comparacion(comp, resultado)
        controles += [ft.Text("Comparación con el AP de entrada (mismas cadenas):", size=13, color=Paleta.TENUE), resultado,
                      ft.OutlinedButton("Usar esta gramática arriba", icon=ft.Icons.ARROW_UPWARD,
                                        on_click=lambda e: self.ejecutar(self.usar_inversa))]
        self.salida_inversa.controls = controles

    def usar_inversa(self) -> None:
        g = self.inversa.compacta
        self.gramatica_txt.value = g.texto()
        self.inicial.value = g.inicial
        self.convertir()

    # -- capturas reproducibles (TC_DEMO) --------------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """gramatica=texto con \\n;archivo=ruta.jff;palabra=w;modo=recorrido|ramas;pasos=n|fin;comparar=si;ap=ruta;criterio=final|vacia"""
        if "archivo" in opciones:
            ruta = Path(opciones["archivo"])
            self.ejecutar(lambda: self.abrir_gramatica(ruta if ruta.is_absolute() else self.sesion.raiz / ruta))
        if "gramatica" in opciones:
            self.gramatica_txt.value = opciones["gramatica"].replace("\\n", "\n")
            self.ejecutar(self.convertir)
        if "cadenas" in opciones:
            self.cadenas.value = opciones["cadenas"].replace("\\n", "\n")
        if "podar" in opciones:
            self.podar.value = opciones["podar"] == "si"
        if "limite" in opciones:
            self.limite.value = opciones["limite"]
        if opciones.get("comparar") == "si":
            self.ejecutar(self.comparar)
        if "ap" in opciones:
            ruta = Path(opciones["ap"])
            self.ejecutar(lambda: self.convertir_ap(ruta if ruta.is_absolute() else self.sesion.raiz / ruta, opciones.get("criterio")))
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
