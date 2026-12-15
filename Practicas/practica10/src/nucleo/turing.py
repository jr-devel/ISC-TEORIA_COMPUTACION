"""Máquinas de Turing (Práctica 8): definición, validación, simulación paso a paso y reporte por lotes.

Notación de Hopcroft, Motwani y Ullman (2007, cap. 8): M = (Q, Σ, Γ, δ, q₀, B, F). El blanco B está en
Γ pero no en Σ y la cabeza empieza sobre el primer símbolo de la entrada. δ(q, X) = (p, Y, D): en q
leyendo X, escribe Y, mueve la cabeza a la izquierda (L) o a la derecha (R) y pasa a p.

* La máquina **se detiene** cuando no hay transición para el estado y el símbolo leído, o cuando entra a
  un estado de aceptación (Hopcroft et al., 2007, §8.2.6, y así lo hace JFLAP). **Acepta** si se detiene
  en un estado de aceptación y **rechaza** si se detiene en uno que no lo es.
* Una máquina puede no detenerse; por eso la simulación tiene un límite de pasos y, si se alcanza, el
  resultado es **inconcluso**, no rechazo.
* La cinta es infinita en ambos sentidos: crece hacia la izquierda o la derecha cuando la cabeza llega
  a celdas en blanco.
* Formato de una transición: ``q0, a > q1, X, R`` (``B`` es el blanco). Con varias cintas, los símbolos y
  los movimientos de cada cinta se separan con ``|``: ``q0, a|B > q0, a|a, R|R``.
* Comodín de JFLAP (Práctica 9): ``~`` en lo que se lee coincide con cualquier símbolo, incluido el blanco, y
  ``~`` en lo que se escribe deja el símbolo como estaba. La MTU de cuatro cintas lo usa en casi todas sus
  transiciones. Dos transiciones del mismo estado no pueden coincidir con la misma combinación de símbolos.
"""

from __future__ import annotations

import csv
import io
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .errores import DefinicionInvalida, ErrorTC

BLANCO = "□"                    # como lo dibuja JFLAP; en el texto de las transiciones se escribe B
COMODIN = "~"                   # comodín de JFLAP: cualquier símbolo (al leer) o el mismo símbolo (al escribir)
MOVIMIENTOS = ("L", "R")
ACEPTA, RECHAZA, INCONCLUSO = "acepta", "rechaza", "inconcluso"


def mostrar(s: str) -> str:
    return "B" if s == BLANCO else s


@dataclass(frozen=True, order=True)
class TransicionMT:
    origen: str
    lee: tuple[str, ...]
    destino: str
    escribe: tuple[str, ...]
    mueve: tuple[str, ...]

    @property
    def simbolo(self) -> str:
        return "|".join(self.lee)

    @property
    def etiqueta(self) -> str:
        """Como en JFLAP: «leído ; escrito, movimiento» (con varias cintas, separados por |)."""
        return f"{'|'.join(self.lee)} ; {'|'.join(self.escribe)}, {'|'.join(self.mueve)}"

    @property
    def texto(self) -> str:
        return (f"{self.origen}, {'|'.join(map(mostrar, self.lee))} > {self.destino}, "
                f"{'|'.join(map(mostrar, self.escribe))}, {'|'.join(self.mueve)}")

    def __str__(self) -> str:
        return self.texto


# ==========================================================================
# Cinta
# ==========================================================================
@dataclass(frozen=True)
class Cinta:
    """Contenido inmutable de una cinta: ``celdas[0]`` es la posición ``inicio`` (puede ser negativa)."""

    celdas: str = ""
    inicio: int = 0

    def leer(self, i: int) -> str:
        k = i - self.inicio
        return self.celdas[k] if 0 <= k < len(self.celdas) else BLANCO

    def escribir(self, i: int, s: str) -> "Cinta":
        celdas, inicio = self.celdas, self.inicio
        if not celdas:
            celdas, inicio = BLANCO, i
        if i < inicio:                                   # crece hacia la izquierda
            celdas, inicio = BLANCO * (inicio - i) + celdas, i
        elif i >= inicio + len(celdas):                  # crece hacia la derecha
            celdas = celdas + BLANCO * (i - inicio - len(celdas) + 1)
        k = i - inicio
        return Cinta(celdas[:k] + s + celdas[k + 1:], inicio)

    def extender(self, i: int) -> "Cinta":
        """La cinta visible incluye la celda de la cabeza aunque esté en blanco."""
        return self.escribir(i, self.leer(i))

    @property
    def contenido(self) -> str:
        """Lo escrito, sin los blancos de los extremos (el blanco se muestra como □)."""
        return self.celdas.strip(BLANCO)

    @property
    def rango(self) -> tuple[int, int]:
        """Posiciones de la primera y la última celda no blanca (o (0, -1) si está vacía)."""
        izq = len(self.celdas) - len(self.celdas.lstrip(BLANCO))
        der = len(self.celdas.rstrip(BLANCO))
        if der <= izq:
            return 0, -1
        return self.inicio + izq, self.inicio + der - 1


