"""Gramáticas independientes del contexto (Práctica 7): definición, análisis de palabras y conversión a AP.

Notación
--------
Una producción por renglón, con alternativas separadas por ``|``::

    S -> aSb | λ
    [q0Zq1] -> a [q01q1] [q1Zq1]

* El lado izquierdo es **una sola variable**: una letra mayúscula (``S``) o un nombre entre corchetes
  (``[q0Zq1]``, como las variables de la construcción de ternas) o entre ``< >`` (como en BNF).
* En el lado derecho, una letra mayúscula o un nombre entre corchetes es variable; cualquier otro
  carácter es terminal. Los espacios se ignoran. ``λ`` (o ``ε``) sola es la cadena vacía.
* La variable inicial es la del primer renglón, salvo que se indique otra.

El análisis de una palabra no depende de la forma de la gramática (admite λ, producciones unitarias,
ciclos y recursión izquierda): se calcula, de los segmentos más cortos a los más largos, qué variables
derivan cada segmento de la palabra, repitiendo cada segmento hasta que no cambie nada. Siempre termina;
si la palabra se genera, se reconstruye un árbol de derivación y la derivación más a la izquierda.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .automata import LAMBDA
from .errores import DefinicionInvalida, ErrorTC
from .pila import FINAL, AutomataPila, TransicionAP

VACIAS = {"λ", "ε", "lambda", ""}
_TOKEN = re.compile(r"\[[^\[\]]+\]|<[^<>]+>|\S")


def es_variable(s: str) -> bool:
    return (len(s) == 1 and s.isupper()) or (len(s) > 2 and ((s[0], s[-1]) in (("[", "]"), ("<", ">"))))


def simbolos(texto: str) -> tuple[str, ...]:
    """Divide un lado derecho en símbolos (``a[q0Zq1]B`` → ``('a', '[q0Zq1]', 'B')``)."""
    texto = texto.strip()
    if texto in VACIAS:
        return ()
    return tuple(t for t in _TOKEN.findall(texto) if t not in ("λ", "ε"))


def unir(sec: Iterable[str]) -> str:
    """Escribe una secuencia de símbolos; separa con espacio sólo si hay variables con nombre largo."""
    sec = list(sec)
    if not sec:
        return LAMBDA
    return (" " if any(len(s) > 1 for s in sec) else "").join(sec)


@dataclass(frozen=True)
class Produccion:
    izquierda: str
    derecha: tuple[str, ...]

    @property
    def texto(self) -> str:
        return f"{self.izquierda} → {unir(self.derecha)}"

    def __str__(self) -> str:
        return self.texto


class Gramatica:
    """G = (V, T, P, S) con producciones de una sola variable a la izquierda."""

    def __init__(self, producciones: Iterable, inicial: str | None = None, nombre: str = "") -> None:
        self.producciones: tuple[Produccion, ...] = tuple(
            p if isinstance(p, Produccion) else Produccion(p[0], tuple(p[1])) for p in producciones)
        if not self.producciones:
            raise DefinicionInvalida("Escriba al menos una producción.")
        for p in self.producciones:
            if not es_variable(p.izquierda):
                raise DefinicionInvalida(f"«{p.izquierda}» no es una variable: el lado izquierdo debe ser una sola variable "
                                         "(letra mayúscula o nombre entre corchetes).")
        self.inicial = inicial or self.producciones[0].izquierda
        if not es_variable(self.inicial):
            raise DefinicionInvalida(f"El símbolo inicial «{self.inicial}» no es una variable.")
        self.nombre = nombre
        self._cache: dict[str, dict] = {}

    # -- lectura y escritura ----------------------------------------------------------------
    @classmethod
    def de_texto(cls, texto: str, inicial: str | None = None, nombre: str = "") -> "Gramatica":
        prods = []
        for n, linea in enumerate(texto.splitlines(), 1):
            linea = linea.split("#")[0].strip()
            if not linea:
                continue
            partes = re.split(r"->|→|::=", linea, maxsplit=1)
            if len(partes) != 2:
                raise DefinicionInvalida(f"Renglón {n}: falta la flecha (escriba «S -> aSb | λ»).")
            izq = partes[0].strip()
            if len(simbolos(izq)) != 1 or not es_variable(izq):
                raise DefinicionInvalida(f"Renglón {n}: el lado izquierdo «{izq}» debe ser una sola variable "
                                         "(letra mayúscula o nombre entre corchetes).")
            for alternativa in partes[1].split("|"):
                prods.append(Produccion(izq, simbolos(alternativa)))
        if not prods:
            raise DefinicionInvalida("Escriba al menos una producción.")
        return cls(prods, inicial.strip() if inicial and inicial.strip() else None, nombre)

    def texto(self) -> str:
        renglones = []
        for v in self.variables:
            alts = [unir(p.derecha) for p in self.producciones if p.izquierda == v]
            if alts:
                renglones.append(f"{v} -> " + " | ".join(alts))
        return "\n".join(renglones)

    @classmethod
    def de_jff(cls, ruta: Path) -> "Gramatica":
        raiz = ET.parse(ruta).getroot()
        if (raiz.findtext("type") or "").strip() != "grammar":
            raise DefinicionInvalida(f"{Path(ruta).name} no es una gramática de JFLAP.")
        prods = [Produccion(p.findtext("left").strip(), tuple(p.findtext("right") or ""))
                 for p in raiz.iter("production")]
        return cls(prods, None, Path(ruta).stem)

    def a_jff(self, ruta: Path) -> Path:
        """JFLAP sólo admite variables de una letra; si hay nombres largos, se renombran con letras."""
        g = self.con_letras()[0] if any(len(v) > 1 for v in self.variables) else self
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "grammar"
        # JFLAP toma como inicial la variable de la primera producción
        orden = sorted(g.producciones, key=lambda p: p.izquierda != g.inicial)
        for p in orden:
            e = ET.SubElement(raiz, "production")
            ET.SubElement(e, "left").text = p.izquierda
            d = ET.SubElement(e, "right")
            if p.derecha:
                d.text = "".join(p.derecha)
        ET.indent(raiz, space="  ")
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(raiz).write(ruta, encoding="UTF-8", xml_declaration=True)
        return Path(ruta)

    def con_letras(self) -> tuple["Gramatica", dict[str, str]]:
        """Renombra las variables con letras mayúsculas libres (la inicial pasa a ser S si está libre)."""
        usadas = {v for v in self.variables if len(v) == 1}
        libres = [c for c in "SABCDEFGHIJKLMNOPQRTUVWXYZ" if c not in usadas or c == self.inicial]
        nombres: dict[str, str] = {}
        for v in self.variables:
            if len(v) == 1:
                nombres[v] = v
        for v in self.variables:
            if v not in nombres:
                if not libres:
                    raise ErrorTC("No alcanzan las letras para renombrar las variables.")
                letra = libres.pop(0)
                while letra in nombres.values():
                    letra = libres.pop(0)
                nombres[v] = letra
        prods = [Produccion(nombres[p.izquierda], tuple(nombres.get(s, s) for s in p.derecha)) for p in self.producciones]
        return Gramatica(prods, nombres[self.inicial], self.nombre), nombres

    # -- consultas --------------------------------------------------------------------------
    @property
    def variables(self) -> list[str]:
        vs = [self.inicial]
        for p in self.producciones:
            for s in (p.izquierda, *p.derecha):
                if es_variable(s) and s not in vs:
                    vs.append(s)
        return vs

    @property
    def terminales(self) -> list[str]:
        ts = []
        for p in self.producciones:
            for s in p.derecha:
                if not es_variable(s) and s not in ts:
                    ts.append(s)
        return ts

    def de(self, variable: str) -> list[Produccion]:
        return [p for p in self.producciones if p.izquierda == variable]

    def anulables(self) -> set[str]:
        nul: set[str] = set()
        cambio = True
        while cambio:
            cambio = False
            for p in self.producciones:
                if p.izquierda not in nul and all(s in nul for s in p.derecha):
                    nul.add(p.izquierda)
                    cambio = True
        return nul

    def generadoras(self) -> set[str]:
        gen: set[str] = set()
        cambio = True
        while cambio:
            cambio = False
            for p in self.producciones:
                if p.izquierda not in gen and all(not es_variable(s) or s in gen for s in p.derecha):
                    gen.add(p.izquierda)
                    cambio = True
        return gen

    def alcanzables(self) -> set[str]:
        alc, pila = {self.inicial}, [self.inicial]
        while pila:
            for p in self.de(pila.pop()):
                for s in p.derecha:
                    if es_variable(s) and s not in alc:
                        alc.add(s)
                        pila.append(s)
        return alc

    def longitudes_minimas(self) -> dict[str, int]:
        """Longitud de la palabra más corta que genera cada variable (las que no generan nada no aparecen)."""
        minimo: dict[str, int] = {}
        cambio = True
        while cambio:
            cambio = False
            for p in self.producciones:
                if all(not es_variable(s) or s in minimo for s in p.derecha):
                    largo = sum(minimo.get(s, 1) if es_variable(s) else 1 for s in p.derecha)
                    if largo < minimo.get(p.izquierda, largo + 1):
                        minimo[p.izquierda] = largo
                        cambio = True
        return minimo

    def simplificar(self) -> "Gramatica":
        """Quita los símbolos inútiles: primero los que no generan, luego los inalcanzables."""
        gen = self.generadoras()
        if self.inicial not in gen:
            raise ErrorTC("La gramática no genera ninguna palabra: la variable inicial no genera cadenas terminales.")
        p1 = [p for p in self.producciones if p.izquierda in gen and all(not es_variable(s) or s in gen for s in p.derecha)]
        g1 = Gramatica(p1, self.inicial, self.nombre)
        alc = g1.alcanzables()
        return Gramatica([p for p in p1 if p.izquierda in alc], self.inicial, self.nombre)

    def compactar(self) -> "Gramatica":
        """Simplificación para leerla mejor, sin cambiar el lenguaje (se usa después de quitar los inútiles).

        Repite hasta que no cambie nada:

        * si la variable inicial tiene una sola producción y es otra variable (S → A), A pasa a ser S;
        * una variable distinta de la inicial con una sola producción, que no se menciona a sí misma
          (A → α), se sustituye por α en todos los lados derechos y se borra;
        * se quitan las producciones repetidas.
        """
        prods = list(dict.fromkeys(self.producciones))
        inicial = self.inicial
        cambio = True
        while cambio:
            cambio = False
            de_inicial = [p for p in prods if p.izquierda == inicial]
            if len(de_inicial) == 1 and len(de_inicial[0].derecha) == 1 and es_variable(de_inicial[0].derecha[0]) \
                    and de_inicial[0].derecha[0] != inicial:
                a = de_inicial[0].derecha[0]
                prods = [Produccion(inicial if p.izquierda == a else p.izquierda,
                                    tuple(inicial if x == a else x for x in p.derecha)) for p in prods if p is not de_inicial[0]]
                prods = list(dict.fromkeys(prods))
                cambio = True
                continue
            for v in dict.fromkeys(p.izquierda for p in prods):
                propias = [p for p in prods if p.izquierda == v]
                if v == inicial or len(propias) != 1 or v in propias[0].derecha:
                    continue
                cuerpo = propias[0].derecha
                nuevas = []
                for p in prods:
                    if p is propias[0]:
                        continue
                    derecha = []
                    for x in p.derecha:
                        derecha.extend(cuerpo if x == v else (x,))
                    nuevas.append(Produccion(p.izquierda, tuple(derecha)))
                prods = list(dict.fromkeys(nuevas))
                cambio = True
                break
        return Gramatica(prods, inicial, self.nombre)

    # -- análisis de una palabra ------------------------------------------------------------
    def _tabla(self, w: str) -> dict:
        """Hechos (A, i, j) con A ⇒* w[i:j] y, para cada uno, la producción y las partes que lo prueban."""
        if w in self._cache:
            return self._cache[w]
        n = len(w)
        tabla: dict = {}

        def deriva(x, i, j):
            if not es_variable(x):
                return j == i + 1 and w[i] == x
            return (x, i, j) in tabla

        def secuencia(b, i, j):
            caminos = {i: []}
            for x in b:
                nuevos = {}
                for p, cam in caminos.items():
                    rango = (p + 1,) if not es_variable(x) else range(p, j + 1)
                    for q in rango:
                        if q <= j and q not in nuevos and deriva(x, p, q):
                            nuevos[q] = cam + [(x, p, q)]
                caminos = nuevos
                if not caminos:
                    return None
            return caminos.get(j)

        for largo in range(n + 1):
            for i in range(n - largo + 1):
                j = i + largo
                cambio = True
                while cambio:
                    cambio = False
                    for k, p in enumerate(self.producciones):
                        if (p.izquierda, i, j) in tabla:
                            continue
                        cam = secuencia(p.derecha, i, j)
                        if cam is not None:
                            tabla[(p.izquierda, i, j)] = (k, cam)
                            cambio = True
        self._cache[w] = tabla
        return tabla

    def validar_palabra(self, w: str) -> None:
        fuera = sorted(set(w) - set(self.terminales))
        if fuera:
            raise ErrorTC(f"«{w}» contiene {', '.join(fuera)}, que no es terminal de la gramática.")

    def pertenece(self, w: str) -> bool:
        return (self.inicial, 0, len(w)) in self._tabla(w)

    def arbol(self, w: str):
        """Árbol de derivación ``(símbolo, [hijos])`` o ``None`` si la palabra no se genera."""
        tabla = self._tabla(w)
        if (self.inicial, 0, len(w)) not in tabla:
            return None

        def construir(x, i, j):
            if not es_variable(x):
                return (x, [])
            k, cam = tabla[(x, i, j)]
            hijos = [construir(*h) for h in cam] or [(LAMBDA, [])]
            return (x, hijos, k)

        return construir(self.inicial, 0, len(w))

    def derivacion(self, w: str) -> list[tuple[str, Produccion | None]]:
        """Derivación más a la izquierda: [(forma sentencial, producción aplicada para llegar a ella)]."""
        arbol = self.arbol(w)
        if arbol is None:
            return []
        forma = [arbol]
        pasos = [(unir([arbol[0]]), None)]
        while True:
            idx = [k for k, x in enumerate(forma) if len(x) == 3]
            if not idx:
                break
            k = idx[0]
            nodo = forma[k]
            hijos = [h for h in nodo[1] if h[0] != LAMBDA]
            forma = forma[:k] + hijos + forma[k + 1:]
            pasos.append((unir(x[0] for x in forma), self.producciones[nodo[2]]))
        return pasos

    def analizar(self, w: str) -> "AnalisisGramatica":
        self.validar_palabra(w)
        return AnalisisGramatica(w, self.pertenece(w), self.derivacion(w))

    # -- conversión a autómata de pila ------------------------------------------------------
    def a_automata_pila(self, fondo: str = "Z") -> "ConversionGICAP":
        """Construcción de JFLAP (*Convert CFG to PDA (LL)*), con los mismos estados y transiciones.

        1. **Inicial**: q0 --λ, Z/SZ--> q1 pone la variable inicial sobre el fondo.
        2. **Una por producción** A → β: q1 --λ, A/β--> q1 sustituye la variable de la cima.
        3. **Una por terminal** a: q1 --a, a/λ--> q1 empareja la entrada con la cima.
        4. **Salida**: q1 --λ, Z/λ--> q2 retira el fondo y entra al estado final.

        El AP simula derivaciones más a la izquierda. Al llegar a q2 la pila queda vacía, así que acepta
        el mismo lenguaje por estado final y por pila vacía; se marca *estado final*, como en JFLAP.
        """
        if any(len(v) > 1 for v in self.variables):
            g, nombres = self.con_letras()
        else:
            g, nombres = self, {v: v for v in self.variables}
        if fondo in g.variables or fondo in g.terminales:
            raise ErrorTC(f"El fondo de pila «{fondo}» ya es un símbolo de la gramática; elija otro.")
        pasos: list[PasoConversion] = []
        pasos.append(PasoConversion(1, "inicial", None, TransicionAP("q0", "", fondo, "q1", g.inicial + fondo),
                                    f"pone la variable inicial {g.inicial} sobre el fondo {fondo}"))
        for p in g.producciones:
            pasos.append(PasoConversion(len(pasos) + 1, "produccion", p,
                                        TransicionAP("q1", "", p.izquierda, "q1", "".join(p.derecha)),
                                        f"con {p.izquierda} en la cima, la sustituye por {unir(p.derecha)}"))
        for a in g.terminales:
            pasos.append(PasoConversion(len(pasos) + 1, "terminal", None, TransicionAP("q1", a, a, "q1", ""),
                                        f"lee {a} cuando {a} está en la cima y lo retira"))
        pasos.append(PasoConversion(len(pasos) + 1, "salida", None, TransicionAP("q1", "", fondo, "q2", ""),
                                    f"con el fondo {fondo} en la cima, lo retira y entra al estado final"))
        ap = AutomataPila(["q0", "q1", "q2"], g.terminales, [*g.variables, *g.terminales, fondo], "q0", fondo, ["q2"],
                          [p.transicion for p in pasos], FINAL, f"AP de {self.nombre or 'la gramática'}")
        conversion = ConversionGICAP(self, g, nombres, ap, pasos)
        ap.poda = conversion.poda
        return conversion


@dataclass
class AnalisisGramatica:
    palabra: str
    acepta: bool
    derivacion: list

    def texto(self) -> str:
        if not self.acepta:
            return f"«{self.palabra or LAMBDA}» no se genera."
        return " ⇒ ".join(f for f, _ in self.derivacion)


@dataclass(frozen=True)
class PasoConversion:
    numero: int
    tipo: str                 # "inicial", "produccion", "terminal" o "salida"
    produccion: Produccion | None
    transicion: TransicionAP
    explicacion: str

    @property
    def origen(self) -> str:
        if self.tipo == "produccion":
            return self.produccion.texto
        return {"inicial": "inicio", "terminal": f"terminal {self.transicion.lee}", "salida": "salida"}[self.tipo]


@dataclass
class ConversionGICAP:
    gramatica: Gramatica            # la que escribió el usuario
    usada: Gramatica                # la misma con variables de una letra (la que usa el AP)
    nombres: dict[str, str]
    automata: AutomataPila
    pasos: list[PasoConversion]

    def paso_de(self, transicion: TransicionAP) -> PasoConversion | None:
        return next((p for p in self.pasos if p.transicion == transicion), None)

    def poda(self, conf, palabra: str) -> bool:
        """True si la pila ya exige más símbolos de los que quedan por leer.

        Cada terminal de la pila consumirá un símbolo de la entrada y cada variable A al menos
        ``min|w|`` con A ⇒* w; si la suma pasa de lo pendiente, ninguna continuación acepta. La poda
        no cambia el lenguaje y evita que la recursión izquierda (A → Aα) haga crecer la pila sin fin.
        """
        if not hasattr(self, "_minimos"):
            self._minimos = self.usada.longitudes_minimas()
        fondo = self.automata.fondo
        necesario = 0
        for s in conf.pila:
            if s == fondo:
                continue
            if es_variable(s):
                if s not in self._minimos:          # variable que no genera nada: esa rama no acepta
                    return True
                necesario += self._minimos[s]
            else:
                necesario += 1
        return necesario > len(palabra) - conf.leidos


# ==========================================================================
# Puntaje adicional: de un autómata de pila a una gramática (construcción con ternas [pXq])
# ==========================================================================
@dataclass
class AportacionAP:
    """Producciones que aporta una transición del AP (ya normalizada) en la construcción de ternas."""

    numero: int
    original: TransicionAP | None       # la transición del AP de entrada de la que proviene (None si es auxiliar)
    transicion: TransicionAP            # la transición normalizada: retira exactamente un símbolo
    producciones: list[Produccion]
    motivo: str = ""


@dataclass
class ConversionAPGIC:
    original: AutomataPila
    normalizado: AutomataPila           # acepta por pila vacía y cada transición retira un símbolo
    pasos_normalizacion: list[str]
    iniciales: list[Produccion]         # S → [q0 Z p]
    aportaciones: list[AportacionAP]
    completa: Gramatica                 # todas las producciones de la construcción
    gramatica: Gramatica                # sin símbolos inútiles
    compacta: Gramatica | None = None   # además, sin variables de una sola producción (para leerla)

    @property
    def criterio_explicado(self) -> str:
        return self.pasos_normalizacion[0] if self.pasos_normalizacion else ""


def _simbolo_libre(usados: set[str], preferidos: str = "XYWVUTRQPONMLKJIHGFEDCBA#$%&@") -> str:
    for c in preferidos:
        if c not in usados:
            return c
    raise ErrorTC("No hay un símbolo de pila libre para el fondo nuevo.")


def _estado_libre(usados: set[str], base: str) -> str:
    k = 0
    while f"{base}{k}" in usados:
        k += 1
    return f"{base}{k}"


def ap_a_gramatica(ap: AutomataPila) -> ConversionAPGIC:
    """Convierte un AP en una GIC equivalente (Hopcroft et al., 2007, teoremas 6.11 y 6.14).

    1. **Criterio.** La construcción de ternas produce N(M), lo que el AP acepta por pila vacía. Si
       el AP acepta por estado final, primero se construye uno equivalente por pila vacía: un fondo
       nuevo X₀ debajo de Z (para que el AP original no vacíe la pila por accidente) y, desde cada
       estado final, transiciones λ a un estado que vacía toda la pila.
    2. **Normalización.** Cada transición debe retirar exactamente un símbolo. Una que no retira
       (λ) se reemplaza por una por cada símbolo Y de la pila que retira Y y apila γY; una que retira
       varios se parte en una cadena de transiciones con estados intermedios.
    3. **Ternas.** La variable [pXq] genera las palabras con las que el AP pasa de p a q retirando X
       (y sin tocar lo de abajo). S → [q₀ Z p] para todo estado p; δ(q, a, X) ∋ (r, Y₁…Yₖ) aporta
       [q X rₖ] → a [r Y₁ r₁][r₁ Y₂ r₂]…[rₖ₋₁ Yₖ rₖ] para toda elección de estados r₁…rₖ (si k = 0,
       [q X r] → a).
    4. Se quitan los símbolos inútiles.
    """
    pasos: list[str] = []
    estados = list(ap.estados)
    gamma = set(ap.alfabeto_pila)
    trans: list[tuple[TransicionAP | None, TransicionAP, str]] = [(t, t, "") for t in ap.transiciones]
    inicial, fondo = ap.inicial, ap.fondo

    if ap.criterio == FINAL:
        nuevo_fondo = _simbolo_libre(gamma | set(ap.alfabeto))
        p0 = _estado_libre(set(estados), "p")
        pv = _estado_libre(set(estados) | {p0}, "v")
        auxiliares = [(None, TransicionAP(p0, "", nuevo_fondo, inicial, fondo + nuevo_fondo),
                       f"pone {fondo} sobre el fondo nuevo {nuevo_fondo}")]
        for f in ap.orden(ap.finales):
            for y in sorted(gamma | {nuevo_fondo}):
                auxiliares.append((None, TransicionAP(f, "", y, pv, ""), f"desde el final {f} empieza a vaciar"))
        for y in sorted(gamma | {nuevo_fondo}):
            auxiliares.append((None, TransicionAP(pv, "", y, pv, ""), "vacía la pila"))
        pasos.append(f"El AP acepta por estado final. Se construye uno equivalente por pila vacía: estado inicial nuevo {p0} "
                     f"con fondo nuevo {nuevo_fondo} (debajo de {fondo}, para que el AP original nunca vacíe la pila por su "
                     f"cuenta) y, desde cada estado final, transiciones λ a {pv}, que retira todo lo que quede.")
        trans = auxiliares[:1] + trans + auxiliares[1:]
        estados = [p0, *estados, pv]
        gamma |= {nuevo_fondo}
        inicial, fondo = p0, nuevo_fondo
    else:
        pasos.append("El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.")

    normalizadas: list[tuple[TransicionAP | None, TransicionAP, str]] = []
    for original, t, motivo in trans:
        if t.retira == "":
            for y in sorted(gamma):
                normalizadas.append((original, TransicionAP(t.origen, t.lee, y, t.destino, t.apila + y),
                                     (motivo + "; " if motivo else "") + f"no retiraba nada: retira {y} y lo vuelve a apilar"))
        elif len(t.retira) > 1:
            actual = t.origen
            for k, y in enumerate(t.retira):
                ultimo = k == len(t.retira) - 1
                siguiente = t.destino if ultimo else _estado_libre(set(estados), "r")
                if not ultimo:
                    estados.append(siguiente)
                normalizadas.append((original, TransicionAP(actual, t.lee if k == 0 else "", y, siguiente,
                                                            t.apila if ultimo else ""),
                                     f"retiraba {t.retira}: se parte en una transición por símbolo"))
                actual = siguiente
        else:
            normalizadas.append((original, t, motivo))
    if any("no retiraba" in m or "se parte" in m for _, _, m in normalizadas):
        pasos.append("Se normalizaron las transiciones para que cada una retire exactamente un símbolo.")

    normal = AutomataPila(estados, ap.alfabeto, gamma, inicial, fondo, [], [t for _, t, _ in normalizadas],
                          "vacia", f"{ap.nombre} (pila vacía, normalizado)")

    def var(p, x, q):
        return f"[{p}{x}{q}]"

    iniciales = [Produccion("S", (var(inicial, fondo, p),)) for p in estados]
    aportaciones = []
    for k, (original, t, motivo) in enumerate(normalizadas, 1):
        prods = []
        lee = (t.lee,) if t.lee else ()
        n = len(t.apila)
        if n == 0:
            prods.append(Produccion(var(t.origen, t.retira, t.destino), lee))
        else:
            from itertools import product as _producto
            for elegidos in _producto(estados, repeat=n):
                cuerpo, actual = [], t.destino
                for y, r in zip(t.apila, elegidos):
                    cuerpo.append(var(actual, y, r))
                    actual = r
                prods.append(Produccion(var(t.origen, t.retira, elegidos[-1]), lee + tuple(cuerpo)))
        aportaciones.append(AportacionAP(k, original, t, prods, motivo))
    completa = Gramatica(iniciales + [p for a in aportaciones for p in a.producciones], "S", f"GIC de {ap.nombre}")
    simple = completa.simplificar()
    return ConversionAPGIC(ap, normal, pasos, iniciales, aportaciones, completa, simple, simple.compactar())
