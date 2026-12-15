"""Modelos de problemas computacionales clásicos (Práctica 10, Ejercicio 2).

Cada problema se ve como un **lenguaje**: una instancia se codifica como cadena y pertenece al lenguaje si su
respuesta es «sí». Los modelos son los del curso:

* **Jarrones**: gráfica de estados finita, que es a la vez un AFD sobre el alfabeto de acciones; la condición de
  Bézout (el ideal ``aℤ + bℤ = mcd(a, b)ℤ`` del anillo de los enteros) decide la instancia sin buscar.
* **Hobbits y ogros**: gráfica de estados finita (y su AFD de acciones); búsqueda en anchura.
* **Rompecabezas de 8 piezas**: gráfica de 9! configuraciones y el grupo simétrico: cada movimiento es una
  transposición, así que sólo se alcanzan las permutaciones pares (la mitad).
* **Mochila**: versión de decisión con cota; enumeración (2ⁿ), programación dinámica (pseudopolinomial) y el
  verificador de certificados que la pone en NP.
* **Torres de Hanói**: gramática que, para n fijo, genera exactamente la sucesión de movimientos; y la gráfica de
  3ⁿ configuraciones.

Todos los algoritmos se detienen siempre: recorren conjuntos finitos. Eso los hace decidibles, no eficientes.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from itertools import combinations
from math import gcd
from typing import Callable, Hashable, Iterable

from .automata import AFD
from .errores import ErrorTC
from .gramatica import Gramatica

Estado = Hashable
Sucesores = Callable[[Estado], Iterable[tuple[str, Estado]]]


# ---------------------------------------------------------------------------------------------
# Búsqueda en anchura (sirve para todos los problemas de estados finitos)
# ---------------------------------------------------------------------------------------------
@dataclass
class Solucion:
    estados: list
    acciones: list[str]
    explorados: int

    @property
    def longitud(self) -> int:
        return len(self.acciones)


def bfs(inicio: Estado, sucesores: Sucesores, es_meta: Callable[[Estado], bool]) -> Solucion | None:
    """Camino más corto de ``inicio`` a un estado meta, o ``None`` si no existe.

    Se detiene siempre que el conjunto de estados alcanzables sea finito: cada estado entra a la cola una vez.
    """
    padre: dict = {inicio: None}
    cola = deque([inicio])
    while cola:
        e = cola.popleft()
        if es_meta(e):
            estados, acciones = [e], []
            while padre[e] is not None:
                e, a = padre[e]
                estados.append(e)
                acciones.append(a)
            return Solucion(estados[::-1], acciones[::-1], len(padre))
        for a, s in sucesores(e):
            if s not in padre:
                padre[s] = (e, a)
                cola.append(s)
    return None


def alcanzables(inicio: Estado, sucesores: Sucesores) -> tuple[list, list[tuple[Estado, str, Estado]]]:
    """Vértices alcanzables (en orden BFS) y aristas ``(origen, acción, destino)`` de la gráfica de estados."""
    vistos, cola, aristas = [inicio], deque([inicio]), []
    conocidos = {inicio}
    while cola:
        e = cola.popleft()
        for a, s in sucesores(e):
            aristas.append((e, a, s))
            if s not in conocidos:
                conocidos.add(s)
                vistos.append(s)
                cola.append(s)
    return vistos, aristas


class ProblemaDeEstados:
    """Problema con estado inicial, acciones y metas; la gráfica alcanzable es finita."""

    ACCIONES: dict[str, str] = {}
    inicio: Estado

    def sucesores(self, e: Estado) -> Iterable[tuple[str, Estado]]:  # pragma: no cover - lo definen las subclases
        raise NotImplementedError

    def es_meta(self, e: Estado) -> bool:  # pragma: no cover
        raise NotImplementedError

    def nombre_estado(self, e: Estado) -> str:
        return str(e)

    def resolver(self) -> Solucion | None:
        return bfs(self.inicio, self.sucesores, self.es_meta)

    def grafica(self):
        return alcanzables(self.inicio, self.sucesores)

    def afd(self, nombre: str = "") -> AFD:
        """La gráfica alcanzable como AFD: Σ = acciones, F = estados meta. Acepta las sucesiones de acciones
        que terminan en una meta; una acción imposible en un estado lleva al sumidero implícito (δ parcial)."""
        vertices, aristas = self.grafica()
        n, s = self.nombre_estado, self.simbolo
        sigma = list(dict.fromkeys(s(a) for a in self.ACCIONES))
        return AFD([n(v) for v in vertices], sigma, n(self.inicio), [n(v) for v in vertices if self.es_meta(v)],
                   [(n(u), s(a), n(v)) for u, a, v in aristas], nombre=nombre)

    def simbolo(self, accion: str) -> str:
        """Símbolo de un carácter con que la acción aparece en el AFD."""
        return accion

    def palabra(self, acciones: Iterable[str]) -> str:
        return "".join(self.simbolo(a) for a in acciones)

    def aplicar(self, acciones: Iterable[str]) -> Estado:
        """Estado al que se llega con las acciones dadas (error si alguna no se puede aplicar)."""
        e = self.inicio
        for a in acciones:
            sig = dict(self.sucesores(e)).get(a)
            if sig is None:
                raise ErrorTC(f"La acción «{a}» no se puede aplicar en {self.nombre_estado(e)}.")
            e = sig
        return e


# ---------------------------------------------------------------------------------------------
# Jarrones
# ---------------------------------------------------------------------------------------------
class Jarrones(ProblemaDeEstados):
    """Dos jarrones sin marcas de capacidades ``a`` y ``b`` litros; se quiere medir ``meta`` litros.

    Estado: ``(x, y)``, litros en cada jarrón. ``en`` = "a", "b" o ``None`` (en cualquiera de los dos).
    """

    ACCIONES = {"A": "llenar el jarrón A", "B": "llenar el jarrón B", "a": "vaciar el jarrón A",
                "b": "vaciar el jarrón B", ">": "pasar de A a B", "<": "pasar de B a A"}

    def __init__(self, a: int = 4, b: int = 3, meta: int = 2, en: str | None = "a") -> None:
        if a < 1 or b < 1 or meta < 0:
            raise ErrorTC("Las capacidades deben ser positivas y la meta no negativa.")
        if en not in ("a", "b", None):
            raise ErrorTC("«en» debe ser 'a', 'b' o None.")
        self.a, self.b, self.meta, self.en = a, b, meta, en
        self.inicio = (0, 0)

    def sucesores(self, e):
        x, y = e
        p = min(x, self.b - y)
        q = min(y, self.a - x)
        for accion, s in (("A", (self.a, y)), ("B", (x, self.b)), ("a", (0, y)), ("b", (x, 0)),
                          (">", (x - p, y + p)), ("<", (x + q, y - q))):
            if s != e:
                yield accion, s

    def es_meta(self, e) -> bool:
        x, y = e
        return {"a": x == self.meta, "b": y == self.meta, None: self.meta in (x, y)}[self.en]

    def nombre_estado(self, e) -> str:
        return f"{e[0]}-{e[1]}"

    def posible(self) -> bool:
        """Decide la instancia sin buscar (Bézout): la meta cabe en el jarrón pedido y es múltiplo de mcd(a, b).

        Las cantidades que se pueden tener en un jarrón son combinaciones enteras ``i·a + j·b``; en el anillo ℤ
        forman el ideal generado por ``a`` y ``b``, que es ``mcd(a, b)·ℤ``.
        """
        tope = {"a": self.a, "b": self.b, None: max(self.a, self.b)}[self.en]
        return self.meta <= tope and self.meta % gcd(self.a, self.b) == 0

    def codigo(self) -> str:
        return f"{self.a}#{self.b}#{self.meta}#{self.en or '*'}"


# ---------------------------------------------------------------------------------------------
# Hobbits y ogros
# ---------------------------------------------------------------------------------------------
class HobbitsOgros(ProblemaDeEstados):
    """``n`` hobbits y ``n`` ogros cruzan un río en una barca de capacidad ``capacidad`` (al menos uno la rema).

    En ninguna orilla puede haber más ogros que hobbits si hay al menos un hobbit. Estado: ``(h, o, lado)`` con los
    hobbits y ogros de la orilla izquierda y el lado de la barca (0 = izquierda, 1 = derecha).
    """

    def __init__(self, n: int = 3, capacidad: int = 2) -> None:
        if n < 1 or capacidad < 1:
            raise ErrorTC("Debe haber al menos un hobbit, un ogro y una barca de capacidad positiva.")
        self.n, self.capacidad = n, capacidad
        self.inicio = (n, n, 0)
        self.cargas = [(h, o) for h in range(capacidad + 1) for o in range(capacidad + 1) if 1 <= h + o <= capacidad]
        self.ACCIONES = {self.etiqueta(h, o, lado): f"cruzan {h} hobbit(s) y {o} ogro(s) "
                                                     f"{'a la derecha' if lado == 0 else 'a la izquierda'}"
                         for h, o in self.cargas for lado in (0, 1)}

    @staticmethod
    def etiqueta(h: int, o: int, lado: int) -> str:
        return "H" * h + "O" * o + ("→" if lado == 0 else "←")

    def simbolo(self, accion: str) -> str:
        """En el AFD basta la carga: el sentido lo da el lado de la barca, que es parte del estado.
        h = un hobbit, o = un ogro, H = dos hobbits, O = dos ogros, x = un hobbit y un ogro; otras cargas, letras."""
        carga = (accion.count("H"), accion.count("O"))
        fijos = {(1, 0): "h", (0, 1): "o", (2, 0): "H", (0, 2): "O", (1, 1): "x"}
        if carga in fijos:
            return fijos[carga]
        otras = [c for c in self.cargas if c not in fijos]
        return "abcdefgijklmnpqrstuvwyz"[otras.index(carga)]

    def seguro(self, h: int, o: int) -> bool:
        derecha_h, derecha_o = self.n - h, self.n - o
        return (h == 0 or h >= o) and (derecha_h == 0 or derecha_h >= derecha_o)

    def sucesores(self, e):
        h, o, lado = e
        signo = -1 if lado == 0 else 1
        for dh, do in self.cargas:
            nh, no = h + signo * dh, o + signo * do
            if 0 <= nh <= self.n and 0 <= no <= self.n and self.seguro(nh, no):
                yield self.etiqueta(dh, do, lado), (nh, no, 1 - lado)

    def es_meta(self, e) -> bool:
        return e == (0, 0, 1)

    def nombre_estado(self, e) -> str:
        h, o, lado = e
        return f"{h}{o}{'i' if lado == 0 else 'd'}"

    def codigo(self) -> str:
        return f"{'1' * self.n}0{'1' * self.capacidad}"


# ---------------------------------------------------------------------------------------------
# Rompecabezas de 8 piezas
# ---------------------------------------------------------------------------------------------
META_8 = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def inversiones(e: Iterable[int]) -> int:
    fichas = [x for x in e if x != 0]
    return sum(1 for i, j in combinations(range(len(fichas)), 2) if fichas[i] > fichas[j])


class Rompecabezas(ProblemaDeEstados):
    """Rompecabezas deslizante de ``lado × lado`` (8 piezas si ``lado`` = 3). 0 es el hueco.

    La acción es la dirección en que se mueve una ficha hacia el hueco: U (arriba), D, L, R.
    """

    ACCIONES = {"U": "una ficha sube al hueco", "D": "una ficha baja al hueco",
                "L": "una ficha se mueve a la izquierda", "R": "una ficha se mueve a la derecha"}

    def __init__(self, inicio: Iterable[int], lado: int = 3) -> None:
        inicio = tuple(int(x) for x in inicio)
        if sorted(inicio) != list(range(lado * lado)):
            raise ErrorTC(f"La configuración debe tener las fichas 0 a {lado * lado - 1}, cada una una vez.")
        self.lado = lado
        self.inicio = inicio
        self.meta = tuple(list(range(1, lado * lado)) + [0])

    @classmethod
    def de_texto(cls, texto: str) -> "Rompecabezas":
        """«123 456 780» o «1,2,3,4,5,6,7,8,0»; el hueco es 0 (o _)."""
        fichas = [0 if c in "_0" else int(c) for c in texto if c.isdigit() or c == "_"]
        lado = round(len(fichas) ** 0.5)
        return cls(fichas, lado)

    def sucesores(self, e):
        n = self.lado
        k = e.index(0)
        f, c = divmod(k, n)
        # (acción, fila y columna de la ficha que se mueve hacia el hueco)
        for accion, df, dc in (("U", 1, 0), ("D", -1, 0), ("L", 0, 1), ("R", 0, -1)):
            ff, cc = f + df, c + dc
            if 0 <= ff < n and 0 <= cc < n:
                j = ff * n + cc
                s = list(e)
                s[k], s[j] = s[j], s[k]
                yield accion, tuple(s)

    def es_meta(self, e) -> bool:
        return e == self.meta

    def nombre_estado(self, e) -> str:
        return "".join("_" if x == 0 else str(x) for x in e)

    def resoluble(self) -> bool:
        """Criterio de paridad (grupo simétrico). Lado impar: el número de inversiones debe ser par. Lado par:
        inversiones + (fila del hueco contada desde abajo, empezando en 1) debe ser impar."""
        inv = inversiones(self.inicio)
        if self.lado % 2:
            return inv % 2 == 0
        fila_abajo = self.lado - self.inicio.index(0) // self.lado
        return (inv + fila_abajo) % 2 == 1

    def resolver(self) -> Solucion | None:
        if not self.resoluble():           # ahorra recorrer 9!/2 estados para contestar «no»
            return None
        return super().resolver()

    def codigo(self) -> str:
        return self.nombre_estado(self.inicio)


def tablero(e: Iterable[int], lado: int = 3) -> list[str]:
    e = list(e)
    return [" ".join("_" if x == 0 else str(x) for x in e[i * lado:(i + 1) * lado]) for i in range(lado)]


# ---------------------------------------------------------------------------------------------
# Mochila (versión de decisión)
# ---------------------------------------------------------------------------------------------
@dataclass
class Mochila:
    """¿Hay un subconjunto de objetos con peso total ≤ ``capacidad`` y valor total ≥ ``cota``?"""

    pesos: list[int]
    valores: list[int]
    capacidad: int
    cota: int
    nombres: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if len(self.pesos) != len(self.valores):
            raise ErrorTC("Debe haber un valor por cada peso.")
        if any(p < 0 for p in self.pesos) or any(v < 0 for v in self.valores) or self.capacidad < 0:
            raise ErrorTC("Pesos, valores y capacidad deben ser enteros no negativos.")
        if not self.nombres:
            self.nombres = [f"o{i + 1}" for i in range(len(self.pesos))]

    @property
    def n(self) -> int:
        return len(self.pesos)

    def codigo(self) -> str:
        """Codificación de la instancia: números en binario separados por #, secciones separadas por ;."""
        b = lambda xs: "#".join(format(x, "b") for x in xs)  # noqa: E731
        return f"{b(self.pesos)};{b(self.valores)};{format(self.capacidad, 'b')};{format(self.cota, 'b')}"

    def verificar(self, certificado: Iterable[int]) -> bool:
        """Verificador de NP: con los índices elegidos, suma y compara en tiempo polinomial."""
        s = set(certificado)
        if not s <= set(range(self.n)):
            return False
        return (sum(self.pesos[i] for i in s) <= self.capacidad and
                sum(self.valores[i] for i in s) >= self.cota)

    def fuerza_bruta(self) -> tuple[bool, list[int], int]:
        """Prueba los 2ⁿ subconjuntos (siempre se detiene). Regresa (respuesta, certificado, subconjuntos probados)."""
        probados = 0
        for k in range(self.n + 1):
            for s in combinations(range(self.n), k):
                probados += 1
                if self.verificar(s):
                    return True, list(s), probados
        return False, [], probados

    def programacion_dinamica(self) -> tuple[bool, list[int], int]:
        """mejor[i][c] = mayor valor con los primeros i objetos y capacidad c. O(n·W) celdas: polinomial en el
        *valor* de W, no en su longitud (log W): es pseudopolinomial. Regresa (respuesta, certificado, celdas)."""
        n, W = self.n, self.capacidad
        mejor = [[0] * (W + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            p, v = self.pesos[i - 1], self.valores[i - 1]
            for c in range(W + 1):
                mejor[i][c] = mejor[i - 1][c]
                if p <= c and mejor[i - 1][c - p] + v > mejor[i][c]:
                    mejor[i][c] = mejor[i - 1][c - p] + v
        elegidos, c = [], W
        for i in range(n, 0, -1):
            if mejor[i][c] != mejor[i - 1][c]:
                elegidos.append(i - 1)
                c -= self.pesos[i - 1]
        si = mejor[n][W] >= self.cota
        return si, sorted(elegidos) if si else [], (n + 1) * (W + 1)

    def optimo(self) -> int:
        n, W = self.n, self.capacidad
        fila = [0] * (W + 1)
        for i in range(n):
            for c in range(W, self.pesos[i] - 1, -1):
                fila[c] = max(fila[c], fila[c - self.pesos[i]] + self.valores[i])
        return fila[W]


# ---------------------------------------------------------------------------------------------
# Torres de Hanói
# ---------------------------------------------------------------------------------------------
POSTES = "ABC"
# Terminal de la gramática por cada movimiento (de, a): la gramática del curso usa terminales de un carácter.
MOVIMIENTO = {("A", "B"): "a", ("A", "C"): "b", ("B", "A"): "c", ("B", "C"): "d", ("C", "A"): "e", ("C", "B"): "f"}
TERMINAL = {t: f"{x}→{y}" for (x, y), t in MOVIMIENTO.items()}


def hanoi(n: int, origen: str = "A", destino: str = "C", auxiliar: str = "B") -> list[tuple[int, str, str]]:
    """Movimientos (disco, de, a) que pasan n discos de ``origen`` a ``destino``: 2ⁿ − 1."""
    if n == 0:
        return []
    return (hanoi(n - 1, origen, auxiliar, destino) + [(n, origen, destino)] +
            hanoi(n - 1, auxiliar, destino, origen))


def hanoi_cadena(n: int) -> str:
    return "".join(MOVIMIENTO[(x, y)] for _, x, y in hanoi(n))


def hanoi_gramatica_texto(n: int) -> str:
    """Gramática que, para n fijo, genera sólo la solución: [Hk XY] → [Hk−1 XZ] m_XY [Hk−1 ZY] y [H1 XY] → m_XY.

    Las variables llevan el número de discos y los postes; Z es el tercer poste. Sólo se incluyen las alcanzables.
    """
    if n < 1:
        raise ErrorTC("Se necesita al menos un disco.")
    reglas, pendientes, hechas = [], [(n, "A", "C")], set()
    while pendientes:
        k, x, y = pendientes.pop(0)
        if (k, x, y) in hechas:
            continue
        hechas.add((k, x, y))
        z = next(p for p in POSTES if p not in (x, y))
        izq = f"[H{k}{x}{y}]"
        if k == 1:
            reglas.append(f"{izq} -> {MOVIMIENTO[(x, y)]}")
        else:
            reglas.append(f"{izq} -> [H{k - 1}{x}{z}]{MOVIMIENTO[(x, y)]}[H{k - 1}{z}{y}]")
            pendientes += [(k - 1, x, z), (k - 1, z, y)]
    return "\n".join(reglas)


def hanoi_gramatica(n: int) -> Gramatica:
    return Gramatica.de_texto(hanoi_gramatica_texto(n), nombre=f"Hanói con {n} discos")


class Hanoi(ProblemaDeEstados):
    """Gráfica de configuraciones: el estado dice en qué poste está cada disco (del 1, el menor, al n)."""

    ACCIONES = {f"{x}{y}": f"mover el disco superior de {x} a {y}" for x in POSTES for y in POSTES if x != y}

    def __init__(self, n: int = 3) -> None:
        if n < 1:
            raise ErrorTC("Se necesita al menos un disco.")
        self.n = n
        self.inicio = "A" * n

    def sucesores(self, e):
        tope = {p: next((i for i, q in enumerate(e) if q == p), None) for p in POSTES}
        for x in POSTES:
            for y in POSTES:
                d = tope[x]
                if x != y and d is not None and (tope[y] is None or d < tope[y]):
                    yield f"{x}{y}", e[:d] + y + e[d + 1:]

    def es_meta(self, e) -> bool:
        return e == "C" * self.n

    def codigo(self) -> str:
        return "1" * self.n