@dataclass(frozen=True)
class ConfiguracionMT:
    estado: str
    cintas: tuple[Cinta, ...]
    cabezas: tuple[int, ...]

    def leidos(self) -> tuple[str, ...]:
        return tuple(c.leer(h) for c, h in zip(self.cintas, self.cabezas))

    def di(self, cinta: int = 0) -> str:
        """Descripción instantánea X₁⋯Xᵢ₋₁ q Xᵢ⋯Xₙ: sin los blancos de los extremos, salvo los que hay entre
        lo escrito y la cabeza (y la celda de la cabeza, que siempre se muestra)."""
        c, h = self.cintas[cinta], self.cabezas[cinta]
        a, b = c.rango
        if b < a:
            a = b = h
        a, b = min(a, h), max(b, h)
        izq = "".join(c.leer(i) for i in range(a, h))
        der = "".join(c.leer(i) for i in range(h, b + 1))
        return f"{izq} {self.estado} {der}".strip()


# ==========================================================================
# Máquina
# ==========================================================================
class MaquinaTuring:
    def __init__(self, estados: Iterable[str], alfabeto: Iterable[str], alfabeto_cinta: Iterable[str], blanco: str,
                 inicial: str, finales: Iterable[str], transiciones: Iterable[TransicionMT], cintas: int = 1,
                 nombre: str = "", posiciones: dict | None = None, permitir_s: bool = False) -> None:
        self.estados = tuple(dict.fromkeys(estados))
        self.alfabeto = tuple(sorted(set(alfabeto)))
        self.blanco = blanco
        self.alfabeto_cinta = tuple(sorted((set(alfabeto_cinta) | set(self.alfabeto) | {blanco}) - {COMODIN},
                                           key=lambda s: (s == blanco, s)))
        self.inicial = inicial
        self.finales = frozenset(finales)
        self.cintas = cintas
        self.nombre = nombre
        self.posiciones = dict(posiciones or {})
        self.permitir_s = permitir_s
        self.transiciones = tuple(transiciones)
        self.delta: dict[tuple[str, tuple[str, ...]], TransicionMT] = {}
        self.comodines: dict[str, list[TransicionMT]] = {}      # transiciones que leen ~ en alguna cinta
        self._validar()

    # -- validación ------------------------------------------------------------------------
    def _validar(self) -> None:
        if not self.estados:
            raise DefinicionInvalida("Defina al menos un estado.")
        if self.inicial not in self.estados:
            raise DefinicionInvalida(f"El estado inicial «{self.inicial}» no está en Q.")
        fuera = self.finales - set(self.estados)
        if fuera:
            raise DefinicionInvalida(f"Estados de aceptación que no están en Q: {', '.join(sorted(fuera))}.")
        if self.blanco in self.alfabeto:
            raise DefinicionInvalida(f"El blanco {mostrar(self.blanco)} no puede pertenecer al alfabeto de entrada Σ.")
        gamma = set(self.alfabeto_cinta)
        permitidos = set(MOVIMIENTOS) | ({"S"} if self.permitir_s else set())
        for t in self.transiciones:
            for q in (t.origen, t.destino):
                if q not in self.estados:
                    raise DefinicionInvalida(f"«{t}»: el estado {q} no está en Q.")
            if not (len(t.lee) == len(t.escribe) == len(t.mueve) == self.cintas):
                raise DefinicionInvalida(f"«{t}»: se esperaban {self.cintas} cinta(s).")
            for s in t.lee + t.escribe:
                if s not in gamma and s != COMODIN:
                    raise DefinicionInvalida(f"«{t}»: el símbolo {mostrar(s)} no está en el alfabeto de cinta Γ.")
            for d in t.mueve:
                if d not in permitidos:
                    raise DefinicionInvalida(f"«{t}»: el movimiento debe ser L o R (no {d}).")
            clave = (t.origen, t.lee)
            if clave in self.delta:
                raise DefinicionInvalida(f"Hay dos transiciones para el estado {t.origen} con {'|'.join(map(mostrar, t.lee))}: "
                                         "la máquina debe ser determinista.")
            self.delta[clave] = t
            if COMODIN in t.lee:
                self.comodines.setdefault(t.origen, []).append(t)
        # con comodines, dos transiciones del mismo estado no deben poder aplicarse a la vez
        for q, con in self.comodines.items():
            for t in con:
                for u in self.transiciones:
                    if u is not t and u.origen == q and all(a == b or COMODIN in (a, b) for a, b in zip(t.lee, u.lee)):
                        raise DefinicionInvalida(f"Las transiciones «{t}» y «{u}» se aplican al mismo símbolo: "
                                                 "la máquina debe ser determinista.")

    # -- consultas -------------------------------------------------------------------------
    @property
    def aristas(self) -> tuple[TransicionMT, ...]:
        return self.transiciones

    def orden(self, estados: Iterable[str]) -> list[str]:
        rango = {q: i for i, q in enumerate(self.estados)}
        return sorted(estados, key=lambda q: rango.get(q, len(rango)))

    def tupla(self) -> list[str]:
        return [f"Q = {{{', '.join(self.estados)}}}", f"Σ = {{{', '.join(self.alfabeto)}}}",
                f"Γ = {{{', '.join(self.alfabeto_cinta)}}}", f"q₀ = {self.inicial}", f"B = {self.blanco}",
                f"F = {{{', '.join(self.orden(self.finales))}}}" if self.finales else "F = ∅"]

    def tabla(self) -> tuple[list[str], list[list[str]]]:
        """δ como tabla: una fila por estado y una columna por símbolo de cinta (sólo para una cinta)."""
        columnas = list(self.alfabeto_cinta)
        filas = []
        for q in self.estados:
            marca = ("→" if q == self.inicial else "") + ("*" if q in self.finales else "")
            fila = [f"{marca}{q}"]
            for x in columnas:
                t = self.delta.get((q, (x,)))
                fila.append(f"({t.destino}, {t.escribe[0]}, {t.mueve[0]})" if t else "—")
            filas.append(fila)
        return ["δ", *columnas], filas

    # -- formatos --------------------------------------------------------------------------
    @classmethod
    def de_texto(cls, texto: str, inicial: str, finales: Iterable[str], alfabeto: Iterable[str] | None = None,
                 alfabeto_cinta: Iterable[str] = (), blanco: str = "B", nombre: str = "",
                 permitir_s: bool = False) -> "MaquinaTuring":
        """Una transición por renglón: ``q0, a > q1, X, R``. ``B`` (o el blanco indicado) es el blanco.

        Si no se da Σ, se toma como los símbolos que se leen desde el estado inicial (sin el blanco).
        """
        def simbolo(s: str) -> str:
            s = s.strip()
            if not s:
                raise DefinicionInvalida("Falta un símbolo.")
            return BLANCO if s in (blanco, BLANCO) else s

        transiciones, estados, cintas = [], [inicial.strip()], None
        for n, linea in enumerate(texto.splitlines(), 1):
            linea = linea.strip()            # sin comentarios: # puede ser un símbolo de cinta
            if not linea:
                continue
            try:
                izq, der = linea.split(">")
                q, x = [c.strip() for c in izq.split(",")]
                p, y, d = [c.strip() for c in der.split(",")]
            except ValueError:
                raise DefinicionInvalida(f"Renglón {n}: use el formato «q0, a > q1, X, R».") from None
            lee = tuple(simbolo(s) for s in x.split("|"))
            escribe = tuple(simbolo(s) for s in y.split("|"))
            mueve = tuple(m.strip().upper() for m in d.split("|"))
            if cintas is None:
                cintas = len(lee)
            if not (len(lee) == len(escribe) == len(mueve) == cintas):
                raise DefinicionInvalida(f"Renglón {n}: todas las transiciones deben tener {cintas} cinta(s).")
            transiciones.append(TransicionMT(q, lee, p, escribe, mueve))
            for e in (q, p):
                if e not in estados:
                    estados.append(e)
        finales = [f.strip() for f in finales if f.strip()]
        for f in finales:
            if f not in estados:
                estados.append(f)
        gamma = ({s for t in transiciones for s in t.lee + t.escribe} | {BLANCO} | set(alfabeto_cinta)) - {COMODIN}
        if alfabeto is None:
            alfabeto = {t.lee[0] for t in transiciones if t.origen == inicial} - {BLANCO, COMODIN}
        return cls(estados, [a for a in alfabeto if a], gamma, BLANCO, inicial.strip(), finales, transiciones,
                   cintas or 1, nombre, permitir_s=permitir_s)

    def texto(self) -> str:
        return "\n".join(t.texto for t in self.transiciones)

    @classmethod
    def de_jff(cls, ruta: Path, alfabeto: Iterable[str] | None = None) -> "MaquinaTuring":
        """Lee una MT de JFLAP (de una o varias cintas). Un movimiento S se conserva (``permitir_s``);
        para usarla sólo con L y R, aplique :meth:`sin_movimiento_s`."""
        raiz = ET.parse(ruta).getroot()
        if (raiz.findtext("type") or "").strip() != "turing":
            raise DefinicionInvalida(f"{Path(ruta).name} no es una máquina de Turing de JFLAP.")
        cintas = int(raiz.findtext("tapes") or 1)
        aut = raiz.find("automaton") if raiz.find("automaton") is not None else raiz
        ids, estados, finales, inicial, pos = {}, [], [], None, {}
        for s in list(aut.findall("state")) + list(aut.findall("block")):
            nombre = s.get("name") or s.get("id")
            ids[s.get("id")] = nombre
            estados.append(nombre)
            pos[nombre] = (float(s.findtext("x") or 0), float(s.findtext("y") or 0))
            if s.find("initial") is not None:
                inicial = nombre
            if s.find("final") is not None:
                finales.append(nombre)
        transiciones = []
        for t in aut.findall("transition"):
            def campos(etq):
                nodos = t.findall(etq)
                if cintas > 1:
                    nodos = sorted(nodos, key=lambda e: int(e.get("tape", 1)))
                return tuple((e.text or "").strip() or (BLANCO if etq != "move" else "S") for e in nodos)
            transiciones.append(TransicionMT(ids[t.findtext("from")], campos("read"), ids[t.findtext("to")],
                                             campos("write"), campos("move")))
        if inicial is None:
            raise DefinicionInvalida("El archivo no tiene estado inicial.")
        gamma = {s for t in transiciones for s in t.lee + t.escribe} | {BLANCO}
        if alfabeto is None:
            alfabeto = {t.lee[0] for t in transiciones if t.origen == inicial} - {BLANCO, COMODIN}
        return cls(estados, alfabeto, gamma, BLANCO, inicial, finales, transiciones, cintas, Path(ruta).stem, pos,
                   permitir_s=True)

    def a_jff(self, ruta: Path) -> Path:
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "turing"
        if self.cintas > 1:
            ET.SubElement(raiz, "tapes").text = str(self.cintas)
        aut = ET.SubElement(raiz, "automaton")
        ids = {q: str(i) for i, q in enumerate(self.estados)}
        for i, q in enumerate(self.estados):
            # JFLAP 7.1 guarda los estados de una MT de una cinta como «block» y los de varias como «state»
            if self.cintas == 1:
                s = ET.SubElement(aut, "block", id=ids[q], name=q)
                ET.SubElement(s, "tag").text = "Machine0"
            else:
                s = ET.SubElement(aut, "state", id=ids[q], name=q)
            x, y = self.posiciones.get(q, (100.0 + 150 * i, 200.0))
            ET.SubElement(s, "x").text = f"{x:.1f}"
            ET.SubElement(s, "y").text = f"{y:.1f}"
            if q == self.inicial:
                ET.SubElement(s, "initial")
            if q in self.finales:
                ET.SubElement(s, "final")
        for t in self.transiciones:
            e = ET.SubElement(aut, "transition")
            ET.SubElement(e, "from").text = ids[t.origen]
            ET.SubElement(e, "to").text = ids[t.destino]
            for k in range(self.cintas):
                atributos = {"tape": str(k + 1)} if self.cintas > 1 else {}
                for etq, val in (("read", t.lee[k]), ("write", t.escribe[k]), ("move", t.mueve[k])):
                    n = ET.SubElement(e, etq, **atributos)
                    if etq == "move" or val != BLANCO:
                        n.text = val
        ET.indent(raiz, space="  ")
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(raiz).write(ruta, encoding="UTF-8", xml_declaration=True)
        return Path(ruta)

    def usa_s(self) -> bool:
        return any("S" in t.mueve for t in self.transiciones)

    def sin_movimiento_s(self) -> "MaquinaTuring":
        """Equivalente sólo con L y R (una cinta): δ(q, X) = (p, Y, S) se cambia por δ(q, X) = (p', Y, R) y,
        para todo símbolo Z, δ(p', Z) = (p, Z, L): la cabeza va a la derecha y regresa sin cambiar nada."""
        if self.cintas != 1:
            raise ErrorTC("La eliminación de S está implementada para máquinas de una cinta.")
        if not self.usa_s():
            return self
        nuevas, estados = [], list(self.estados)
        auxiliares: dict[str, str] = {}
        for t in self.transiciones:
            if t.mueve == ("S",):
                aux = auxiliares.get(t.destino)
                if aux is None:
                    aux = f"{t.destino}'"
                    while aux in estados:
                        aux += "'"
                    auxiliares[t.destino] = aux
                    estados.append(aux)
                    for z in self.alfabeto_cinta:
                        nuevas.append(TransicionMT(aux, (z,), t.destino, (z,), ("L",)))
                nuevas.append(TransicionMT(t.origen, t.lee, aux, t.escribe, ("R",)))
            else:
                nuevas.append(t)
        # las de los estados auxiliares van al final, en el orden en que se crearon
        nuevas.sort(key=lambda t: t.origen in auxiliares.values())
        return MaquinaTuring(estados, self.alfabeto, self.alfabeto_cinta, self.blanco, self.inicial, self.finales,
                             nuevas, 1, self.nombre, self.posiciones)

    # -- dinámica --------------------------------------------------------------------------
    def inicio(self, palabra: str | Iterable[str]) -> ConfiguracionMT:
        entradas = [palabra] if isinstance(palabra, str) else list(palabra)
        entradas += [""] * (self.cintas - len(entradas))
        for w in entradas[:1]:
            fuera = sorted(set(w) - set(self.alfabeto))
            if fuera:
                raise ErrorTC(f"«{w}» contiene {', '.join(fuera)}, que no está en Σ = {{{', '.join(self.alfabeto)}}}.")
        return ConfiguracionMT(self.inicial, tuple(Cinta(w, 0) for w in entradas), (0,) * self.cintas)

    def transicion(self, c: ConfiguracionMT) -> TransicionMT | None:
        if c.estado in self.finales:
            return None
        leidos = c.leidos()
        t = self.delta.get((c.estado, leidos))
        if t is None:
            for u in self.comodines.get(c.estado, ()):
                if all(a == COMODIN or a == x for a, x in zip(u.lee, leidos)):
                    return u
        return t

    def mover(self, c: ConfiguracionMT, t: TransicionMT) -> ConfiguracionMT:
        cintas, cabezas = [], []
        for cinta, h, y, d in zip(c.cintas, c.cabezas, t.escribe, t.mueve):
            if y != COMODIN:
                cinta = cinta.escribir(h, y)
            h += {"L": -1, "R": 1, "S": 0}[d]
            cintas.append(cinta)
            cabezas.append(h)
        return ConfiguracionMT(t.destino, tuple(cintas), tuple(cabezas))

    def correr(self, palabra, limite: int = 10000) -> "ResultadoMT":
        s = SimulacionMT(self, palabra, limite, guardar=False)
        s.completar()
        return s.resultado()

    def acepta(self, palabra, limite: int = 10000) -> bool:
        return self.correr(palabra, limite).resultado == ACEPTA

    def __repr__(self) -> str:
        return f"MaquinaTuring({self.nombre or 'sin nombre'}, {len(self.estados)} estados, {len(self.transiciones)} transiciones)"


