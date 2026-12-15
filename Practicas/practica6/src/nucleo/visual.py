"""Cálculo del dibujo de un autómata y de su animación (Práctica 5).

Este módulo no depende de la interfaz: produce números (posiciones, curvas,
lugares de las etiquetas) y la sucesión de cuadros de una simulación. La
interfaz sólo los pinta, y las pruebas los comprueban sin abrir una ventana.

* :class:`Disposicion` calcula la posición inicial de los estados con un
  procedimiento propio: capas por distancia desde el estado inicial y, dentro
  de cada capa, el orden que reduce los cruces (heurística del baricentro).
* :class:`Geometria` decide cómo se traza cada transición: recta, curva (si
  hay transiciones en ambos sentidos o la recta atravesaría otro estado) o
  lazo sobre el estado, y dónde va cada etiqueta para que no se encimen.
* :class:`Animacion` convierte la simulación de una palabra en cuadros que se
  pueden recorrer hacia adelante y hacia atrás.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Iterable, Mapping

from .automata import LAMBDA, Arista, Automata, Recorrido

Punto = tuple[float, float]


# ==========================================================================
# Posición inicial de los estados
# ==========================================================================
class Disposicion:
    """Procedimiento propio para colocar los estados.

    1. **Capas.** Cada estado va en la columna de su distancia (en número de
       transiciones) desde el estado inicial; los inaccesibles, en una
       columna al final.
    2. **Orden dentro de la capa.** Se recorre la lista de capas de izquierda a
       derecha y de regreso, y en cada capa los estados se ordenan por el
       promedio de la posición de sus vecinos en la capa anterior
       (baricentro). Así las transiciones quedan más horizontales y se cruzan
       menos.
    3. **Coordenadas.** Las capas se separan ``dx`` y los estados de una capa
       ``dy``, centrados verticalmente. Ningún par de estados comparte
       posición.
    4. **Bandas.** Si hay más de ``max_columnas`` capas, se continúa en una
       banda de abajo y en sentido contrario, como al escribir en zigzag.
    """

    def __init__(self, dx: float = 170.0, dy: float = 120.0, margen: float = 80.0, barridos: int = 4,
                 max_columnas: int = 6) -> None:
        self.dx, self.dy, self.margen, self.barridos = dx, dy, margen, barridos
        self.max_columnas = max_columnas

    @staticmethod
    def capas(automata: Automata) -> list[list[str]]:
        vecinos: dict[str, set[str]] = {q: set() for q in automata.estados}
        for a in automata.aristas:
            if a.origen != a.destino:
                vecinos[a.origen].add(a.destino)
        nivel = {automata.inicial: 0}
        cola = deque([automata.inicial])
        while cola:
            q = cola.popleft()
            for r in automata.orden(vecinos[q]):
                if r not in nivel:
                    nivel[r] = nivel[q] + 1
                    cola.append(r)
        ultimo = (max(nivel.values()) + 1) if nivel else 0
        capas: dict[int, list[str]] = {}
        for q in automata.estados:
            capas.setdefault(nivel.get(q, ultimo), []).append(q)
        return [capas[k] for k in sorted(capas)]

    def ordenar(self, automata: Automata, capas: list[list[str]]) -> list[list[str]]:
        """Heurística del baricentro en varios barridos."""
        conectados: dict[str, set[str]] = {q: set() for q in automata.estados}
        for a in automata.aristas:
            if a.origen != a.destino:
                conectados[a.origen].add(a.destino)
                conectados[a.destino].add(a.origen)
        capas = [list(c) for c in capas]
        for barrido in range(self.barridos):
            rango = range(1, len(capas)) if barrido % 2 == 0 else range(len(capas) - 2, -1, -1)
            for i in rango:
                vecina = capas[i - 1] if barrido % 2 == 0 else capas[i + 1]
                lugar = {q: k for k, q in enumerate(vecina)}

                previo = {q: k for k, q in enumerate(capas[i])}

                def baricentro(q: str) -> tuple[float, int]:
                    pos = [lugar[r] for r in conectados[q] if r in lugar]
                    return (sum(pos) / len(pos) if pos else previo[q], previo[q])
                capas[i] = sorted(capas[i], key=baricentro)
        return capas

    def calcular(self, automata: Automata) -> dict[str, Punto]:
        capas = self.ordenar(automata, self.capas(automata))
        alto = max(len(c) for c in capas)
        posiciones: dict[str, Punto] = {}
        # 4. Si hay muchas capas, se doblan en bandas (de ida y de regreso) para que el dibujo no sea una tira.
        banda = alto * self.dy + self.dy * 0.6
        for i, capa in enumerate(capas):
            fila, columna = divmod(i, self.max_columnas)
            if fila % 2 == 1:
                columna = self.max_columnas - 1 - columna
            desfase = (alto - len(capa)) * self.dy / 2
            for j, q in enumerate(capa):
                posiciones[q] = (self.margen + columna * self.dx, self.margen + fila * banda + desfase + j * self.dy)
        return posiciones


def para_lienzo(automata: Automata, ancho: float, alto: float, disposicion: "Disposicion | None" = None) -> dict[str, Punto]:
    """Elige cuántas columnas por banda usar para que el dibujo aproveche mejor un lienzo de ``ancho × alto``."""
    base = disposicion or Disposicion()
    mejor = None
    for columnas in range(2, max(3, len(base.capas(automata)) + 1)):
        d = Disposicion(base.dx, base.dy, base.margen, base.barridos, columnas)
        pos = d.calcular(automata)
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        k = min((ancho - 120) / ((max(xs) - min(xs)) or 1), (alto - 150) / ((max(ys) - min(ys)) or 1))
        if mejor is None or k > mejor[0] + 1e-9:
            mejor = (k, pos)
    return mejor[1]


def cruces(automata: Automata, posiciones: Mapping[str, Punto]) -> int:
    """Número de pares de transiciones rectas (entre estados distintos) que se cruzan."""
    segmentos = sorted({(a.origen, a.destino) for a in automata.aristas if a.origen != a.destino})
    total = 0
    for i, (p, q) in enumerate(segmentos):
        for r, s in segmentos[i + 1:]:
            if len({p, q, r, s}) < 4:
                continue
            if _se_cruzan(posiciones[p], posiciones[q], posiciones[r], posiciones[s]):
                total += 1
    return total


def _se_cruzan(a: Punto, b: Punto, c: Punto, d: Punto) -> bool:
    def orient(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    return orient(a, b, c) * orient(a, b, d) < 0 and orient(c, d, a) * orient(c, d, b) < 0


def escalar(posiciones: Mapping[str, Punto], ancho: float, alto: float, margen: float = 60.0,
            maximo: float = 1.4) -> dict[str, Punto]:
    """Ajusta las posiciones al tamaño de un lienzo, conservando la proporción."""
    if not posiciones:
        return {}
    xs = [p[0] for p in posiciones.values()]
    ys = [p[1] for p in posiciones.values()]
    dx, dy = (max(xs) - min(xs)) or 1.0, (max(ys) - min(ys)) or 1.0
    k = min((ancho - 2 * margen) / dx, (alto - 2 * margen - 30) / dy, maximo)
    ox = margen + ((ancho - 2 * margen) - dx * k) / 2
    oy = margen + 30 + ((alto - 2 * margen - 30) - dy * k) / 2
    return {q: (ox + (x - min(xs)) * k, oy + (y - min(ys)) * k) for q, (x, y) in posiciones.items()}


# ==========================================================================
# Trazo de estados y transiciones
# ==========================================================================
@dataclass(frozen=True)
class TrazoEstado:
    nombre: str
    centro: Punto
    radio: float
    inicial: bool
    final: bool


@dataclass(frozen=True)
class TrazoArista:
    """Una flecha del diagrama: agrupa todas las transiciones entre dos estados."""

    origen: str
    destino: str
    etiqueta: str
    forma: str                      # "recta", "curva" o "lazo"
    puntos: tuple[Punto, ...]       # recta/curva: inicio, control, fin; lazo: inicio, c1, c2, fin
    etiqueta_en: Punto
    simbolos: tuple[str, ...] = ()

    @property
    def clave(self) -> tuple[str, str]:
        return (self.origen, self.destino)


def compactar(simbolos: Iterable[str]) -> str:
    """``['0', '1', …, '9']`` → ``'0–9'``; λ al final."""
    lista = sorted(set(simbolos), key=lambda s: (s == "", s))
    tiene_lambda = "" in lista
    lista = [s for s in lista if s]
    partes, i = [], 0
    while i < len(lista):
        j = i
        while (j + 1 < len(lista) and len(lista[j]) == len(lista[j + 1]) == 1 and lista[i].isalnum()
               and lista[j + 1].isalnum() and ord(lista[j + 1]) == ord(lista[j]) + 1):
            j += 1
        partes.append(f"{lista[i]}–{lista[j]}" if j - i >= 2 else ", ".join(lista[i:j + 1]))
        i = j + 1
    if tiene_lambda:
        partes.append(LAMBDA)
    return ", ".join(partes)


@dataclass
class Geometria:
    """Dibujo completo de un autómata a partir de las posiciones de sus estados.

    ``etiquetas`` permite cambiar el texto de cada grupo de transiciones (por
    ejemplo, ``a, X/YX`` en un autómata de pila); por omisión se usan los
    símbolos leídos.
    """

    estados: list[TrazoEstado] = field(default_factory=list)
    aristas: list[TrazoArista] = field(default_factory=list)

    CURVA_DOBLE = 30.0
    ALTO_LAZO = 46.0

    @classmethod
    def de(cls, automata: Automata, posiciones: Mapping[str, Punto],
           etiquetas: Callable[[str, str, list[Arista]], str] | None = None,
           grupos: Mapping[tuple[str, str], list] | None = None) -> "Geometria":
        g = cls()
        radios = {q: cls.radio(q) for q in automata.estados}
        for q in automata.estados:
            g.estados.append(TrazoEstado(q, posiciones[q], radios[q], q == automata.inicial, q in automata.finales))
        if grupos is None:
            grupos = {}
            for a in automata.aristas:
                grupos.setdefault((a.origen, a.destino), []).append(a)
        for (p, q), lista in grupos.items():
            if etiquetas is not None:
                texto = etiquetas(p, q, lista)
            else:
                texto = compactar(a.simbolo for a in lista)
            simbolos = tuple(getattr(a, "simbolo", str(a)) for a in lista)
            if p == q:
                g.aristas.append(cls._lazo(p, posiciones[p], radios[p], texto, simbolos))
            else:
                curva = cls._curvatura(posiciones, radios, p, q, (q, p) in grupos)
                g.aristas.append(cls._arista(p, q, posiciones[p], posiciones[q], radios[p], radios[q],
                                             curva, texto, simbolos))
        g._acomodar_etiquetas()
        return g

    def _acomodar_etiquetas(self) -> None:
        """Si dos etiquetas se enciman, desliza una a lo largo de su flecha (o al otro lado) hasta que no choque."""
        for _ in range(3):
            choques = self.etiquetas_encimadas()
            if not choques:
                return
            nombres = {f"{a.origen}→{a.destino}": k for k, a in enumerate(self.aristas)}
            for _, segunda in choques:
                k = nombres[segunda]
                a = self.aristas[k]
                if a.forma == "lazo":
                    continue
                mejor = None
                for t in (0.32, 0.68, 0.22, 0.78, 0.5):
                    for lado in (1, -1):
                        lugar = self._punto_etiqueta(a, t, lado)
                        prueba = TrazoArista(a.origen, a.destino, a.etiqueta, a.forma, a.puntos, lugar, a.simbolos)
                        otros = self.aristas[:k] + [prueba] + self.aristas[k + 1:]
                        n = len(Geometria(self.estados, otros).etiquetas_encimadas())
                        if mejor is None or n < mejor[0]:
                            mejor = (n, prueba)
                self.aristas[k] = mejor[1]

    @staticmethod
    def _punto_etiqueta(a: "TrazoArista", t: float, lado: int) -> Punto:
        (x0, y0), (cx, cy), (x2, y2) = a.puntos
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t ** 2 * x2
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t ** 2 * y2
        tx = 2 * (1 - t) * (cx - x0) + 2 * t * (x2 - cx)
        ty = 2 * (1 - t) * (cy - y0) + 2 * t * (y2 - cy)
        d = math.hypot(tx, ty) or 1.0
        nx, ny = ty / d, -tx / d
        sep = 12 + 3.2 * a.etiqueta.count(",")
        return (x + lado * nx * sep, y + lado * ny * sep)

    @staticmethod
    def radio(nombre: str) -> float:
        return min(38.0, max(24.0, 9 + 4.3 * len(nombre)))

    @classmethod
    def _curvatura(cls, pos, radios, p, q, doble: bool) -> float:
        (x1, y1), (x2, y2) = pos[p], pos[q]
        d = math.hypot(x2 - x1, y2 - y1) or 1.0
        curva = cls.CURVA_DOBLE if doble else 0.0
        for r, (x, y) in pos.items():
            if r in (p, q):
                continue
            t = ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)) / (d * d)
            if 0 < t < 1:
                distancia = abs((x2 - x1) * (y1 - y) - (x1 - x) * (y2 - y1)) / d
                if distancia < radios[r] + 12:
                    curva = max(curva, 0.3 * d + 24)
        return curva

    @staticmethod
    def _sobre_circulo(centro: Punto, hacia: Punto, r: float) -> Punto:
        (x, y), (hx, hy) = centro, hacia
        d = math.hypot(hx - x, hy - y) or 1.0
        return (x + (hx - x) / d * r, y + (hy - y) / d * r)

    @classmethod
    def _arista(cls, p, q, a: Punto, b: Punto, ra, rb, curva, texto, simbolos) -> TrazoArista:
        (x1, y1), (x2, y2) = a, b
        d = math.hypot(x2 - x1, y2 - y1) or 1.0
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        nx, ny = uy, -ux                       # normal a la izquierda: dos sentidos opuestos quedan en lados opuestos
        control = ((x1 + x2) / 2 + nx * curva, (y1 + y2) / 2 + ny * curva)
        inicio = cls._sobre_circulo(a, control, ra)
        fin = cls._sobre_circulo(b, control, rb)
        mx = 0.25 * inicio[0] + 0.5 * control[0] + 0.25 * fin[0]
        my = 0.25 * inicio[1] + 0.5 * control[1] + 0.25 * fin[1]
        separacion = 12 + 3.2 * texto.count(",")
        etiqueta = (mx + nx * separacion, my + ny * separacion)
        return TrazoArista(p, q, texto, "curva" if curva else "recta", (inicio, control, fin), etiqueta, simbolos)

    @classmethod
    def _lazo(cls, q, centro: Punto, r, texto, simbolos) -> TrazoArista:
        x, y = centro
        arriba = y - r - cls.ALTO_LAZO
        inicio = (x - r * 0.55, y - r * 0.83)
        fin = (x + r * 0.55, y - r * 0.83)
        puntos = (inicio, (x - r * 1.05, arriba), (x + r * 1.05, arriba), fin)
        lineas = max(1, texto.count("\n") + 1)
        return TrazoArista(q, q, texto, "lazo", puntos, (x, arriba - 4 - 8 * (lineas - 1)), simbolos)

    # -- comprobaciones (las usan las pruebas) ------------------------------------------------
    def posiciones(self) -> dict[str, Punto]:
        return {e.nombre: e.centro for e in self.estados}

    def estados_encimados(self) -> list[tuple[str, str]]:
        malos = []
        for i, e in enumerate(self.estados):
            for f in self.estados[i + 1:]:
                if math.dist(e.centro, f.centro) < e.radio + f.radio:
                    malos.append((e.nombre, f.nombre))
        return malos

    def etiquetas_encimadas(self, ancho_caracter: float = 7.0, alto: float = 14.0) -> list[tuple[str, str]]:
        cajas = []
        for a in self.aristas:
            lineas = a.etiqueta.split("\n")
            w = max(len(l) for l in lineas) * ancho_caracter
            h = alto * len(lineas)
            x, y = a.etiqueta_en
            cajas.append((a, (x - w / 2, y - h / 2, x + w / 2, y + h / 2)))
        malos = []
        for i, (a, c1) in enumerate(cajas):
            for b, c2 in cajas[i + 1:]:
                if c1[0] < c2[2] and c2[0] < c1[2] and c1[1] < c2[3] and c2[1] < c1[3]:
                    malos.append((f"{a.origen}→{a.destino}", f"{b.origen}→{b.destino}"))
        return malos

    def estado_en(self, punto: Punto, holgura: float = 6.0) -> str | None:
        """Estado bajo el puntero (para arrastrarlo)."""
        mejor, distancia = None, float("inf")
        for e in self.estados:
            d = math.dist(e.centro, punto)
            if d <= e.radio + holgura and d < distancia:
                mejor, distancia = e.nombre, d
        return mejor


# ==========================================================================
# Animación de una simulación
# ==========================================================================
@dataclass(frozen=True)
class Cuadro:
    """Lo que se resalta después de leer ``leido``."""

    numero: int
    leido: str
    pendiente: str
    activos: frozenset[str]
    aristas: tuple[Arista, ...]
    simbolo: str | None

    @property
    def claves(self) -> set[tuple[str, str]]:
        return {(a.origen, a.destino) for a in self.aristas}


class Animacion:
    """Recorrido de una palabra, símbolo por símbolo, que se puede avanzar y retroceder.

    Los cuadros se calculan con el mismo simulador de la Práctica 2
    (:meth:`Automata.recorrer`); la animación sólo los guarda en orden. En un
    autómata no determinista cada cuadro tiene el *conjunto* de estados
    activos (después de la cerradura λ) y las transiciones usadas al leer el
    símbolo, incluidas las λ de la cerradura.
    """

    def __init__(self, automata: Automata, palabra: str) -> None:
        self.automata = automata
        self.palabra = palabra
        self.recorrido: Recorrido = automata.recorrer(palabra)
        inicio = self.recorrido.inicio_cerrado
        self.cuadros = [Cuadro(0, "", palabra, inicio, self._lambdas(self.recorrido.inicio, inicio), None)]
        for paso in self.recorrido.pasos:
            usadas = tuple(paso.aristas) + self._lambdas(paso.movidos, paso.despues)
            self.cuadros.append(Cuadro(paso.numero, palabra[:paso.numero], palabra[paso.numero:],
                                       paso.despues, usadas, paso.simbolo))
        self.indice = 0

    def _lambdas(self, desde: frozenset[str], hasta: frozenset[str]) -> tuple[Arista, ...]:
        """Transiciones λ que llevan de ``desde`` a los estados que agregó la cerradura."""
        return tuple(a for a in self.automata.aristas
                     if a.es_lambda and a.origen in hasta and a.destino in hasta and a.origen != a.destino
                     and hasta != desde)

    # -- recorrido ----------------------------------------------------------------------------
    @property
    def actual(self) -> Cuadro:
        return self.cuadros[self.indice]

    @property
    def al_inicio(self) -> bool:
        return self.indice == 0

    @property
    def al_final(self) -> bool:
        return self.indice == len(self.cuadros) - 1

    def avanzar(self) -> Cuadro:
        if not self.al_final:
            self.indice += 1
        return self.actual

    def retroceder(self) -> Cuadro:
        if not self.al_inicio:
            self.indice -= 1
        return self.actual

    def ir(self, indice: int) -> Cuadro:
        self.indice = max(0, min(indice, len(self.cuadros) - 1))
        return self.actual

    def secuencia(self) -> list[frozenset[str]]:
        """Conjuntos de estados activos que se resaltan, en orden."""
        return [c.activos for c in self.cuadros]

    @property
    def aceptada(self) -> bool:
        return self.recorrido.aceptada

    def veredicto(self) -> str | None:
        """Texto final, sólo cuando ya se leyó toda la palabra."""
        if not self.al_final:
            return None
        return "ACEPTADA" if self.aceptada else "RECHAZADA"
