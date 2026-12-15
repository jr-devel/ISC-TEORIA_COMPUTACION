"""Modelado de problemas (Práctica 10, Ejercicio 2): cada problema como lenguaje, su decisión y su modelo."""

from __future__ import annotations

import re
from math import gcd

import flet as ft

from nucleo.errores import ErrorTC
from nucleo.problemas import (TERMINAL, HobbitsOgros, Hanoi, Jarrones, Mochila, Rompecabezas, hanoi, hanoi_cadena,
                              hanoi_gramatica, hanoi_gramatica_texto, inversiones, tablero)
from nucleo.visual import Geometria, para_lienzo

from ..componentes import Veredicto, tarjeta
from ..lienzo import Lienzo
from ..tema import MONO, Paleta, pantalla
from .base import Vista

PROBLEMAS = {
    "jarrones": dict(
        nombre="Jarrones", ejemplo="4 3 2 a",
        formato="capacidad de A, capacidad de B, litros por medir y jarrón (a, b o *)",
        lenguaje="JARRONES = { ⟨a, b, c, j⟩ : con jarrones de a y b litros se pueden dejar c litros en el jarrón j }",
        modelo="Gráfica de estados (x, y) = litros en cada jarrón; es un AFD cuyo alfabeto son las seis acciones "
               "(A, B llenar; a, b vaciar; > pasar de A a B; < de B a A) y cuyos estados finales son las metas. "
               "Bézout decide sin buscar: c es alcanzable si cabe en el jarrón y es múltiplo de mcd(a, b) (el ideal "
               "aℤ + bℤ del anillo ℤ)."),
    "hobbits": dict(
        nombre="Hobbits y ogros", ejemplo="3 2",
        formato="número de hobbits (= número de ogros) y capacidad de la barca",
        lenguaje="HO = { ⟨n, c⟩ : n hobbits y n ogros pueden cruzar con una barca de capacidad c sin que en una "
                 "orilla los ogros superen a los hobbits }",
        modelo="Gráfica de estados (h, o, lado): hobbits y ogros en la orilla izquierda y el lado de la barca. Como "
               "AFD, el alfabeto es la carga de la barca (h, o, H = dos hobbits, O = dos ogros, x = uno de cada); el "
               "sentido lo da el estado."),
    "ocho": dict(
        nombre="Rompecabezas de 8 piezas", ejemplo="867 254 301",
        formato="las nueve casillas por renglones; 0 o _ es el hueco",
        lenguaje="OCHO = { ⟨t⟩ : desde el tablero t se llega al tablero ordenado 123 456 78_ }",
        modelo="Gráfica de 9! tableros, y el grupo simétrico: cada movimiento intercambia el hueco con una ficha "
               "(una transposición). Sólo son alcanzables los tableros de permutación par: 9!/2 = 181 440. La "
               "paridad decide la instancia; la búsqueda en anchura da la solución más corta."),
    "mochila": dict(
        nombre="Mochila (decisión)", ejemplo="2 3 4 5 / 3 4 5 6 / 5 / 7",
        formato="pesos / valores / capacidad W / cota V",
        lenguaje="MOCHILA = { ⟨p, v, W, V⟩ : hay un subconjunto S con Σ pᵢ ≤ W y Σ vᵢ ≥ V }",
        modelo="Máquina de Turing que prueba los 2ⁿ subconjuntos (siempre se detiene) o, con no determinismo, adivina "
               "S y lo verifica en tiempo polinomial: MOCHILA está en NP (y es NP-completo). La programación "
               "dinámica usa n·W celdas: es pseudopolinomial, porque W se escribe con log W dígitos."),
    "hanoi": dict(
        nombre="Torres de Hanói", ejemplo="3",
        formato="número de discos n",
        lenguaje="HANÓI = { ⟨n, s⟩ : s es una sucesión de movimientos legales que pasa n discos de A a C }",
        modelo="Gramática: [Hk XY] → [Hk−1 XZ] m_XY [Hk−1 ZY] y [H1 XY] → m_XY genera exactamente la solución de "
               "2ⁿ − 1 movimientos (terminales a = A→B, b = A→C, c = B→A, d = B→C, e = C→A, f = C→B). La gráfica de "
               "configuraciones tiene 3ⁿ vértices."),
}


