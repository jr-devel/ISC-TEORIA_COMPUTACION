"""Máquinas de Turing: definición, dibujo, simulación paso a paso, reporte por lotes y MTU (Práctica 8, Ejercicio 2)."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from nucleo.errores import ErrorTC
from nucleo.turing import ACEPTA, BLANCO, INCONCLUSO, MaquinaTuring, SimulacionMT, mostrar, procesar_lote
from nucleo.universal import CodificacionInvalida, codificar, decodificar, ejecutar
from nucleo.visual import Geometria, para_lienzo

from ..componentes import Veredicto, tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, Paleta, pantalla
from .base import Vista

# Ejemplo: palíndromos sobre {a, b} (borra los extremos y compara)
EJEMPLO = """q0, a > q1, B, R
q0, b > q4, B, R
q0, B > qf, B, R
q1, a > q1, a, R
q1, b > q1, b, R
q1, B > q2, B, L
q2, a > q3, B, L
q2, B > qf, B, R
q3, a > q3, a, L
q3, b > q3, b, L
q3, B > q0, B, R
q4, a > q4, a, R
q4, b > q4, b, R
q4, B > q5, B, L
q5, b > q3, B, L
q5, B > qf, B, R"""
CADENAS = "λ\na\nabba\naba\nab\nabb\nbaab"


def lista(texto: str) -> list[str]:
    return [s.strip() for s in (texto or "").replace(";", ",").split(",") if s.strip()]


class Turing(Vista):
    CLAVE = "turing"
    TITULO = "Máquinas de Turing"
    ICONO = ft.Icons.MEMORY
    DESCRIPCION = ("Defina o importe una máquina de Turing, véala dibujada, simúlela paso a paso con su cinta y sus descripciones "
                   "instantáneas, procese varias cadenas y use la máquina universal con su codificación.")
    PASOS = [
        "Escriba una transición por renglón: «q0, a > q1, X, R» (estado, símbolo leído > estado siguiente, símbolo escrito, "
        "movimiento L o R). B es el blanco. Con varias cintas: «q0, a|B > q0, a|a, R|R».",
        "Indique Σ, Γ (opcional: se completa con los símbolos de las transiciones), el blanco, el estado inicial y los de "
        "aceptación, y pulse «Aplicar». Se valida que Σ ⊆ Γ, que el blanco no esté en Σ y que no haya dos transiciones para el "
        "mismo estado y símbolo. También puede importar un .jff de JFLAP.",
        "Escriba una palabra y use ⏮ ◀ ▶ ⏭ o «Correr». Se ven el estado, la cinta con la cabeza, la operación (leído, escrito, "
        "movimiento) y las descripciones instantáneas. Si se llega al límite de pasos sin detenerse, el resultado es inconcluso.",
        "En «Varias cadenas», una por renglón (λ es la vacía): el reporte da el resultado, los pasos y la cinta final de cada una.",
        "En «Máquina universal», codifique la máquina con una entrada (⟨M, w⟩) o pegue una codificación, decodifíquela y "
        "ejecútela: el resultado debe coincidir con el de M corrida directamente.",
    ]

    def contenido(self) -> ft.Control:
        self.mt: MaquinaTuring | None = None
        self.sim: SimulacionMT | None = None
        self.reporte = None
        self.archivos = ft.Dropdown(label="Máquinas de Turing (.jff) en la biblioteca", width=420,
                                    on_select=lambda e: self.ejecutar(self.abrir_seleccion))
        self.transiciones = ft.TextField(label="Transiciones", value=EJEMPLO, multiline=True, min_lines=8, max_lines=16,
                                         width=420, text_style=ft.TextStyle(font_family=MONO, size=14))
        self.sigma = ft.TextField(label="Σ (entrada)", value="a, b", width=150)
        self.gamma = ft.TextField(label="Γ (cinta, opcional)", value="", width=170)
        self.blanco = ft.TextField(label="Blanco", value="B", width=90)
        self.inicial = ft.TextField(label="Estado inicial", value="q0", width=130)
        self.finales = ft.TextField(label="Aceptación", value="qf", width=130)
        self.tupla = ft.Column(spacing=2)
        self.tabla_delta = ft.Column(spacing=0)
        self.lienzo = Lienzo(1170, 480)
        self.titulo_dibujo = ft.Text("", weight=ft.FontWeight.W_600)

        self.palabra = ft.TextField(label="Palabra", value="abba", width=220, text_style=ft.TextStyle(font_family=MONO),
                                    on_submit=lambda e: self.ejecutar(self.preparar))
        self.limite = ft.TextField(label="Límite de pasos", value="1000", width=140)
        self.botones = {
            "inicio": ft.IconButton(ft.Icons.FIRST_PAGE, tooltip="Al inicio", on_click=lambda e: self.ejecutar(lambda: self.ir("inicio"))),
            "atras": ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Retroceder un paso", on_click=lambda e: self.ejecutar(lambda: self.ir("atras"))),
            "adelante": ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Avanzar un paso", on_click=lambda e: self.ejecutar(lambda: self.ir("adelante"))),
            "fin": ft.IconButton(ft.Icons.LAST_PAGE, tooltip="Correr hasta detenerse (o hasta el límite)", on_click=lambda e: self.ejecutar(lambda: self.ir("fin"))),
        }
        self.cintas_ui = ft.Column(spacing=8)
        self.detalle = ft.Column(spacing=4)
        self.ids = ft.Column(spacing=1, scroll=ft.ScrollMode.AUTO, height=220)
        self.veredicto = Veredicto()

        self.cadenas = ft.TextField(label="Cadenas (una por renglón; λ = vacía)", value=CADENAS, multiline=True, min_lines=5,
                                    max_lines=12, width=300, text_style=ft.TextStyle(font_family=MONO))
        self.resultados = ft.Column(spacing=4)

        self.entrada_mtu = ft.TextField(label="Entrada w", value="abba", width=200, text_style=ft.TextStyle(font_family=MONO))
        self.codigo = ft.TextField(label="⟨M, w⟩", multiline=True, min_lines=3, max_lines=8, expand=True,
                                   text_style=ft.TextStyle(font_family=MONO, size=12))
        self.salida_mtu = ft.Column(spacing=4)
        self._tabla_simbolos: list[str] | None = None
        self._correspondencia: list[str] = []

        definicion = tarjeta(ft.Row([
            ft.Column([self.archivos, self.transiciones], spacing=10),
            ft.Column([ft.Row([self.sigma, self.gamma, self.blanco], spacing=10, wrap=True),
                       ft.Row([self.inicial, self.finales], spacing=10),
                       ft.Row([ft.FilledButton("Aplicar", icon=ft.Icons.CHECK, on_click=lambda e: self.ejecutar(self.aplicar)),
                               ft.OutlinedButton("Guardar .jff", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.ejecutar(self.guardar)),
                               ft.TextButton("Recolocar", icon=ft.Icons.AUTO_FIX_HIGH, on_click=lambda e: self.ejecutar(self.dibujar))],
                              spacing=8, wrap=True),
                       self.tupla, self.tabla_delta], spacing=12, expand=True)],
            spacing=24, vertical_alignment=ft.CrossAxisAlignment.START), "Definición", ft.Icons.EDIT_NOTE)
        dibujo = tarjeta(ft.Column([self.titulo_dibujo, self.lienzo]), "Diagrama (arrastre los estados para reacomodarlos)",
                         ft.Icons.GESTURE)
        simulacion = tarjeta(ft.Column([
            ft.Row([self.palabra, self.limite,
                    ft.FilledButton("Preparar", icon=ft.Icons.PLAY_ARROW, on_click=lambda e: self.ejecutar(self.preparar)),
                    *self.botones.values()], wrap=True, spacing=8),
            self.cintas_ui, self.detalle,
            ft.Text("Descripciones instantáneas", size=13, color=Paleta.TENUE),
            ft.Container(self.ids, border=ft.Border.all(1, Paleta.BORDE), border_radius=8, padding=8),
            self.veredicto], spacing=12), "Simulación paso a paso", ft.Icons.SLOW_MOTION_VIDEO)
        lote = tarjeta(ft.Column([
            ft.Row([self.cadenas, ft.Column([
                ft.FilledButton("Procesar", icon=ft.Icons.PLAYLIST_PLAY, on_click=lambda e: self.ejecutar(self.procesar)),
                ft.OutlinedButton("Guardar reporte", icon=ft.Icons.SAVE_ALT, on_click=lambda e: self.ejecutar(self.guardar_reporte))],
                spacing=10)], vertical_alignment=ft.CrossAxisAlignment.START),
            self.resultados], spacing=12), "Varias cadenas", ft.Icons.FACT_CHECK)
        mtu = tarjeta(ft.Column([
            ft.Row([self.entrada_mtu,
                    ft.OutlinedButton("Codificar la máquina actual", icon=ft.Icons.QR_CODE, on_click=lambda e: self.ejecutar(self.codificar)),
                    ft.FilledButton("Decodificar y ejecutar", icon=ft.Icons.PLAY_CIRCLE, on_click=lambda e: self.ejecutar(self.ejecutar_mtu)),
                    ft.TextButton("Usar la máquina decodificada arriba", icon=ft.Icons.UPLOAD,
                                  on_click=lambda e: self.ejecutar(self.usar_decodificada))],
                   wrap=True, spacing=10),
            ft.Row([self.codigo]), self.salida_mtu], spacing=12),
            "Puntaje adicional: máquina universal", ft.Icons.ALL_INCLUSIVE)
        self._llenar_archivos()
        return ft.Column([definicion, dibujo, simulacion, lote, mtu], spacing=16)

    def al_mostrar(self) -> None:
        if self.mt is None:
            self.ejecutar(self.aplicar)

    # -- definición ------------------------------------------------------------------------
    def _jff(self) -> list[Path]:
        raiz = self.sesion.biblioteca
        if not raiz.is_dir():
            return []
        return sorted(p for p in raiz.rglob("*.jff") if "<type>turing</type>" in p.read_text(encoding="utf-8", errors="ignore"))

    def _llenar_archivos(self) -> None:
        self.archivos.options = [ft.dropdown.Option(str(p), p.stem) for p in self._jff()]

    def aplicar(self) -> None:
        blanco = (self.blanco.value or "B").strip() or "B"
        self.mt = MaquinaTuring.de_texto(self.transiciones.value or "", (self.inicial.value or "").strip(),
                                         lista(self.finales.value), lista(self.sigma.value) or None,
                                         [BLANCO if s in (blanco, BLANCO) else s for s in lista(self.gamma.value)],
                                         blanco, "definida")
        self._tabla_simbolos = None
        self.dibujar()

    def abrir_seleccion(self) -> None:
        if self.archivos.value:
            self.abrir(Path(self.archivos.value))

    def abrir(self, ruta: Path) -> None:
        mt = MaquinaTuring.de_jff(ruta)
        aviso = ""
        if mt.usa_s() and mt.cintas == 1:
            mt = mt.sin_movimiento_s()
            aviso = ("La máquina usa el movimiento S de JFLAP; se cambió cada S por un movimiento a la derecha y un estado "
                     "auxiliar (marcado con ') que regresa a la izquierda sin cambiar la cinta.")
        self._llenar_campos(mt)
        self._tabla_simbolos = None
        self.dibujar()
        if aviso:
            self.aviso.mostrar(aviso, "info")

    def _llenar_campos(self, mt: MaquinaTuring) -> None:
        self.mt = mt
        self.transiciones.value = mt.texto()
        self.sigma.value = ", ".join(mt.alfabeto)
        self.gamma.value = ", ".join(mostrar(s) for s in mt.alfabeto_cinta)
        self.blanco.value = "B"
        self.inicial.value = mt.inicial
        self.finales.value = ", ".join(mt.orden(mt.finales))

    def guardar(self) -> None:
        if self.mt is None:
            raise ErrorTC("Primero aplique una definición.")
        destino = self.salida(f"{self.mt.nombre or 'maquina-turing'}.jff")
        self.mt.posiciones = dict(self.lienzo.posiciones)
        self.mt.a_jff(destino)
        self.aviso.mostrar(f"Guardado en {destino}.", "ok")

    def _mostrar_definicion(self) -> None:
        mt = self.mt
        self.tupla.controls = [ft.Text(pantalla(f"{len(mt.estados)} estados · {len(mt.transiciones)} transiciones · "
                                                f"{mt.cintas} cinta(s)"), weight=ft.FontWeight.W_600)] + [
            ft.Text(pantalla(linea), font_family=MONO, size=13, selectable=True) for linea in mt.tupla()]
        if mt.cintas == 1:
            encabezado, filas = mt.tabla()
            fila = lambda celdas, negritas=False: ft.Row(  # noqa: E731
                [ft.Container(ft.Text(pantalla(c), font_family=MONO, size=12, weight=ft.FontWeight.BOLD if negritas else None),
                              width=110 if i else 70, padding=3) for i, c in enumerate(celdas)], spacing=0)
            self.tabla_delta.controls = [fila(encabezado, True)] + [fila(f) for f in filas]
        else:
            self.tabla_delta.controls = []

    # -- dibujo ----------------------------------------------------------------------------
    def dibujar(self) -> None:
        if self.mt is None:
            return
        mt = self.mt
        etiquetas = lambda p, q, lista_t: "\n".join(t.etiqueta for t in lista_t)  # noqa: E731
        renglones = max([sum(1 for t in mt.transiciones if t.origen == t.destino == q) for q in mt.estados] or [0])
        self.lienzo.cargar(para_lienzo(mt, self.lienzo.ancho, self.lienzo.alto, None),
                           lambda posiciones: Geometria.de(mt, posiciones, etiquetas), 60 + 16 * renglones)
        self.titulo_dibujo.value = pantalla(f"{mt.nombre}: cada transición dice «leído ; escrito, movimiento»")
        self._mostrar_definicion()
        self.reiniciar()

    # -- simulación ------------------------------------------------------------------------
    def _limite(self) -> int:
        try:
            n = int(self.limite.value or "1000")
        except ValueError:
            raise ErrorTC("El límite de pasos debe ser un número entero.") from None
        if n < 1:
            raise ErrorTC("El límite de pasos debe ser al menos 1.")
        return n

    def _texto(self) -> str:
        t = (self.palabra.value or "").strip()
        return "" if t in ("λ", "ε") else t

    def preparar(self) -> None:
        if self.mt is None:
            raise ErrorTC("Primero aplique una definición o importe una máquina.")
        self.sim = SimulacionMT(self.mt, self._texto(), self._limite())
        self._pintar()

    def ir(self, a_donde: str) -> None:
        if self.sim is None:
            self.preparar()
        s = self.sim
        if a_donde == "inicio":
            s.ir(0)
        elif a_donde == "atras":
            s.retroceder()
        elif a_donde == "adelante":
            if not s.al_final:
                s.avanzar()
        else:
            s.completar()
        self._pintar()

    def reiniciar(self) -> None:
        self.sim = None
        self.veredicto.ocultar()
        self.cintas_ui.controls, self.detalle.controls, self.ids.controls = [], [], []
        if self.lienzo.posiciones:
            self.lienzo.resaltar()

    def _cinta(self, cinta, cabeza: int, numero: int) -> ft.Control:
        a, b = cinta.rango
        if b < a:
            a = b = cabeza
        a, b = min(a, cabeza) - 2, max(b, cabeza) + 2
        if b - a > 40:                         # cinta larga: ventana alrededor de la cabeza
            a, b = max(a, cabeza - 20), min(b, cabeza + 20)
        celdas = []
        for i in range(a, b + 1):
            s = cinta.leer(i)
            cabeza_aqui = i == cabeza
            celdas.append(ft.Container(
                ft.Text(pantalla(s), font_family=MONO, size=16, weight=ft.FontWeight.BOLD,
                        color=Paleta.SUPERFICIE if cabeza_aqui else (Paleta.TENUE if s == BLANCO else Paleta.TEXTO)),
                width=30, height=34, alignment=ft.Alignment.CENTER, border_radius=5,
                bgcolor=Paleta.GUINDA if cabeza_aqui else Paleta.SUPERFICIE, border=ft.Border.all(1, Paleta.BORDE)))
        etiqueta = f"Cinta {numero}" if self.mt.cintas > 1 else "Cinta"
        return ft.Column([ft.Text(f"{etiqueta} (la cabeza es la celda guinda; posición {cabeza})", size=12, color=Paleta.TENUE),
                          ft.Row(celdas, spacing=3, scroll=ft.ScrollMode.AUTO)], spacing=4)

    def _pintar(self) -> None:
        s = self.sim
        c = s.actual
        t = s.usada
        self.lienzo.resaltar({c.estado}, {(t.origen, t.destino)} if t else set())
        self.cintas_ui.controls = [self._cinta(cinta, h, k + 1) for k, (cinta, h) in enumerate(zip(c.cintas, c.cabezas))]
        if t:
            operacion = (f"leyó {'|'.join(map(mostrar, t.lee))}, escribió {'|'.join(map(mostrar, t.escribe))} y movió "
                         f"{'|'.join(t.mueve)} ({t.origen} → {t.destino})")
        else:
            operacion = "configuración inicial"
        siguiente = self.mt.transicion(c)
        filas = [f"Paso {s.pasos} · estado {c.estado}", f"Operación realizada: {operacion}",
                 "Siguiente: " + (siguiente.etiqueta + f" ({siguiente.origen} → {siguiente.destino})" if siguiente
                                  else "ninguna transición: la máquina se detiene")]
        self.detalle.controls = [ft.Text(pantalla(f), font_family=MONO, size=14, selectable=True) for f in filas]
        dis = [ft.Text(pantalla(("   " if i == 0 else "⊢ ") + d), font_family=MONO, size=13, selectable=True,
                       weight=ft.FontWeight.BOLD if i == s.pasos else None)
               for i, d in enumerate(s.descripciones())][-60:]
        self.ids.controls = dis
        self.botones["inicio"].disabled = self.botones["atras"].disabled = s.pasos == 0
        self.botones["adelante"].disabled = self.botones["fin"].disabled = s.al_final
        v = s.veredicto()
        if v is None:
            self.veredicto.ocultar()
        elif v == INCONCLUSO:
            self.veredicto.mostrar(False, pantalla(f"Se alcanzó el límite de {s.limite} pasos sin que la máquina se detuviera: "
                                                   "el resultado es inconcluso (no es un rechazo)."), "Inconcluso")
        else:
            final = "de aceptación" if v == ACEPTA else "que no es de aceptación"
            self.veredicto.mostrar(v == ACEPTA, pantalla(f"«{s.palabra or 'λ'}»: se detuvo en {c.estado}, un estado {final}, "
                                                         f"después de {s.pasos} pasos. Cinta: {c.cintas[0].contenido or 'vacía'}."))

    # -- varias cadenas --------------------------------------------------------------------
    def procesar(self) -> None:
        if self.mt is None:
            raise ErrorTC("Primero aplique una definición.")
        cadenas = []
        for linea in (self.cadenas.value or "").splitlines():
            linea = linea.strip()
            if linea in ("λ", "ε"):
                cadenas.append("")
            elif linea:
                cadenas.append(linea)
        self.reporte = procesar_lote(self.mt, cadenas, self._limite())
        colores = {ACEPTA: Paleta.EXITO, INCONCLUSO: Paleta.INFO}
        filas = [ft.Row([ft.Text(h, width=a, size=13, color=Paleta.TENUE) for h, a in
                         (("Cadena", 160), ("Resultado", 110), ("Pasos", 70), ("Cinta final", 420))])]
        for f in self.reporte.filas:
            filas.append(ft.Row([
                ft.Text(pantalla(f.palabra or "λ"), width=160, font_family=MONO, size=13),
                ft.Text(f.resultado, width=110, size=13, weight=ft.FontWeight.W_600, color=colores.get(f.resultado, Paleta.ERROR)),
                ft.Text(str(f.pasos), width=70, size=13),
                ft.Text(pantalla(" / ".join(c or "vacía" for c in f.cintas)), width=420, font_family=MONO, size=13)]))
        r = self.reporte.resumen()
        filas.append(ft.Text(f"Aceptadas: {r[ACEPTA]} · rechazadas: {r['rechaza']} · inconclusas: {r[INCONCLUSO]} "
                             f"(límite de {self.reporte.limite} pasos).", size=13, weight=ft.FontWeight.W_600))
        self.resultados.controls = filas

    def guardar_reporte(self) -> None:
        if self.reporte is None:
            self.procesar()
        md, csv = self.salida("reporte-turing.md"), self.salida("reporte-turing.csv")
        md.write_text(self.reporte.markdown(), encoding="utf-8")
        csv.write_text(self.reporte.csv(), encoding="utf-8")
        self.aviso.mostrar(f"Reporte guardado en {md} y {csv.name}.", "ok")

    # -- máquina universal ------------------------------------------------------------------
    def codificar(self) -> None:
        if self.mt is None:
            raise ErrorTC("Primero aplique una definición.")
        c = codificar(self.mt)
        w = (self.entrada_mtu.value or "").strip()
        w = "" if w in ("λ", "ε") else w
        self.codigo.value = c.con_entrada(w)
        self._tabla_simbolos = c.tabla_simbolos()
        estados = ", ".join(f"{q} = q{k}" for q, k in c.estados.items())
        simbolos = ", ".join(f"{mostrar(s)} = X{k}" for s, k in c.simbolos.items())
        self._correspondencia = [f"Estados: {estados}", f"Símbolos: {simbolos}", "Movimientos: L = 0, R = 00",
                                 f"{len(c.transiciones)} transiciones; ⟨M⟩ tiene {len(c.codigo)} símbolos y ⟨M, w⟩ "
                                 f"{len(self.codigo.value)}."]
        self.salida_mtu.controls = self._lineas_correspondencia()

    def _lineas_correspondencia(self) -> list[ft.Control]:
        return [ft.Text(pantalla(t), size=13, font_family=MONO, selectable=True) for t in self._correspondencia]

    def ejecutar_mtu(self) -> None:
        codigo = (self.codigo.value or "").strip()
        try:
            original = self.mt if self._tabla_simbolos else None
            w = (self.entrada_mtu.value or "").strip()
            r = ejecutar(codigo, self._tabla_simbolos, self._limite(), original, "" if w in ("λ", "ε") else w)
        except CodificacionInvalida as e:
            marca = ""
            if e.posicion is not None:
                limpio = "".join(codigo.split())
                marca = f"…{limpio[max(0, e.posicion - 12):e.posicion]}[{limpio[e.posicion:e.posicion + 1]}]{limpio[e.posicion + 1:e.posicion + 12]}…"
            self.salida_mtu.controls = [ft.Text(pantalla(f"Codificación mal formada: {e}"), color=Paleta.ERROR, weight=ft.FontWeight.W_600),
                                        ft.Text(marca, font_family=MONO, size=13, color=Paleta.ERROR)]
            return
        m = r.maquina
        controles = self._lineas_correspondencia() if original else []
        controles += [ft.Text(pantalla(f"Máquina reconstruida: {len(m.estados)} estados, {len(m.transiciones)} transiciones; "
                                      f"entrada w = {r.entrada or 'λ'}."), weight=ft.FontWeight.W_600)]
        controles += [ft.Text(pantalla(t.texto), font_family=MONO, size=12) for t in m.transiciones[:40]]
        if len(m.transiciones) > 40:
            controles.append(ft.Text(f"… y {len(m.transiciones) - 40} más", size=12, color=Paleta.TENUE))
        u, d = r.universal, r.directa
        controles.append(ft.Text(pantalla(f"MTU: {u.resultado} en {u.pasos} pasos, cinta {u.cintas[0] or 'vacía'}."),
                                 weight=ft.FontWeight.W_600))
        controles.append(ft.Text(pantalla(f"M directamente: {d.resultado} en {d.pasos} pasos, cinta {d.cintas[0] or 'vacía'}."),
                                 weight=ft.FontWeight.W_600))
        controles.append(ft.Text("Coinciden." if r.coinciden else "NO coinciden.",
                                 color=Paleta.EXITO if r.coinciden else Paleta.ERROR, weight=ft.FontWeight.BOLD))
        self.salida_mtu.controls = controles

    def usar_decodificada(self) -> None:
        m, w = decodificar(self.codigo.value or "", self._tabla_simbolos)
        self._llenar_campos(m)
        self.palabra.value = w or "λ"
        self.dibujar()
        self.aviso.mostrar(f"Se cargó la máquina decodificada ({len(m.estados)} estados) con la entrada {w or 'λ'}.", "ok")

    # -- capturas reproducibles (TC_DEMO) ----------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """archivo=ruta;palabra=w;limite=n;pasos=n|fin;mover=q:x:y|…;lote=si;cadenas=…;mtu=w;codigo=…"""
        if "archivo" in opciones:
            ruta = Path(opciones["archivo"])
            self.ejecutar(lambda: self.abrir(ruta if ruta.is_absolute() else self.sesion.raiz / ruta))
        for movimiento in filter(None, opciones.get("mover", "").split("|")):
            q, x, y = movimiento.split(":")
            self.lienzo.mover(q, (float(x), float(y)))
        if "limite" in opciones:
            self.limite.value = opciones["limite"]
        if "cadenas" in opciones:
            self.cadenas.value = opciones["cadenas"].replace("\\n", "\n")
        if opciones.get("lote") == "si":
            self.ejecutar(self.procesar)
        if "mtu" in opciones:
            self.entrada_mtu.value = opciones["mtu"]
            self.ejecutar(self.codificar)
            if "codigo" in opciones:
                self.codigo.value = opciones["codigo"]
            self.ejecutar(self.ejecutar_mtu)
        if "palabra" in opciones:
            self.palabra.value = opciones["palabra"]
            self.ejecutar(self.preparar)
            pasos = opciones.get("pasos", "0")
            if pasos == "fin":
                self.ejecutar(lambda: self.ir("fin"))
            else:
                for _ in range(int(pasos)):
                    self.ejecutar(lambda: self.ir("adelante"))