@dataclass
class ResultadoMT:
    palabra: str
    resultado: str
    pasos: int
    final: ConfiguracionMT

    @property
    def cintas(self) -> list[str]:
        return [c.contenido for c in self.final.cintas]


class SimulacionMT:
    """Simulación paso a paso, con retroceso. Guarda las configuraciones (o sólo la última si ``guardar`` es False)."""

    def __init__(self, maquina: MaquinaTuring, palabra, limite: int = 10000, guardar: bool = True) -> None:
        self.maquina = maquina
        self.palabra = palabra if isinstance(palabra, str) else "|".join(palabra)
        self.limite = limite
        self.guardar = guardar
        inicial = maquina.inicio(palabra)
        self.configuraciones: list[ConfiguracionMT] = [inicial]
        self.usadas: list[TransicionMT | None] = [None]
        self.indice = 0
        self._pasos = 0

    @property
    def actual(self) -> ConfiguracionMT:
        return self.configuraciones[self.indice if self.guardar else -1]

    @property
    def pasos(self) -> int:
        return self.indice if self.guardar else self._pasos

    @property
    def usada(self) -> TransicionMT | None:
        """Transición con la que se llegó a la configuración actual."""
        return self.usadas[self.indice] if self.guardar else None

    def _ultima(self) -> ConfiguracionMT:
        return self.configuraciones[-1]

    @property
    def detenida(self) -> bool:
        """La configuración más avanzada calculada ya no tiene transición."""
        return self.maquina.transicion(self._ultima()) is None

    def _calcular(self) -> bool:
        c = self._ultima()
        t = self.maquina.transicion(c)
        if t is None or self._pasos >= self.limite:
            return False
        d = self.maquina.mover(c, t)
        self._pasos += 1
        if self.guardar:
            self.configuraciones.append(d)
            self.usadas.append(t)
        else:
            self.configuraciones[-1] = d
        return True

    def avanzar(self) -> ConfiguracionMT:
        if self.guardar and self.indice < len(self.configuraciones) - 1:
            self.indice += 1
        elif self._calcular():
            if self.guardar:
                self.indice += 1
        elif self.detenida:
            raise ErrorTC("La máquina ya se detuvo.")
        else:
            raise ErrorTC(f"Se alcanzó el límite de {self.limite} pasos.")
        return self.actual

    def retroceder(self) -> ConfiguracionMT:
        if not self.guardar:
            raise ErrorTC("Esta simulación no guarda las configuraciones anteriores.")
        if self.indice > 0:
            self.indice -= 1
        return self.actual

    def ir(self, indice: int) -> ConfiguracionMT:
        while self.guardar and indice > len(self.configuraciones) - 1 and self._calcular():
            pass
        self.indice = max(0, min(indice, len(self.configuraciones) - 1))
        return self.actual

    def completar(self) -> ConfiguracionMT:
        while self._calcular():
            pass
        if self.guardar:
            self.indice = len(self.configuraciones) - 1
        return self.actual

    @property
    def al_final(self) -> bool:
        """Estamos en la última configuración y ya no se puede avanzar (se detuvo o se llegó al límite)."""
        ultima = not self.guardar or self.indice == len(self.configuraciones) - 1
        return ultima and (self.detenida or self._pasos >= self.limite)

    def veredicto(self) -> str | None:
        if not self.al_final:
            return None
        c = self._ultima()
        if not self.detenida:
            return INCONCLUSO
        return ACEPTA if c.estado in self.maquina.finales else RECHAZA

    def resultado(self) -> ResultadoMT:
        self.completar()
        return ResultadoMT(self.palabra, self.veredicto(), self._pasos, self._ultima())

    def descripciones(self, cinta: int = 0) -> list[str]:
        return [c.di(cinta) for c in self.configuraciones[: self.indice + 1]]