MAXIMO_DIBUJO = 20


def numeros(texto: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", texto)]


class Problemas(Vista):
    CLAVE = "problemas"
    TITULO = "Modelado de problemas"
    ICONO = ft.Icons.EXTENSION
    DESCRIPCION = ("Jarrones, hobbits y ogros, rompecabezas de 8, mochila y Hanói como lenguajes: cada instancia se "
                   "decide con un algoritmo que siempre se detiene y se muestra su modelo (gráfica, AFD, grupo o "
                   "gramática).")
    PASOS = [
        "Elija un problema; el campo «Instancia» trae un ejemplo y dice el formato.",
        "«Decidir» contesta sí o no y explica por qué: con un criterio (Bézout, paridad), con búsqueda en anchura o "
        "con programación dinámica. Si la respuesta es sí, muestra una solución más corta.",
        "En los problemas con pocos estados se dibuja la gráfica (el AFD de acciones); con ◀ ▶ se recorre la solución "
        "y se resalta el estado actual.",
    ]

    def contenido(self) -> ft.Control:
        self.clave = "jarrones"
        self.solucion = None
        self.indice = 0
        self.problema = None
        self.selector = ft.Dropdown(label="Problema", width=300, value="jarrones",
                                    options=[ft.dropdown.Option(k, d["nombre"]) for k, d in PROBLEMAS.items()],
                                    on_select=lambda e: self.ejecutar(lambda: self.elegir(e.control.value)))
        self.instancia = ft.TextField(label="Instancia", value=PROBLEMAS["jarrones"]["ejemplo"], width=320,
                                      text_style=ft.TextStyle(font_family=MONO),
                                      on_submit=lambda e: self.ejecutar(self.decidir))
        self.formato = ft.Text("", size=12, color=Paleta.TENUE)
        self.lenguaje = ft.Text("", size=13, font_family=MONO, selectable=True)
        self.modelo = ft.Text("", size=13, selectable=True)
        self.veredicto = Veredicto()
        self.datos = ft.Column(spacing=4)
        self.pasos = ft.Column(spacing=1, scroll=ft.ScrollMode.AUTO, height=260)
        self.marco_pasos = ft.Container(self.pasos, border=ft.Border.all(1, Paleta.BORDE), border_radius=8, padding=8,
                                        visible=False)
        self.actual = ft.Column(spacing=2)
        self.lienzo = Lienzo(1170, 520)
        self.nota_lienzo = ft.Text("", size=12, color=Paleta.TENUE)
        self.botones = {
            "inicio": ft.IconButton(ft.Icons.FIRST_PAGE, tooltip="Estado inicial", on_click=lambda e: self.ejecutar(lambda: self.ir(0))),
            "atras": ft.IconButton(ft.Icons.CHEVRON_LEFT, tooltip="Paso anterior", on_click=lambda e: self.ejecutar(lambda: self.ir(self.indice - 1))),
            "adelante": ft.IconButton(ft.Icons.CHEVRON_RIGHT, tooltip="Paso siguiente", on_click=lambda e: self.ejecutar(lambda: self.ir(self.indice + 1))),
            "fin": ft.IconButton(ft.Icons.LAST_PAGE, tooltip="Meta", on_click=lambda e: self.ejecutar(lambda: self.ir(10 ** 9))),
        }
        definicion = tarjeta(ft.Column([
            ft.Row([self.selector, self.instancia,
                    ft.FilledButton("Decidir", icon=ft.Icons.RULE, on_click=lambda e: self.ejecutar(self.decidir))],
                   spacing=10, wrap=True),
            self.formato,
            ft.Text("Como lenguaje", size=13, color=Paleta.TENUE), self.lenguaje,
            ft.Text("Modelo", size=13, color=Paleta.TENUE), self.modelo], spacing=8), "Problema e instancia",
            ft.Icons.EDIT_NOTE)
        resultado = tarjeta(ft.Column([self.veredicto, self.datos,
                                       ft.Row([*self.botones.values()], spacing=4), self.actual,
                                       self.marco_pasos], spacing=10), "Decisión y solución", ft.Icons.FACT_CHECK)
        grafica = tarjeta(ft.Column([self.nota_lienzo, self.lienzo]), "Gráfica de estados (AFD de acciones)",
                          ft.Icons.HUB)
        self.elegir("jarrones")
        return ft.Column([definicion, resultado, grafica], spacing=16)

    # -- elección -----------------------------------------------------------------------------
    def elegir(self, clave: str) -> None:
        if clave not in PROBLEMAS:
            raise ErrorTC(f"Problema desconocido: {clave}.")
        d = PROBLEMAS[clave]
        self.clave = clave
        self.selector.value = clave
        self.instancia.value = d["ejemplo"]
        self.formato.value = pantalla(f"Formato: {d['formato']}.")
        self.lenguaje.value = pantalla(d["lenguaje"])
        self.modelo.value = pantalla(d["modelo"])
        self._limpiar()

    def _limpiar(self) -> None:
        self.solucion, self.problema, self.indice = None, None, 0
        self.veredicto.ocultar()
        self.datos.controls, self.pasos.controls, self.actual.controls = [], [], []
        self.marco_pasos.visible = False
        self.nota_lienzo.value = ""
        self.lienzo.cargar(None, None)

    # -- decisión ------------------------------------------------------------------------------
    def crear(self):
        texto = self.instancia.value or ""
        n = numeros(texto)
        if self.clave == "jarrones":
            if len(n) < 3:
                raise ErrorTC("Escriba las dos capacidades y los litros por medir, por ejemplo «4 3 2 a».")
            letra = re.findall(r"[ab*]\s*$", texto.strip())
            en = {"a": "a", "b": "b", "*": None}[letra[0].strip()] if letra else "a"
            return Jarrones(n[0], n[1], n[2], en)
        if self.clave == "hobbits":
            if len(n) != 2:
                raise ErrorTC("Escriba el número de hobbits y la capacidad de la barca, por ejemplo «3 2».")
            if n[0] > 30 or n[1] > 10:
                raise ErrorTC("Use a lo más 30 hobbits y capacidad 10 (la gráfica crece como n²).")
            return HobbitsOgros(n[0], n[1])
        if self.clave == "ocho":
            return Rompecabezas.de_texto(texto)
        if self.clave == "mochila":
            partes = [numeros(p) for p in texto.split("/")]
            if len(partes) != 4 or len(partes[2]) != 1 or len(partes[3]) != 1:
                raise ErrorTC("Use «pesos / valores / W / V», por ejemplo «2 3 4 5 / 3 4 5 6 / 5 / 7».")
            if len(partes[0]) > 20 or partes[2][0] > 100000:
                raise ErrorTC("Use a lo más 20 objetos y W ≤ 100 000.")
            return Mochila(partes[0], partes[1], partes[2][0], partes[3][0])
        if len(n) != 1 or not 1 <= n[0] <= 8:
            raise ErrorTC("Escriba el número de discos, de 1 a 8.")
        return Hanoi(n[0])

    def decidir(self) -> None:
        self._limpiar()
        p = self.problema = self.crear()
        fila = lambda a, b: ft.Row([ft.Text(a, width=230, size=13, color=Paleta.TENUE),  # noqa: E731
                                    ft.Text(pantalla(str(b)), size=13, font_family=MONO, selectable=True, expand=True)])
        if isinstance(p, Mochila):
            self._mochila(p, fila)
            return
        datos = [fila("Instancia codificada", p.codigo())]
        if isinstance(p, Jarrones):
            datos.append(fila("Criterio de Bézout", f"mcd({p.a}, {p.b}) = {gcd(p.a, p.b)}; "
                                                    f"{'sí' if p.posible() else 'no'} es alcanzable"))
        if isinstance(p, Rompecabezas):
            inv = inversiones(p.inicio)
            datos.append(fila("Paridad (grupo simétrico)", f"{inv} inversiones: permutación "
                                                           f"{'par' if inv % 2 == 0 else 'impar'}"))
        s = self.solucion = p.resolver()
        if s is not None:
            datos.append(fila("Estados explorados (BFS)", s.explorados))
        if not isinstance(p, Rompecabezas):
            vertices, aristas = p.grafica()
            datos.append(fila("Gráfica alcanzable", f"{len(vertices)} estados, {len(aristas)} aristas"))
        if isinstance(p, Hanoi):
            g = hanoi_gramatica(p.n)
            w = hanoi_cadena(p.n)
            datos.append(fila("Gramática", hanoi_gramatica_texto(p.n).replace("\n", "   ")))
            datos.append(fila("Palabra generada", f"{w}  (CYK: {'sí' if g.pertenece(w) else 'no'} pertenece)"))
        self.datos.controls = datos
        if s is None:
            motivo = {Jarrones: "No hay forma de medir esa cantidad: la búsqueda recorrió toda la gráfica.",
                      HobbitsOgros: "La búsqueda recorrió toda la gráfica de estados seguros sin llegar a la otra orilla.",
                      Rompecabezas: "La permutación es impar: ningún número de movimientos ordena el tablero."}
            self.veredicto.mostrar(False, pantalla(motivo.get(type(p), "No tiene solución.")), "No")
        else:
            self.veredicto.mostrar(True, pantalla(f"Hay solución; la más corta tiene {s.longitud} movimientos."), "Sí")
            self.pasos.controls = [ft.Text(pantalla(self._renglon(k)), size=12, font_family=MONO)
                                   for k in range(len(s.estados))]
            self.marco_pasos.visible = True
        self._dibujar()
        self.ir(0)

    def _mochila(self, p: Mochila, fila) -> None:
        si, certificado, celdas = p.programacion_dinamica()
        _, _, probados = p.fuerza_bruta()
        self.datos.controls = [
            fila("Instancia codificada", p.codigo()),
            fila("Valor máximo con peso ≤ W", p.optimo()),
            fila("Programación dinámica", f"{celdas} celdas (n + 1)(W + 1)"),
            fila("Fuerza bruta", f"{probados} de {2 ** p.n} subconjuntos probados"),
            fila("Certificado", "{" + ", ".join(p.nombres[i] for i in certificado) + "}" if si else "—"),
            fila("Verificación del certificado",
                 f"peso {sum(p.pesos[i] for i in certificado)} ≤ {p.capacidad}, "
                 f"valor {sum(p.valores[i] for i in certificado)} ≥ {p.cota}" if si else "—")]
        texto = (f"Hay un subconjunto con valor ≥ {p.cota} y peso ≤ {p.capacidad}." if si else
                 f"No: el mejor valor con peso ≤ {p.capacidad} es {p.optimo()} < {p.cota}.")
        self.veredicto.mostrar(si, pantalla(texto), "Sí" if si else "No")
        self.nota_lienzo.value = "La mochila no se modela con una gráfica de estados pequeña: vea los datos arriba."

    # -- recorrido de la solución -------------------------------------------------------------
    def _renglon(self, k: int) -> str:
        s, p = self.solucion, self.problema
        e = p.nombre_estado(s.estados[k]) if not isinstance(p, Rompecabezas) else " / ".join(tablero(s.estados[k]))
        if k == 0:
            return f"{k:>3}. inicio            {e}"
        a = s.acciones[k - 1]
        if isinstance(p, Hanoi):
            disco, x, y = hanoi(p.n)[k - 1]
            a = f"disco {disco}: {x}→{y}"
        else:
            a = f"{a} ({p.ACCIONES[a]})"
        return f"{k:>3}. {a:<40} {e}"

    def ir(self, k: int) -> None:
        s = self.solucion
        if s is None:
            for b in self.botones.values():
                b.disabled = True
            return
        self.indice = max(0, min(k, len(s.estados) - 1))
        for clave, b in self.botones.items():
            b.disabled = (clave in ("inicio", "atras") and self.indice == 0) or (
                clave in ("adelante", "fin") and self.indice == len(s.estados) - 1)
        for i, c in enumerate(self.pasos.controls):
            c.weight = ft.FontWeight.BOLD if i == self.indice else None
            c.color = Paleta.GUINDA if i == self.indice else None
        e = s.estados[self.indice]
        if isinstance(self.problema, Rompecabezas):
            self.actual.controls = [ft.Text(f"Paso {self.indice} de {s.longitud}", weight=ft.FontWeight.W_600)] + [
                ft.Text(r, font_family=MONO, size=20) for r in tablero(e)]
        else:
            self.actual.controls = [ft.Text(pantalla(f"Paso {self.indice} de {s.longitud}: "
                                                     f"{self._describir(e)}"), weight=ft.FontWeight.W_600)]
        if self.lienzo.geometria() is not None:
            self.lienzo.resaltar([self.problema.nombre_estado(e)])

    def _describir(self, e) -> str:
        p = self.problema
        if isinstance(p, Jarrones):
            return f"A tiene {e[0]} L de {p.a}; B tiene {e[1]} L de {p.b}."
        if isinstance(p, HobbitsOgros):
            h, o, lado = e
            return (f"izquierda: {h} hobbits y {o} ogros; derecha: {p.n - h} hobbits y {p.n - o} ogros; "
                    f"la barca está a la {'izquierda' if lado == 0 else 'derecha'}.")
        if isinstance(p, Hanoi):
            return "  ".join(f"{x}: " + (",".join(str(i + 1) for i in range(p.n - 1, -1, -1) if e[i] == x) or "—")
                             for x in "ABC")
        return str(e)

    def _dibujar(self) -> None:
        p = self.problema
        if isinstance(p, Rompecabezas):
            self.nota_lienzo.value = "Con 181 440 tableros alcanzables, la gráfica no se dibuja; se recorre la solución."
            return
        vertices, _ = p.grafica()
        if len(vertices) > MAXIMO_DIBUJO:
            self.nota_lienzo.value = (f"La gráfica tiene {len(vertices)} estados; se dibuja sólo con {MAXIMO_DIBUJO} o menos "
                                      "(con más, el dibujo no se lee).")
            return
        afd = p.afd(PROBLEMAS[self.clave]["nombre"])
        self.nota_lienzo.value = pantalla(
            f"{len(afd.estados)} estados; inicial {afd.inicial}; finales (metas): {', '.join(sorted(afd.finales)) or 'ninguno'}. "
            + ("Terminales: " + ", ".join(f"{t} = {m}" for t, m in TERMINAL.items()) if isinstance(p, Hanoi) else ""))
        self.lienzo.cargar(para_lienzo(afd, self.lienzo.ancho, self.lienzo.alto, None),
                           lambda posiciones: Geometria.de(afd, posiciones), 60)

    # -- capturas reproducibles (TC_DEMO) ----------------------------------------------------
    def demostrar(self, opciones: dict[str, str]) -> None:
        """problema=clave; instancia=…; paso=n|fin"""
        if "problema" in opciones:
            self.elegir(opciones["problema"])
        if "instancia" in opciones:
            self.instancia.value = opciones["instancia"]
        self.ejecutar(self.decidir)
        if "paso" in opciones:
            self.ir(10 ** 9 if opciones["paso"] == "fin" else int(opciones["paso"]))
