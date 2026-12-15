"""Máquina de Turing universal (Práctica 9, Ejercicio 3): ⟨M, w⟩, decodificación, la MTU de cuatro cintas paso a
paso y la comparación con M corrida directamente."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from nucleo.errores import ErrorTC
from nucleo.turing import ACEPTA, BLANCO, INCONCLUSO, MaquinaTuring, SimulacionMT, mostrar
from nucleo.universal import (MTU, CodificacionInvalida, cargar_mtu, codificar, decodificar, ejecutar, leer_m,
                              limpiar, simular_mtu)
from nucleo.visual import Geometria, para_lienzo

from ..componentes import Veredicto, tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, Paleta, pantalla
from .base import Vista

CINTAS = ("Cinta 1 · ⟨M, w⟩ (el programa)", "Cinta 2 · la cinta de M, codificada", "Cinta 3 · el estado de M",
          "Cinta 4 · auxiliar")
FASE_EXACTA = {
    "B1": "Escribe q1 en la cinta 3.",
    "C6": "No hay regla para el estado y el símbolo actuales: M se detiene sin aceptar.",
    "C7": "Regresa la cabeza de la cinta 3 para buscar una regla.",
    "C8": "Regresa la cabeza de la cinta 3 para buscar una regla.",
    "C9": "Regresa la cabeza de la cinta 3 para buscar una regla.",
    "S1": "Lee el tercer carácter del movimiento: 000 es S (la cabeza de M se queda en su lugar).",
    "ACEPTA": "M entró a su estado de aceptación: la MTU acepta.",
}
FASE_POR_LETRA = {
    "A": "Preparación: busca 111 y copia w a la cinta 2 (si w = λ, escribe un blanco).",
    "K": "¿La cinta 3 dice 00 (q2)? Si es así, M aceptó.",
    "C": "Busca una regla cuyo estado de origen sea el de la cinta 3.",
    "D": "Compara el símbolo que lee la regla con el que está bajo la cabeza de M.",
    "F": "Escribe el símbolo nuevo en la cinta 2 (se apoya en la cinta 4).",
    "G": "Escribe el estado destino en la cinta 3.",
    "M": "Mueve la cabeza de M (0 = L, 00 = R, 000 = S).",
    "R": "M llegó al final de su cinta: se agrega un blanco (1 000).",
    "L": "M llegó al principio de su cinta: se agrega un blanco (000 1).",
}


def fase(estado: str) -> str:
    return FASE_EXACTA.get(estado) or FASE_POR_LETRA.get(estado[:1], "")


class Universal(Vista):
    CLAVE = "universal"
    TITULO = "Máquina universal"
    ICONO = ft.Icons.ALL_INCLUSIVE
    DESCRIPCION = ("Codifique una máquina de Turing con su entrada como ⟨M, w⟩, decodifíquela y ejecútela en la MTU de "
                   "cuatro cintas (la de Copstein y Melo, corregida); el resultado se compara con M corrida directamente.")
    PASOS = [
        "Elija uno de los 18 ejemplos del Ejercicio 2, traiga la máquina de la sección «Máquinas de Turing» y codifíquela "
        "con una entrada, o pegue una cadena ⟨M, w⟩ de ceros y unos.",
        "«Decodificar» reconstruye M: muestra su tabla de transiciones y su diagrama. Si la cadena está mal formada, el "
        "mensaje dice qué falla y marca el carácter.",
        "«Preparar» pone ⟨M, w⟩ en la cinta 1 de la MTU. Avance con ◀ ▶, por pasos de M o hasta el final: se ven el estado "
        "de la MTU, sus cuatro cintas con las cabezas y lo que la MTU sabe de M (su estado y su cinta).",
        "«Comparar» corre la MTU hasta que se detiene (o hasta el límite: inconcluso) y M directamente con el simulador de "
        "la Práctica 8; el veredicto y la cinta final deben coincidir.",
    ]

    def contenido(self) -> ft.Control:
        self.m: MaquinaTuring | None = None
        self.w = ""
        self.nombres: dict[int, str] | None = None
        self.original: MaquinaTuring | None = None
        self.mtu: MaquinaTuring | None = None
        self.sim: SimulacionMT | None = None
        self.ejemplos = ft.Dropdown(label="Ejemplos del Ejercicio 2", width=430,
                                    on_select=lambda e: self.ejecutar(self.usar_ejemplo))
        self.entrada = ft.TextField(label="w", value="", width=180, text_style=ft.TextStyle(font_family=MONO))
        self.codigo = ft.TextField(label="⟨M, w⟩", multiline=True, min_lines=3, max_lines=8, expand=True,
                                   text_style=ft.TextStyle(font_family=MONO, size=12))
        self.error = ft.Column(spacing=2)
        self.tabla = ft.Column(spacing=0)
        self.tupla = ft.Column(spacing=2)
        self.lienzo = Lienzo(1170, 440)
        self.archivo_mtu = ft.Dropdown(label="MTU (.jff de cuatro cintas)", width=430)
        self.limite_mtu = ft.TextField(label="Límite de pasos de la MTU", value="2000000", width=200)
        self.limite_m = ft.TextField(label="Límite de pasos de M", value="10000", width=170)
        self.botones = {
            "inicio": ft.IconButton(ft.Icons.FIRST_PAGE, tooltip="Al inicio", on_click=lambda e: self.ejecutar(lambda: self.ir("inicio"))),
            "atras": ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Retroceder un paso", on_click=lambda e: self.ejecutar(lambda: self.ir("atras"))),
            "adelante": ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Avanzar un paso", on_click=lambda e: self.ejecutar(lambda: self.ir("adelante"))),
            "m": ft.TextButton("Siguiente paso de M", icon=ft.Icons.SKIP_NEXT, on_click=lambda e: self.ejecutar(lambda: self.ir("m"))),
            "fin": ft.IconButton(ft.Icons.LAST_PAGE, tooltip="Hasta que se detenga (o hasta el límite)", on_click=lambda e: self.ejecutar(lambda: self.ir("fin"))),
        }
        self.estado_mtu = ft.Column(spacing=4)
        self.cintas_ui = ft.Column(spacing=8)
        self.veredicto = Veredicto()
        self.comparacion = ft.Column(spacing=4)

        fuente = tarjeta(ft.Column([
            ft.Row([self.ejemplos,
                    ft.OutlinedButton("Traer la de «Máquinas de Turing»", icon=ft.Icons.DOWNLOAD,
                                      on_click=lambda e: self.ejecutar(self.traer)),
                    self.entrada,
                    ft.OutlinedButton("Codificar", icon=ft.Icons.QR_CODE, on_click=lambda e: self.ejecutar(self.codificar))],
                   wrap=True, spacing=10),
            ft.Row([self.codigo]),
            ft.Row([ft.FilledButton("Decodificar", icon=ft.Icons.TRANSFORM, on_click=lambda e: self.ejecutar(self.decodificar))]),
            self.error], spacing=12), "1. La cadena ⟨M, w⟩", ft.Icons.QR_CODE_2)
        maquina = tarjeta(ft.Column([self.tupla, self.tabla, self.lienzo], spacing=10),
                          "2. M reconstruida (el estado resaltado es el de la cinta 3)", ft.Icons.GESTURE)
        simulacion = tarjeta(ft.Column([
            ft.Row([self.archivo_mtu, self.limite_mtu,
                    ft.FilledButton("Preparar", icon=ft.Icons.PLAY_ARROW, on_click=lambda e: self.ejecutar(self.preparar)),
                    *self.botones.values()], wrap=True, spacing=8),
            self.estado_mtu, self.cintas_ui, self.veredicto], spacing=12),
            "3. La MTU paso a paso", ft.Icons.SLOW_MOTION_VIDEO)
        comparar = tarjeta(ft.Column([
            ft.Row([self.limite_m, ft.FilledButton("Comparar", icon=ft.Icons.COMPARE_ARROWS,
                                                   on_click=lambda e: self.ejecutar(self.comparar))], spacing=10),
            self.comparacion], spacing=12), "4. MTU contra M directa", ft.Icons.FACT_CHECK)
        self._llenar()
        return ft.Column([fuente, maquina, simulacion, comparar], spacing=16)

    # -- fuentes ---------------------------------------------------------------------------
    def _codificaciones(self) -> list[tuple[str, str, str, str]]:
        ruta = self.sesion.biblioteca / "practica9" / "codificaciones.txt"
        if not ruta.exists():
            return []
        filas = []
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if linea and not linea.startswith("#"):
                clave, w, esperado, codigo = linea.split("\t")
                filas.append((clave, "" if w == "λ" else w, esperado, codigo))
        return filas

    def _llenar(self) -> None:
        self.ejemplos.options = [ft.dropdown.Option(f"{c}\t{w}", f"{c}: {w or 'λ'} (se espera: {e})")
                                 for c, w, e, _ in self._codificaciones()]
        raiz = self.sesion.biblioteca
        mtus = []
        if raiz.is_dir():
            for p in sorted(raiz.rglob("*.jff")):
                texto = p.read_text(encoding="utf-8", errors="ignore")
                if "<type>turing</type>" in texto and "<tapes>4</tapes>" in texto and "<block" not in texto:
                    mtus.append(p)
        self.archivo_mtu.options = [ft.dropdown.Option(str(p), p.stem) for p in mtus]
        if MTU.exists():
            self.archivo_mtu.value = str(MTU)

    def usar_ejemplo(self) -> None:
        clave, w = (self.ejemplos.value or "\t").split("\t")
        for c, ww, _, codigo in self._codificaciones():
            if c == clave and ww == w:
                ruta = self.sesion.biblioteca / "practica9" / "maquinas" / f"{clave}.jff"
                original = MaquinaTuring.de_jff(ruta) if ruta.exists() else None
                self.original = original
                self.nombres = codificar(original).nombres() if original else None
                self.entrada.value = w
                self.codigo.value = codigo
                self.decodificar()
                return

    def traer(self) -> None:
        mt = getattr(self.sesion, "maquina_turing", None)
        if mt is None:
            raise ErrorTC("Primero defina o importe una máquina en la sección «Máquinas de Turing».")
        self.original = mt
        self.aviso.mostrar(f"Se trajo {mt.nombre or 'la máquina'} ({len(mt.estados)} estados). Escriba w y pulse «Codificar».", "info")

    def codificar(self) -> None:
        if self.original is None:
            raise ErrorTC("Primero traiga una máquina de «Máquinas de Turing» o elija un ejemplo.")
        w = (self.entrada.value or "").strip()
        w = "" if w in ("λ", "ε") else w
        c = codificar(self.original)
        self.nombres = c.nombres()
        self.codigo.value = c.con_entrada(w)
        self.decodificar()

    # -- decodificación --------------------------------------------------------------------
    def decodificar(self) -> None:
        codigo = self.codigo.value or ""
        self.error.controls = []
        try:
            self.m, self.w = decodificar(codigo, self.nombres)
        except CodificacionInvalida as e:
            self.m = None
            limpio = limpiar(codigo)
            controles = [ft.Text(pantalla(f"Codificación mal formada: {e}"), color=Paleta.ERROR, weight=ft.FontWeight.W_600)]
            if e.posicion is not None:
                a = max(0, e.posicion - 20)
                controles.append(ft.Text(f"{'…' if a else ''}{limpio[a:e.posicion]}[{limpio[e.posicion:e.posicion + 1]}]"
                                         f"{limpio[e.posicion + 1:e.posicion + 20]}…", font_family=MONO, size=13, color=Paleta.ERROR))
            self.error.controls = controles
            self.tabla.controls, self.tupla.controls = [], []
            self.sim = None
            return
        m = self.m
        self.tupla.controls = [ft.Text(pantalla(f"{len(m.estados)} estados · {len(m.transiciones)} reglas · entrada w = "
                                                f"{self.w or 'λ'} · ⟨M, w⟩ tiene {len(limpiar(codigo))} símbolos"),
                                       weight=ft.FontWeight.W_600)] + [
            ft.Text(pantalla(linea), font_family=MONO, size=13) for linea in m.tupla()]
        encabezado, filas = m.tabla()
        fila = lambda celdas, negritas=False: ft.Row(  # noqa: E731
            [ft.Container(ft.Text(pantalla(c), font_family=MONO, size=12, weight=ft.FontWeight.BOLD if negritas else None),
                          width=110 if i else 70, padding=3) for i, c in enumerate(celdas)], spacing=0)
        self.tabla.controls = [fila(encabezado, True)] + [fila(f) for f in filas]
        etiquetas = lambda p, q, lista_t: "\n".join(t.etiqueta for t in lista_t)  # noqa: E731
        renglones = max([sum(1 for t in m.transiciones if t.origen == t.destino == q) for q in m.estados] or [0])
        self.lienzo.cargar(para_lienzo(m, self.lienzo.ancho, self.lienzo.alto, None),
                           lambda posiciones: Geometria.de(m, posiciones, etiquetas), 60 + 16 * renglones)
        self.sim = None
        self.cintas_ui.controls, self.estado_mtu.controls = [], []
        self.veredicto.ocultar()

    # -- MTU -----------------------------------------------------------------------------------
    def _entero(self, campo: ft.TextField, nombre: str) -> int:
        try:
            n = int((campo.value or "").replace(" ", "").replace(",", ""))
        except ValueError:
            raise ErrorTC(f"El {nombre} debe ser un número entero.") from None
        if n < 1:
            raise ErrorTC(f"El {nombre} debe ser al menos 1.")
        return n

    def _cargar_mtu(self) -> MaquinaTuring:
        ruta = Path(self.archivo_mtu.value) if self.archivo_mtu.value else MTU
        if self.mtu is None or getattr(self.mtu, "_ruta", None) != ruta:
            self.mtu = cargar_mtu(ruta)
            self.mtu._ruta = ruta
        return self.mtu

    def preparar(self) -> None:
        if self.m is None:
            self.decodificar()
            if self.m is None:
                raise ErrorTC("La cadena ⟨M, w⟩ no es válida; corríjala antes de ejecutar la MTU.")
        self.sim = simular_mtu(self._cargar_mtu(), self.codigo.value, self._entero(self.limite_mtu, "límite de pasos de la MTU"),
                               guardar=True)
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
        elif a_donde == "m":                 # hasta que termine el paso de M en curso (la MTU vuelve a C9)
            movio = False
            while not s.al_final:
                s.avanzar()
                if s.actual.estado == "M6":
                    movio = True
                if movio and s.actual.estado == "C9":
                    break
        else:
            s.completar()
        self._pintar()

    def _cinta(self, cinta, cabeza: int, titulo: str) -> ft.Control:
        a, b = cinta.rango
        if b < a:
            a = b = cabeza
        a, b = min(a, cabeza) - 2, max(b, cabeza) + 2
        if b - a > 60:                        # una ventana de 60 celdas alrededor de la cabeza
            a = max(a, cabeza - 30)
            b = min(b, a + 60)
            a = max(min(a, b - 60), min(cinta.rango[0], cabeza) - 2)
        celdas = []
        for i in range(a, b + 1):
            s = cinta.leer(i)
            aqui = i == cabeza
            celdas.append(ft.Container(
                ft.Text(pantalla(s), font_family=MONO, size=13, weight=ft.FontWeight.BOLD,
                        color=Paleta.SUPERFICIE if aqui else (Paleta.TENUE if s == BLANCO else Paleta.TEXTO)),
                width=22, height=28, alignment=ft.Alignment.CENTER, border_radius=4,
                bgcolor=Paleta.GUINDA if aqui else Paleta.SUPERFICIE, border=ft.Border.all(1, Paleta.BORDE)))
        return ft.Column([ft.Text(f"{titulo} (cabeza en la posición {cabeza})", size=12, color=Paleta.TENUE),
                          ft.Row(celdas, spacing=2, scroll=ft.ScrollMode.AUTO)], spacing=3)

    def _pintar(self) -> None:
        s = self.sim
        c = s.actual
        em = leer_m(c, self.nombres)
        self.estado_mtu.controls = [ft.Text(pantalla(t), font_family=MONO, size=14, selectable=True) for t in [
            f"Paso {s.pasos} de la MTU · estado {c.estado}",
            f"Fase: {fase(c.estado) or '—'}",
            "Lo que la MTU sabe de M: " + (em.di() if em.cabeza is not None else
                                           f"estado {em.estado}, cinta {''.join(em.cinta).strip(BLANCO) or 'vacía'} "
                                           "(a mitad de un paso de M)")]]
        self.cintas_ui.controls = [self._cinta(cinta, h, t) for cinta, h, t in zip(c.cintas, c.cabezas, CINTAS)]
        if self.m is not None and em.estado in self.m.estados:
            self.lienzo.resaltar({em.estado})
        for clave in ("inicio", "atras"):
            self.botones[clave].disabled = s.pasos == 0
        for clave in ("adelante", "m", "fin"):
            self.botones[clave].disabled = s.al_final
        v = s.veredicto()
        if v is None:
            self.veredicto.ocultar()
        elif v == INCONCLUSO:
            self.veredicto.mostrar(False, pantalla(f"Se alcanzó el límite de {s.limite} pasos sin que la MTU se detuviera: "
                                                   "inconcluso (no es un rechazo)."), "Inconcluso")
        else:
            cinta = "".join(em.cinta).strip(BLANCO) or "vacía"
            detalle = ("La MTU llegó a ACEPTA: M entró a q2, su estado de aceptación." if v == ACEPTA else
                       f"La MTU se detuvo en {c.estado}: M se detuvo en {em.estado} sin aceptar.")
            self.veredicto.mostrar(v == ACEPTA, pantalla(f"{detalle} {s.pasos} pasos de la MTU. Cinta de M: {cinta}."))

    # -- comparación -------------------------------------------------------------------------
    def comparar(self) -> None:
        if self.m is None:
            self.decodificar()
            if self.m is None:
                raise ErrorTC("La cadena ⟨M, w⟩ no es válida.")
        r = ejecutar(self.codigo.value, self._cargar_mtu(), self.nombres,
                     self._entero(self.limite_mtu, "límite de pasos de la MTU"), self._entero(self.limite_m, "límite de pasos de M"))
        u, d = r.universal, r.directa
        fila = lambda a, b, cc: ft.Row([ft.Text(a, width=210, size=13, color=Paleta.TENUE),  # noqa: E731
                                        ft.Text(pantalla(b), width=230, size=13, font_family=MONO),
                                        ft.Text(pantalla(cc), width=230, size=13, font_family=MONO)])
        self.comparacion.controls = [
            fila("", "MTU sobre ⟨M, w⟩", "M directa sobre w"),
            fila("Resultado", u.resultado, d.resultado),
            fila("Pasos", f"{u.pasos:,}".replace(",", " "), f"{d.pasos}"),
            fila("Estado final", u.final.estado, d.final.estado),
            fila("Cinta de M al final", r.cinta_universal or "vacía", d.cintas[0] or "vacía"),
            ft.Text("Coinciden: el mismo resultado y la misma cinta." if r.coinciden else "NO coinciden.",
                    color=Paleta.EXITO if r.coinciden else Paleta.ERROR, weight=ft.FontWeight.BOLD)]
        if u.resultado == INCONCLUSO or d.resultado == INCONCLUSO:
            self.comparacion.controls.append(ft.Text(
                "Un resultado inconcluso no dice si M acepta: con un límite mayor podría detenerse.", size=12, color=Paleta.TENUE))

    # -- capturas reproducibles (TC_DEMO) ----------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """ejemplo=clave:w; codigo=…; mover=q:x:y|…; limite=n; pasos=n|fin; pasos_m=n; comparar=si"""
        if "limite" in opciones:
            self.limite_mtu.value = opciones["limite"]
        if "ejemplo" in opciones:
            clave, _, w = opciones["ejemplo"].partition(":")
            self.ejemplos.value = f"{clave}\t{w}"
            self.ejecutar(self.usar_ejemplo)
        if "codigo" in opciones:
            self.codigo.value = opciones["codigo"]
            self.nombres = None
            self.ejecutar(self.decodificar)
        for movimiento in filter(None, opciones.get("mover", "").split("|")):
            q, x, y = movimiento.split(":")
            self.lienzo.mover(q, (float(x), float(y)))
        if "pasos" in opciones or "pasos_m" in opciones:
            self.ejecutar(self.preparar)
            if opciones.get("pasos") == "fin":
                self.ejecutar(lambda: self.ir("fin"))
            else:
                for _ in range(int(opciones.get("pasos_m", "0"))):
                    self.ejecutar(lambda: self.ir("m"))
                for _ in range(int(opciones.get("pasos", "0"))):
                    self.ejecutar(lambda: self.ir("adelante"))
        if opciones.get("comparar") == "si":
            self.ejecutar(self.comparar)