# ==========================================================================
# Reporte por lotes
# ==========================================================================
@dataclass
class ReporteMT:
    maquina: MaquinaTuring
    filas: list[ResultadoMT] = field(default_factory=list)
    limite: int = 10000

    def resumen(self) -> dict[str, int]:
        cuenta = {ACEPTA: 0, RECHAZA: 0, INCONCLUSO: 0}
        for f in self.filas:
            cuenta[f.resultado] += 1
        return cuenta

    def markdown(self) -> str:
        r = self.resumen()
        lineas = [f"# Reporte de {self.maquina.nombre or 'la máquina de Turing'}", "",
                  f"Límite de pasos: {self.limite}. Aceptadas: {r[ACEPTA]}, rechazadas: {r[RECHAZA]}, inconclusas: {r[INCONCLUSO]}.", "",
                  "| Cadena | Resultado | Pasos | Cinta final |", "|---|---|---:|---|"]
        for f in self.filas:
            lineas.append(f"| {f.palabra or 'λ'} | {f.resultado} | {f.pasos} | {' / '.join(c or 'vacía' for c in f.cintas)} |")
        return "\n".join(lineas) + "\n"

    def csv(self) -> str:
        salida = io.StringIO()
        w = csv.writer(salida)
        w.writerow(["cadena", "resultado", "pasos", "cinta_final"])
        for f in self.filas:
            w.writerow([f.palabra or "λ", f.resultado, f.pasos, " / ".join(f.cintas)])
        return salida.getvalue()


def procesar_lote(maquina: MaquinaTuring, cadenas: Iterable[str], limite: int = 10000) -> ReporteMT:
    return ReporteMT(maquina, [maquina.correr(w, limite) for w in cadenas], limite)
