"""Autómatas de pila (Práctica 6): definición, exploración de configuraciones y simulación paso a paso.

Convenciones (las de JFLAP y del curso):

* Una transición ``a, X/γ`` lee ``a`` (o nada si es λ), retira la cadena ``X`` del tope (o nada si es
  λ) y apila ``γ`` con su primer símbolo como nuevo tope.
* La pila se escribe como cadena con el tope a la **izquierda**; empieza con el símbolo inicial ``Z``.
* Criterios de aceptación: **estado final** (consumir toda la entrada y terminar en un estado de
  aceptación, con cualquier pila) o **pila vacía** (consumir toda la entrada y dejar la pila vacía).
* Es no determinista: una palabra se acepta si al menos un recorrido cumple el criterio. Como un
  autómata con transiciones λ puede tener recorridos infinitos, la exploración tiene un límite; si
  se alcanza sin haber aceptado, el resultado es **inconcluso**, no un rechazo.
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .automata import LAMBDA
from .errores import DefinicionInvalida, ErrorTC

FINAL = "final"
VACIA = "vacia"
CRITERIOS = {FINAL: "estado final", VACIA: "pila vacía"}


def _texto(s: str) -> str:
    return s if s else LAMBDA


# ==========================================================================
# Definición
# ==========================================================================
@dataclass(frozen=True, order=True)
class TransicionAP:
    origen: str
    lee: str           # "" = λ (no lee)
    retira: str        # "" = λ (no retira)
    destino: str
    apila: str         # "" = λ (no apila); el primer símbolo queda en el tope

    @property
    def simbolo(self) -> str:
        """Para el dibujo y la colocación de los estados (lo que se lee)."""
        return self.lee

    @property
    def es_lambda(self) -> bool:
        return self.lee == ""

    @property
    def etiqueta(self) -> str:
        return f"{_texto(self.lee)}, {_texto(self.retira)}/{_texto(self.apila)}"

    def __str__(self) -> str:
        return f"δ({self.origen}, {_texto(self.lee)}, {_texto(self.retira)}) ∋ ({self.destino}, {_texto(self.apila)})"


@dataclass(frozen=True, order=True)
class Configuracion:
    """Descripción instantánea (estado, entrada pendiente, pila); ``leidos`` es cuánto se ha consumido."""

    estado: str
    leidos: int
    pila: str

    def pendiente(self, palabra: str) -> str:
        return palabra[self.leidos:]

    @property
    def tope(self) -> str:
        return self.pila[:1]

    def texto(self, palabra: str) -> str:
        return f"({self.estado}, {_texto(self.pendiente(palabra))}, {_texto(self.pila)})"


class AutomataPila:
    """M = (Q, Σ, Γ, δ, q₀, Z, F) con criterio de aceptación por estado final o por pila vacía."""

    def __init__(self, estados: Iterable[str], alfabeto: Iterable[str], alfabeto_pila: Iterable[str],
                 inicial: str, fondo: str, finales: Iterable[str], transiciones: Iterable,
                 criterio: str = FINAL, nombre: str = "", posiciones: dict | None = None) -> None:
        self._estados = tuple(dict.fromkeys(e.strip() for e in estados if e.strip()))
        self._alfabeto = tuple(sorted(set(alfabeto)))
        self._pila = tuple(sorted(set(alfabeto_pila) | {fondo}))
        self._inicial = inicial
        self._fondo = fondo
        self._finales = frozenset(finales)
        self.criterio = criterio
        self.nombre = nombre
        self._trans = tuple(t if isinstance(t, TransicionAP) else TransicionAP(*t) for t in transiciones)
        self.posiciones = dict(posiciones or {})
        # Poda opcional: función (configuración, palabra) -> True si desde ahí es imposible aceptar.
        # La usa el AP que se obtiene de una gramática (Práctica 7); por omisión no se poda nada.
        self.poda = None
        self._validar()

    # -- validación -------------------------------------------------------------------------
    def _validar(self) -> None:
        if not self._estados:
            raise DefinicionInvalida("Defina al menos un estado.")
        if self._inicial not in self._estados:
            raise DefinicionInvalida(f"El estado inicial «{self._inicial}» no está en Q.")
        if len(self._fondo) != 1:
            raise DefinicionInvalida("El símbolo inicial de la pila debe ser un solo carácter.")
        fuera = self._finales - set(self._estados)
        if fuera:
            raise DefinicionInvalida(f"Estados finales que no están en Q: {', '.join(sorted(fuera))}.")
        if self.criterio not in CRITERIOS:
            raise DefinicionInvalida("El criterio de aceptación debe ser «final» o «vacia».")
        for t in self._trans:
            for q in (t.origen, t.destino):
                if q not in self._estados:
                    raise DefinicionInvalida(f"{t}: el estado «{q}» no está en Q.")
            if len(t.lee) > 1:
                raise DefinicionInvalida(f"{t}: se lee a lo más un símbolo.")
            if t.lee and t.lee not in self._alfabeto:
                raise DefinicionInvalida(f"{t}: «{t.lee}» no está en Σ = {{{', '.join(self._alfabeto)}}}.")
            for s in t.retira + t.apila:
                if s not in self._pila:
                    raise DefinicionInvalida(f"{t}: «{s}» no está en el alfabeto de la pila Γ.")

    # -- consultas ----------------------------------------------------------------------------
    @property
    def estados(self) -> tuple[str, ...]:
        return self._estados

    @property
    def alfabeto(self) -> tuple[str, ...]:
        return self._alfabeto

    @property
    def alfabeto_pila(self) -> tuple[str, ...]:
        return self._pila

    @property
    def inicial(self) -> str:
        return self._inicial

    @property
    def fondo(self) -> str:
        return self._fondo

    @property
    def finales(self) -> frozenset[str]:
        return self._finales

    @property
    def transiciones(self) -> tuple[TransicionAP, ...]:
        return self._trans

    @property
    def aristas(self) -> tuple[TransicionAP, ...]:
        """Mismo nombre que en los autómatas finitos, para reutilizar el dibujo de la Práctica 5."""
        return self._trans

    @property
    def tipo(self) -> str:
        return "APD" if self.es_determinista() else "APND"

    def orden(self, estados: Iterable[str]) -> list[str]:
        rango = {q: i for i, q in enumerate(self._estados)}
        return sorted(estados, key=lambda q: rango.get(q, len(rango)))

    def es_determinista(self) -> bool:
        """Condiciones de Hopcroft et al. (2007, §6.4.1) generalizadas a retiros de cadenas."""
        for i, t in enumerate(self._trans):
            for u in self._trans[i + 1:]:
                if t.origen != u.origen:
                    continue
                tope = t.retira.startswith(u.retira) or u.retira.startswith(t.retira)
                if tope and (t.lee == u.lee or not t.lee or not u.lee):
                    return False
        return True

    def quintupla(self) -> list[str]:
        return [f"Q = {{{', '.join(self._estados)}}}", f"Σ = {{{', '.join(self._alfabeto)}}}",
                f"Γ = {{{', '.join(self._pila)}}}", f"q₀ = {self._inicial}", f"Z = {self._fondo}",
                f"F = {{{', '.join(self.orden(self._finales))}}}",
                f"Aceptación por {CRITERIOS[self.criterio]}"]

    # -- dinámica -----------------------------------------------------------------------------
    def inicio(self) -> Configuracion:
        return Configuracion(self._inicial, 0, self._fondo)

    def aplicables(self, conf: Configuracion, palabra: str) -> list[TransicionAP]:
        resto = palabra[conf.leidos:]
        return [t for t in self._trans if t.origen == conf.estado
                and (not t.lee or resto.startswith(t.lee)) and conf.pila.startswith(t.retira)]

    def mover(self, conf: Configuracion, t: TransicionAP) -> Configuracion:
        return Configuracion(t.destino, conf.leidos + len(t.lee), t.apila + conf.pila[len(t.retira):])

    def siguientes(self, conf: Configuracion, palabra: str) -> list[tuple[TransicionAP, Configuracion]]:
        return [(t, self.mover(conf, t)) for t in self.aplicables(conf, palabra)]

    def es_aceptacion(self, conf: Configuracion, palabra: str) -> bool:
        if conf.leidos != len(palabra):
            return False
        return conf.estado in self._finales if self.criterio == FINAL else conf.pila == ""

    def validar_palabra(self, palabra: str) -> None:
        fuera = sorted(set(palabra) - set(self._alfabeto))
        if fuera:
            raise ErrorTC(f"«{palabra}» contiene {', '.join(fuera)}, que no está en Σ = {{{', '.join(self._alfabeto)}}}.")

    def explorar(self, palabra: str, limite: int = 20000) -> "Exploracion":
        """Recorre en anchura el árbol de configuraciones hasta aceptar, agotarlo o llegar al límite."""
        self.validar_palabra(palabra)
        ini = self.inicio()
        padre: dict[Configuracion, tuple[Configuracion, TransicionAP] | None] = {ini: None}
        cola = deque([ini])
        lejana = ini
        while cola:
            c = cola.popleft()
            if self.es_aceptacion(c, palabra):
                return Exploracion(self, palabra, "acepta", _camino(padre, c), len(padre))
            if c.leidos > lejana.leidos:
                lejana = c
            for t, d in self.siguientes(c, palabra):
                if d in padre or (self.poda and self.poda(d, palabra)):
                    continue
                padre[d] = (c, t)
                if len(padre) > limite:
                    return Exploracion(self, palabra, "inconcluso", _camino(padre, lejana), len(padre))
                cola.append(d)
        return Exploracion(self, palabra, "rechaza", _camino(padre, lejana), len(padre))

    def acepta(self, palabra: str, limite: int = 20000) -> bool:
        return self.explorar(palabra, limite).resultado == "acepta"

    def simulacion(self, palabra: str) -> "SimulacionAP":
        return SimulacionAP(self, palabra)

    # -- formatos -----------------------------------------------------------------------------
    def a_dict(self) -> dict:
        return {"tipo": "automata_pila", "nombre": self.nombre, "estados": list(self._estados),
                "alfabeto": list(self._alfabeto), "alfabeto_pila": list(self._pila), "inicial": self._inicial,
                "fondo": self._fondo, "finales": self.orden(self._finales), "criterio": self.criterio,
                "transiciones": [[t.origen, t.lee, t.retira, t.destino, t.apila] for t in self._trans],
                "posiciones": {q: list(p) for q, p in self.posiciones.items()}}

    @classmethod
    def de_dict(cls, d: dict) -> "AutomataPila":
        return cls(d["estados"], d["alfabeto"], d.get("alfabeto_pila", []), d["inicial"], d.get("fondo", "Z"),
                   d.get("finales", []), [tuple(t) for t in d["transiciones"]], d.get("criterio", FINAL),
                   d.get("nombre", ""), {q: tuple(p) for q, p in d.get("posiciones", {}).items()})

    @classmethod
    def de_texto(cls, transiciones: str, inicial: str, finales: Iterable[str], criterio: str = FINAL,
                 fondo: str = "Z", nombre: str = "") -> "AutomataPila":
        """Una transición por línea: ``q0, a, Z ; q1, AZ`` (λ o vacío = λ). Q, Σ y Γ se deducen."""
        trans, estados, sigma, gamma = [], [inicial], set(), {fondo}
        for n, linea in enumerate(transiciones.splitlines(), 1):
            linea = linea.split("#")[0].strip()
            if not linea:
                continue
            try:
                izq, der = linea.split(";")
                q, a, x = [c.strip() for c in izq.split(",")]
                p, g = [c.strip() for c in der.split(",")]
            except ValueError:
                raise DefinicionInvalida(f"Línea {n}: use el formato «q0, a, Z ; q1, AZ».") from None
            a, x, g = (("" if v in (LAMBDA, "λ", "ε", "") else v) for v in (a, x, g))
            trans.append((q, a, x, p, g))
            for e in (q, p):
                if e not in estados:
                    estados.append(e)
            if a:
                sigma.add(a)
            gamma |= set(x) | set(g)
        finales = [f.strip() for f in finales if f.strip()]
        for f in finales:
            if f not in estados:
                estados.append(f)
        return cls(estados, sigma, gamma, inicial, fondo, finales, trans, criterio, nombre)

    @classmethod
    def de_jff(cls, ruta: Path, criterio: str = FINAL) -> "AutomataPila":
        raiz = ET.parse(ruta).getroot()
        if (raiz.findtext("type") or "").strip() != "pda":
            raise DefinicionInvalida(f"{Path(ruta).name} no es un autómata de pila de JFLAP.")
        aut = raiz.find("automaton") if raiz.find("automaton") is not None else raiz
        ids, estados, finales, inicial, pos = {}, [], [], None, {}
        for s in aut.findall("state"):
            nombre = s.get("name") or s.get("id")
            ids[s.get("id")] = nombre
            estados.append(nombre)
            pos[nombre] = (float(s.findtext("x") or 0), float(s.findtext("y") or 0))
            if s.find("initial") is not None:
                inicial = nombre
            if s.find("final") is not None:
                finales.append(nombre)
        trans, sigma, gamma = [], set(), {"Z"}
        for t in aut.findall("transition"):
            a, x, g = (t.findtext(e) or "" for e in ("read", "pop", "push"))
            trans.append((ids[t.findtext("from")], a, x, ids[t.findtext("to")], g))
            if a:
                sigma.add(a)
            gamma |= set(x) | set(g)
        if inicial is None:
            raise DefinicionInvalida("El archivo no tiene estado inicial.")
        return cls(estados, sigma, gamma, inicial, "Z", finales, trans, criterio, Path(ruta).stem, pos)

    def a_jff(self, ruta: Path) -> Path:
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "pda"
        aut = ET.SubElement(raiz, "automaton")
        ids = {q: str(i) for i, q in enumerate(self._estados)}
        for i, q in enumerate(self._estados):
            s = ET.SubElement(aut, "state", id=ids[q], name=q)
            x, y = self.posiciones.get(q, (100.0 + 150 * i, 200.0))
            ET.SubElement(s, "x").text = f"{x:.1f}"
            ET.SubElement(s, "y").text = f"{y:.1f}"
            if q == self._inicial:
                ET.SubElement(s, "initial")
            if q in self._finales:
                ET.SubElement(s, "final")
        for t in self._trans:
            e = ET.SubElement(aut, "transition")
            ET.SubElement(e, "from").text = ids[t.origen]
            ET.SubElement(e, "to").text = ids[t.destino]
            for etq, val in (("read", t.lee), ("pop", t.retira), ("push", t.apila)):
                n = ET.SubElement(e, etq)
                if val:
                    n.text = val
        ET.indent(raiz, space="  ")
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        ET.ElementTree(raiz).write(ruta, encoding="UTF-8", xml_declaration=True)
        return Path(ruta)

    def a_json(self, ruta: Path) -> Path:
        Path(ruta).write_text(json.dumps(self.a_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return Path(ruta)

    def __repr__(self) -> str:
        return f"AutomataPila({self.nombre or 'sin nombre'}, {len(self._estados)} estados, {len(self._trans)} transiciones)"


def _camino(padre, c) -> list[tuple[TransicionAP | None, Configuracion]]:
    pasos = []
    while c is not None:
        anterior = padre[c]
        pasos.append((anterior[1] if anterior else None, c))
        c = anterior[0] if anterior else None
    return list(reversed(pasos))


@dataclass
class Exploracion:
    """Resultado de procesar una palabra.

    Si se acepta, ``camino`` es un recorrido que acepta (el más corto, porque la búsqueda es en anchura).
    Si no, es el recorrido que llegó más lejos en la entrada: muestra dónde se atora el autómata.
    """

    automata: AutomataPila
    palabra: str
    resultado: str                                   # "acepta", "rechaza" o "inconcluso"
    camino: list = field(default_factory=list)       # [(transición usada o None, configuración)]
    configuraciones: int = 0

    def lineas(self) -> list[str]:
        partes = []
        for t, c in self.camino:
            partes.append(("⊢ " if t else "") + c.texto(self.palabra) + (f"   [{t.etiqueta}]" if t else ""))
        return partes


# ==========================================================================
# Simulación paso a paso (todas las ramas a la vez)
# ==========================================================================
@dataclass(frozen=True)
class PasoAP:
    """Un paso de la simulación con todas las ramas.

    ``configuraciones`` son las configuraciones activas (las producidas en este paso; en el paso 0, la
    inicial); ``detenidas``, las activas del paso anterior que ya no tenían movimiento a una
    configuración nueva; ``usadas``, las transiciones aplicadas (origen, transición, destino).
    """

    numero: int
    configuraciones: tuple[Configuracion, ...]
    usadas: tuple[tuple[Configuracion, TransicionAP, Configuracion], ...] = ()
    detenidas: tuple[Configuracion, ...] = ()

    @property
    def estados(self) -> set[str]:
        return {c.estado for c in self.configuraciones}

    @property
    def transiciones(self) -> set[TransicionAP]:
        return {t for _, t, _ in self.usadas}


class SimulacionAP:
    """Avanza todas las configuraciones activas una transición por paso (y permite retroceder).

    En cada paso se aplican a cada configuración activa todas sus transiciones aplicables, con o sin
    lectura. Las configuraciones se distinguen por estado, entrada pendiente y pila; una que ya apareció
    antes no se vuelve a activar, así que un ciclo de transiciones λ que regresa a la misma
    configuración no crece sin fin. La palabra se acepta en cuanto alguna configuración consume toda
    la entrada y cumple el criterio; se rechaza cuando ya no queda ninguna configuración activa. Si el
    número de configuraciones activas pasa de ``max_activas`` (por ejemplo, una transición λ que apila
    sin límite), se recortan y un rechazo se informa como «inconcluso».
    """

    def __init__(self, automata: AutomataPila, palabra: str, max_activas: int = 400) -> None:
        automata.validar_palabra(palabra)
        self.automata = automata
        self.palabra = palabra
        self.max_activas = max_activas
        self.pasos: list[PasoAP] = [PasoAP(0, (automata.inicio(),))]
        self.vistas: set[Configuracion] = {automata.inicio()}
        self.indice = 0
        self.truncada = False

    @property
    def actual(self) -> PasoAP:
        return self.pasos[self.indice]

    def _calcular_siguiente(self) -> PasoAP | None:
        ultimo = self.pasos[-1]
        if not ultimo.configuraciones:
            return None
        nuevas, usadas, detenidas = [], [], []
        for c in ultimo.configuraciones:
            movio = False
            for t, d in self.automata.siguientes(c, self.palabra):
                if d in self.vistas or (self.automata.poda and self.automata.poda(d, self.palabra)):
                    continue
                movio = True
                self.vistas.add(d)
                nuevas.append(d)
                usadas.append((c, t, d))
            if not movio:
                detenidas.append(c)
        if len(nuevas) > self.max_activas:
            nuevas = nuevas[:self.max_activas]
            usadas = [u for u in usadas if u[2] in set(nuevas)]
            self.truncada = True
        return PasoAP(ultimo.numero + 1, tuple(nuevas), tuple(usadas), tuple(detenidas))

    @property
    def terminada(self) -> bool:
        """Estamos en el último paso posible: no queda ninguna configuración activa que mover."""
        if self.indice < len(self.pasos) - 1:
            return False
        if not self.pasos[-1].configuraciones:
            return True
        siguiente = self._calcular_siguiente()
        if siguiente is None:
            return True
        self.pasos.append(siguiente)
        return False

    def avanzar(self) -> PasoAP:
        if self.terminada:
            raise ErrorTC("Ya no hay transiciones aplicables.")
        self.indice += 1
        return self.actual

    def retroceder(self) -> PasoAP:
        if self.indice > 0:
            self.indice -= 1
        return self.actual

    def ir(self, indice: int) -> PasoAP:
        while self.indice < indice and not self.terminada:
            self.indice += 1
        self.indice = max(0, min(indice, self.indice))
        return self.actual

    def completar(self, maximo: int = 5000) -> PasoAP:
        """Avanza hasta que se acepte o ya no haya configuraciones activas."""
        for _ in range(maximo):
            if self.aceptadas() or self.terminada:
                break
            self.indice += 1
        return self.actual

    def aceptadas(self) -> list[Configuracion]:
        """Configuraciones de aceptación que han aparecido hasta el paso actual."""
        return [c for p in self.pasos[:self.indice + 1] for c in p.configuraciones
                if self.automata.es_aceptacion(c, self.palabra)]

    def veredicto(self) -> str | None:
        """«acepta», «rechaza» o «inconcluso»; ``None`` mientras no se sabe."""
        if self.aceptadas():
            return "acepta"
        if self.terminada:
            return "inconcluso" if self.truncada else "rechaza"
        return None


# ==========================================================================
# Animación para la interfaz (avanzar y retroceder por transición)
# ==========================================================================
RECORRIDO = "recorrido"
RAMAS = "ramas"


@dataclass(frozen=True)
class CuadroAP:
    """Lo que se dibuja en un paso: configuraciones activas, transiciones usadas y detenidas."""

    numero: int
    configuraciones: tuple[Configuracion, ...]
    usadas: tuple[TransicionAP, ...] = ()
    detenidas: tuple[Configuracion, ...] = ()

    @property
    def activos(self) -> set[str]:
        return {c.estado for c in self.configuraciones}

    @property
    def claves(self) -> set[tuple[str, str]]:
        return {(t.origen, t.destino) for t in self.usadas}

    @property
    def principal(self) -> Configuracion | None:
        """La configuración que se muestra en la cinta y la pila: la activa que más ha leído (la primera,
        si empatan) o, si ya no queda ninguna activa, la detenida que más leyó."""
        candidatas = self.configuraciones or self.detenidas
        if not candidatas:
            return None
        return max(candidatas, key=lambda c: c.leidos)


class AnimacionAP:
    """Cuadros de la simulación de una palabra, en uno de dos modos.

    * ``recorrido``: un solo recorrido, una transición por cuadro. Si la palabra se acepta es el
      recorrido de aceptación más corto; si no, el que llega más lejos en la entrada.
    * ``ramas``: todas las configuraciones a la vez (:class:`SimulacionAP`), una transición por rama y
      por cuadro, hasta que alguna acepta o ya no queda ninguna.
    """

    def __init__(self, automata: AutomataPila, palabra: str, modo: str = RECORRIDO, limite: int = 20000,
                 max_cuadros: int = 400) -> None:
        if modo not in (RECORRIDO, RAMAS):
            raise ErrorTC("El modo debe ser «recorrido» o «ramas».")
        self.automata, self.palabra, self.modo = automata, palabra, modo
        if modo == RECORRIDO:
            self.exploracion = automata.explorar(palabra, limite)
            self.cuadros = [CuadroAP(k, (c,), (t,) if t else ()) for k, (t, c) in enumerate(self.exploracion.camino)]
            self.resultado = self.exploracion.resultado
        else:
            sim = SimulacionAP(automata, palabra)
            for _ in range(max_cuadros):
                if sim.aceptadas() or sim.terminada:
                    break
                sim.indice += 1
            self.simulacion = sim
            self.cuadros = [CuadroAP(p.numero, p.configuraciones, tuple(t for _, t, _ in p.usadas), p.detenidas)
                            for p in sim.pasos[:sim.indice + 1]]
            self.resultado = sim.veredicto() or "inconcluso"
        self.indice = 0

    @property
    def actual(self) -> CuadroAP:
        return self.cuadros[self.indice]

    @property
    def al_inicio(self) -> bool:
        return self.indice == 0

    @property
    def al_final(self) -> bool:
        return self.indice == len(self.cuadros) - 1

    def avanzar(self) -> CuadroAP:
        if not self.al_final:
            self.indice += 1
        return self.actual

    def retroceder(self) -> CuadroAP:
        if not self.al_inicio:
            self.indice -= 1
        return self.actual

    def ir(self, indice: int) -> CuadroAP:
        self.indice = max(0, min(indice, len(self.cuadros) - 1))
        return self.actual

    def secuencia(self) -> list[set[str]]:
        """Estados resaltados en cada cuadro (las pruebas la comparan con el simulador)."""
        return [c.activos for c in self.cuadros]

    @property
    def aceptada(self) -> bool:
        return self.resultado == "acepta"

    def veredicto(self) -> str | None:
        """El resultado se muestra al llegar al último cuadro (o antes, si una rama ya aceptó)."""
        if self.al_final:
            return self.resultado
        if any(self.automata.es_aceptacion(c, self.palabra) for c in self.actual.configuraciones):
            return "acepta"
        return None
