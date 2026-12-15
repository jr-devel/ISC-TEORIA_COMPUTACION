"""Codificación ⟨M, w⟩ y máquina de Turing universal (Práctica 9).

Esquema de codificación (el de la MTU de Copstein y Melo, 2016, con las correcciones de la Práctica 9)
------------------------------------------------------------------------------------------------------
* **Estados.** q₁ es el inicial y q₂ el de aceptación (si M tiene varios, se funden en q₂: en todos se
  detiene y acepta); los demás son q₃, q₄, … en el orden en que aparecen. qᵢ se escribe 0ⁱ.
* **Símbolos.** X₃ es el blanco, como en Hopcroft et al. (2007, §9.1.2). Los símbolos de Σ (primero 0 y 1,
  si están, como en Hopcroft; luego los demás en orden) y después el resto de Γ ocupan X₁, X₂, X₄, X₅, …
  Xⱼ se escribe 0ʲ.
* **Movimientos.** L = 0, R = 00, S = 000.
* **Regla.** δ(qᵢ, Xⱼ) = (qₖ, Xₗ, D) se escribe 0ⁱ 1 0ʲ 1 0ˡ 1 0ᵏ 1 0ᵈ: origen, leído, **escrito**, destino,
  movimiento (el orden de Copstein y Melo; Hopcroft pone el destino antes del escrito).
* **Separadores.** 1 entre campos, 11 entre reglas, 111 entre la máquina y la entrada, 1 entre los
  símbolos de la entrada; si w = λ, después de 111 no hay nada.
* Las reglas que salen de q₂ no se escriben (M se detiene al entrar a q₂). Si el estado inicial es de
  aceptación, se escribe δ(q₁, X) = (q₂, X, S) para cada X de Γ.

La MTU que lee este formato es ``automatas/practica9/mtu/mtu-corregida.jff`` (cuatro cintas). Este módulo
codifica, decodifica (con mensajes de error que dicen dónde está el problema), corre la MTU con el
simulador de la Práctica 8 sobre ⟨M, w⟩ y lee de sus cintas la configuración de M.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .errores import ErrorTC
from .turing import BLANCO, ConfiguracionMT, MaquinaTuring, ResultadoMT, SimulacionMT, TransicionMT

SEPARADOR_MAQUINA = "111"
CODIGO_BLANCO = 3                              # □ = X₃
MOVIMIENTO = {"L": 1, "R": 2, "S": 3}
MOVIMIENTO_DE = {v: k for k, v in MOVIMIENTO.items()}
NOMBRES_POR_OMISION = "01abcdefghijklmnopqrstuvwyz"   # X₁ = 0, X₂ = 1 (como Hopcroft), X₄ = a, X₅ = b, …
MTU = Path(__file__).resolve().parents[2] / "automatas" / "practica9" / "mtu" / "mtu-corregida.jff"


class CodificacionInvalida(ErrorTC):
    """Codificación mal formada; ``posicion`` es el índice (desde 0) del carácter donde está el error."""

    def __init__(self, mensaje: str, posicion: int | None = None) -> None:
        self.posicion = posicion
        donde = f" (carácter {posicion + 1})" if posicion is not None else ""
        super().__init__(mensaje + donde)


# ==========================================================================
# Codificar
# ==========================================================================
@dataclass
class Codificacion:
    maquina: MaquinaTuring
    estados: dict[str, int]                        # nombre → i (qᵢ)
    simbolos: dict[str, int]                       # símbolo → j (Xⱼ)
    transiciones: list[tuple[TransicionMT, str]]   # cada regla con su código
    codigo: str                                    # ⟨M⟩

    def con_entrada(self, w: str) -> str:
        return self.codigo + SEPARADOR_MAQUINA + codificar_entrada(w, self.simbolos)

    def nombres(self) -> dict[int, str]:
        """j → nombre de Xⱼ, para decodificar con los nombres originales."""
        return {j: s for s, j in self.simbolos.items()}

    def tabla_estados(self) -> list[tuple[str, str]]:
        return [(q, f"q{i} = {'0' * i}") for q, i in sorted(self.estados.items(), key=lambda p: p[1])]

    def tabla_simbolos(self) -> list[tuple[str, str]]:
        return [(s, f"X{j} = {'0' * j}") for s, j in sorted(self.simbolos.items(), key=lambda p: p[1])]


def numerar_simbolos(maquina: MaquinaTuring) -> dict[str, int]:
    simbolos = {BLANCO: CODIGO_BLANCO}
    j = 1
    primero = lambda x: (x not in ("0", "1"), x)  # noqa: E731
    sigma = sorted(maquina.alfabeto, key=primero)
    for s in sigma + sorted((x for x in maquina.alfabeto_cinta if x not in maquina.alfabeto), key=primero):
        if s in simbolos:
            continue
        if j == CODIGO_BLANCO:
            j += 1
        simbolos[s] = j
        j += 1
    return simbolos


def codificar(maquina: MaquinaTuring) -> Codificacion:
    if maquina.cintas != 1:
        raise ErrorTC("Sólo se codifican máquinas de una cinta.")
    m = maquina
    estados = {m.inicial: 1}
    for f in m.orden(m.finales):
        if f != m.inicial:
            estados[f] = 2                       # todos los de aceptación se funden en q₂
    siguiente = 3
    for q in m.estados:
        if q not in estados:
            estados[q] = siguiente
            siguiente += 1
    simbolos = numerar_simbolos(m)
    reglas: list[TransicionMT] = []
    if m.inicial in m.finales:                   # M acepta sin dar pasos
        final = next((f for f in m.orden(m.finales) if f != m.inicial), None) or "q2*"
        estados.setdefault(final, 2)
        reglas = [TransicionMT(m.inicial, (x,), final, (x,), ("S",)) for x in m.alfabeto_cinta]
    else:
        reglas = [t for t in m.transiciones if t.origen not in m.finales]
    partes = []
    for t in reglas:
        cod = "1".join("0" * k for k in (estados[t.origen], simbolos[t.lee[0]], simbolos[t.escribe[0]],
                                         estados[t.destino], MOVIMIENTO[t.mueve[0]]))
        partes.append((t, cod))
    if not partes:
        raise ErrorTC("La máquina no tiene reglas que codificar (sólo tiene reglas que salen de estados de aceptación).")
    return Codificacion(m, estados, simbolos, partes, "11".join(c for _, c in partes))


def codificar_entrada(w: str, simbolos: dict[str, int]) -> str:
    fuera = [s for s in w if s not in simbolos or s == BLANCO]
    if fuera:
        raise ErrorTC(f"La entrada contiene {', '.join(sorted(set(fuera)))}, que no está en el alfabeto de la máquina.")
    return "1".join("0" * simbolos[s] for s in w)


# ==========================================================================
# Decodificar
# ==========================================================================
def _bloques(texto: str, desde: int) -> list[tuple[int, int]]:
    """Longitudes de los bloques de ceros separados por un 1 y la posición de cada uno."""
    resultado, pos = [], desde
    for trozo in texto.split("1"):
        if trozo == "":
            raise CodificacionInvalida("Hay un 1 de más: dos separadores seguidos o un separador al principio o al final", pos)
        resultado.append((len(trozo), pos))
        pos += len(trozo) + 1
    return resultado


def nombre_simbolo(j: int, nombres: dict[int, str] | None = None) -> str:
    if j == CODIGO_BLANCO:
        return BLANCO
    if nombres and j in nombres:
        return nombres[j]
    k = j - 1 if j < CODIGO_BLANCO else j - 2
    return NOMBRES_POR_OMISION[k] if k < len(NOMBRES_POR_OMISION) else chr(0x3B1 + k - len(NOMBRES_POR_OMISION))


def limpiar(codigo: str) -> str:
    return re.sub(r"\s+", "", codigo or "")


def decodificar(codigo: str, nombres: dict[int, str] | None = None) -> tuple[MaquinaTuring, str]:
    """Reconstruye (M, w) a partir de ⟨M, w⟩. ``nombres`` da el nombre de cada Xⱼ; sin él, X₁ = 0, X₂ = 1,
    X₄ = a, X₅ = b, … Lanza :class:`CodificacionInvalida` con la posición del error."""
    codigo = limpiar(codigo)
    if not codigo:
        raise CodificacionInvalida("La codificación está vacía.")
    raros = re.search(r"[^01]", codigo)
    if raros:
        raise CodificacionInvalida(f"Sólo se admiten 0 y 1; hay «{raros.group()}»", raros.start())
    corte = codigo.find(SEPARADOR_MAQUINA)
    if corte < 0:
        raise CodificacionInvalida("Falta el separador 111 entre la máquina y la entrada.")
    parte_m, parte_w = codigo[:corte], codigo[corte + 3:]
    if not parte_m:
        raise CodificacionInvalida("No hay ninguna regla antes del 111.", 0)

    transiciones, vistas, pos = [], {}, 0
    for trozo in parte_m.split("11"):
        if trozo == "" or trozo.startswith("1") or trozo.endswith("1"):
            raise CodificacionInvalida("Separador de reglas mal puesto (se esperaba 11 entre dos reglas)", pos)
        campos = _bloques(trozo, pos)
        if len(campos) != 5:
            raise CodificacionInvalida(f"Una regla debe tener 5 campos (origen, leído, escrito, destino, movimiento) "
                                       f"y ésta tiene {len(campos)}", pos)
        (i, _), (j, _), (l, _), (k, _), (d, pd) = campos
        if d not in MOVIMIENTO_DE:
            raise CodificacionInvalida(f"Movimiento inválido: {'0' * d} (sólo 0 = L, 00 = R o 000 = S)", pd)
        if (i, j) in vistas:
            raise CodificacionInvalida(f"Dos reglas para q{i} con X{j}: la máquina no sería determinista", pos)
        vistas[(i, j)] = pos
        transiciones.append(TransicionMT(f"q{i}", (nombre_simbolo(j, nombres),), f"q{k}", (nombre_simbolo(l, nombres),),
                                         (MOVIMIENTO_DE[d],)))
        pos += len(trozo) + 2
    entrada = ""
    if parte_w:
        bloques = _bloques(parte_w, corte + 3)
        for j, p in bloques:
            if j == CODIGO_BLANCO:
                raise CodificacionInvalida("La entrada no puede contener el blanco (X₃ = 000)", p)
        entrada = "".join(nombre_simbolo(j, nombres) for j, _ in bloques)
    numeros = sorted({int(q[1:]) for t in transiciones for q in (t.origen, t.destino)} | {1, 2})
    estados = [f"q{n}" for n in numeros]
    gamma = {s for t in transiciones for s in t.lee + t.escribe} | set(entrada) | {BLANCO}
    sigma = (set(entrada) | {t.lee[0] for t in transiciones}) - {BLANCO}
    m = MaquinaTuring(estados, sigma, gamma, BLANCO, "q1", ["q2"], transiciones, 1, "decodificada", permitir_s=True)
    return m, entrada


# ==========================================================================
# La MTU de cuatro cintas
# ==========================================================================
def cargar_mtu(ruta: Path | str | None = None) -> MaquinaTuring:
    m = MaquinaTuring.de_jff(Path(ruta) if ruta else MTU, ["0", "1"])
    if m.cintas != 4:
        raise ErrorTC(f"La MTU debe tener cuatro cintas; {Path(ruta or MTU).name} tiene {m.cintas}.")
    return m


@dataclass
class EstadoM:
    """Lo que la MTU sabe de M en una configuración: su estado (cinta 3) y su cinta (cinta 2, decodificada)."""
    estado: str
    cinta: list[str]
    cabeza: int | None          # índice del símbolo de M bajo su cabeza (None si la MTU está a mitad de un paso)

    def di(self) -> str:
        cinta = "".join(self.cinta)
        if self.cabeza is None:
            return f"{self.estado}: {cinta.strip(BLANCO) or 'cinta vacía'}"
        izq, der = cinta[: self.cabeza], cinta[self.cabeza:]
        return f"{izq} {self.estado} {der}".strip()


def leer_m(c: ConfiguracionMT, nombres: dict[int, str] | None = None) -> EstadoM:
    """Decodifica las cintas 2 y 3 de la MTU. Entre dos pasos de M, la cabeza de la cinta 2 está al principio
    del código del símbolo que M lee; a mitad de un paso (hay marcas x o la cabeza está en otra parte) la
    posición de la cabeza de M no está definida."""
    estado = f"q{c.cintas[2].celdas.count('0')}" if "0" in c.cintas[2].celdas else "?"
    cinta2, h2 = c.cintas[1], c.cabezas[1]
    texto = cinta2.celdas
    simbolos, cabeza = [], None
    for m in re.finditer(r"0+", texto):
        if cinta2.inicio + m.start() == h2:
            cabeza = len(simbolos)
        simbolos.append(nombre_simbolo(len(m.group()), nombres))
    if "x" in texto:
        cabeza = None
    return EstadoM(estado, simbolos, cabeza)


def cinta_de_m(c: ConfiguracionMT, nombres: dict[int, str] | None = None) -> str:
    """El contenido de la cinta de M que queda en la cinta 2 (sin los blancos de los extremos)."""
    return "".join(leer_m(c, nombres).cinta).strip(BLANCO)


@dataclass
class EjecucionUniversal:
    maquina: MaquinaTuring          # M reconstruida a partir de la codificación
    entrada: str
    universal: ResultadoMT          # la MTU sobre ⟨M, w⟩
    cinta_universal: str            # la cinta de M que dejó la MTU (decodificada)
    directa: ResultadoMT            # M corrida directamente sobre w con el simulador de la Práctica 8

    @property
    def coinciden(self) -> bool:
        return self.universal.resultado == self.directa.resultado and self.cinta_universal == self.directa.cintas[0]


def simular_mtu(mtu: MaquinaTuring, codigo: str, limite: int = 500_000, guardar: bool = False) -> SimulacionMT:
    return SimulacionMT(mtu, limpiar(codigo), limite, guardar)


def ejecutar(codigo: str, mtu: MaquinaTuring | None = None, nombres: dict[int, str] | None = None,
             limite_mtu: int = 2_000_000, limite_m: int = 10_000, original: MaquinaTuring | None = None,
             w: str | None = None) -> EjecucionUniversal:
    """Decodifica ⟨M, w⟩ (para validarla), corre la MTU sobre la cadena y corre M directamente sobre w.
    Con la máquina ``original`` y su entrada ``w``, la corrida directa usa esa máquina en lugar de la decodificada."""
    m, entrada = decodificar(codigo, nombres)
    mtu = mtu or cargar_mtu()
    s = simular_mtu(mtu, codigo, limite_mtu)
    s.completar()
    universal = s.resultado()
    directa = (original or m).correr(w if original is not None and w is not None else entrada, limite_m)
    return EjecucionUniversal(m, entrada, universal, cinta_de_m(universal.final, nombres), directa)
