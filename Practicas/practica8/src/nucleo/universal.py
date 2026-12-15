"""Codificación de máquinas de Turing y máquina universal del software (Práctica 8, puntaje adicional).

Esquema de codificación (combina el de Hopcroft et al., 2007, §9.1.2, y el de Copstein y Melo, 2016)
-----------------------------------------------------------------------------------------------------
* **Estados.** q₁ es el inicial y q₂ el de aceptación; los demás, q₃, q₄, … en el orden en que aparecen.
  Si M tiene varios estados de aceptación se funden en q₂ (en todos se detiene, así que da lo mismo).
  qₖ se escribe 0ᵏ.
* **Símbolos de cinta.** X₁ es el blanco; X₂, X₃, … son los símbolos de Σ en orden y después el resto de
  Γ. Xₖ se escribe 0ᵏ. (En Hopcroft el blanco es X₃, porque X₁ y X₂ son 0 y 1.)
* **Movimientos.** L se escribe 0 y R se escribe 00 (una máquina con S se convierte antes a L y R).
* **Transición** δ(qᵢ, Xⱼ) = (qₖ, Xₗ, D) se escribe 0ⁱ 1 0ʲ 1 0ˡ 1 0ᵏ 1 0ᵈ: estado, leído, **escrito**,
  destino, movimiento (el orden de Copstein y Melo; Hopcroft pone el destino antes del escrito).
* Las transiciones se separan con **11**; la máquina y la entrada, con **111**; los símbolos de la
  entrada, con **1** (la entrada vacía no escribe nada después de 111).

Así ⟨M, w⟩ es una cadena sobre {0, 1}. Dentro de la parte de la máquina nunca aparece 111 (cada campo
tiene al menos un 0), de modo que el primer 111 separa la máquina de la entrada sin ambigüedad.

La «máquina universal» de esta práctica es un programa: lee ⟨M, w⟩, reconstruye M y la simula sobre w con
el simulador de la Práctica 8. La MTU como máquina de Turing (una MT que lee la codificación en su cinta)
se construye en JFLAP en la Práctica 9.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .errores import ErrorTC
from .turing import BLANCO, MaquinaTuring, ResultadoMT, TransicionMT

SEPARADOR_MAQUINA = "111"


class CodificacionInvalida(ErrorTC):
    """Codificación mal formada; ``posicion`` es el índice (desde 0) del carácter donde está el error."""

    def __init__(self, mensaje: str, posicion: int | None = None) -> None:
        self.posicion = posicion
        donde = f" (carácter {posicion + 1})" if posicion is not None else ""
        super().__init__(mensaje + donde)


@dataclass
class Codificacion:
    maquina: MaquinaTuring          # la que se codificó (sin S y con un solo estado de aceptación)
    estados: dict[str, int]         # nombre → k (qₖ)
    simbolos: dict[str, int]        # símbolo → k (Xₖ)
    transiciones: list[tuple[TransicionMT, str]]   # cada transición con su código
    codigo: str                     # ⟨M⟩

    def con_entrada(self, w: str) -> str:
        return self.codigo + SEPARADOR_MAQUINA + codificar_entrada(w, self.simbolos)

    def tabla_simbolos(self) -> list[str]:
        """Nombre de X₁, X₂, … (para decodificar con los nombres originales)."""
        return [s for s, _ in sorted(self.simbolos.items(), key=lambda par: par[1])]


def _preparar(maquina: MaquinaTuring) -> MaquinaTuring:
    if maquina.cintas != 1:
        raise ErrorTC("Sólo se codifican máquinas de una cinta.")
    return maquina.sin_movimiento_s() if maquina.usa_s() else maquina


def codificar(maquina: MaquinaTuring) -> Codificacion:
    m = _preparar(maquina)
    finales = m.orden(m.finales)
    estados = {m.inicial: 1}
    for f in finales:
        estados[f] = 2                      # todos los de aceptación se funden en q₂
    siguiente = 3
    for q in m.estados:
        if q not in estados:
            estados[q] = siguiente
            siguiente += 1
    simbolos = {BLANCO: 1}
    for s in list(m.alfabeto) + [x for x in m.alfabeto_cinta if x not in m.alfabeto]:
        if s not in simbolos:
            simbolos[s] = len(simbolos) + 1
    partes = []
    vistas: set[tuple[int, int]] = set()
    for t in m.transiciones:
        clave = (estados[t.origen], simbolos[t.lee[0]])
        if clave in vistas:                 # sólo pasa si se fundieron estados finales con transiciones
            continue
        vistas.add(clave)
        cod = "1".join("0" * k for k in (estados[t.origen], simbolos[t.lee[0]], simbolos[t.escribe[0]],
                                         estados[t.destino], 1 if t.mueve[0] == "L" else 2))
        partes.append((t, cod))
    return Codificacion(m, estados, simbolos, partes, "11".join(c for _, c in partes))


def codificar_entrada(w: str, simbolos: dict[str, int]) -> str:
    fuera = [s for s in w if s not in simbolos]
    if fuera:
        raise ErrorTC(f"La entrada contiene {', '.join(sorted(set(fuera)))}, que la máquina no conoce.")
    return "1".join("0" * simbolos[s] for s in w)


def _bloques(texto: str, desde: int) -> list[tuple[int, int]]:
    """Longitudes de los bloques de ceros separados por un 1 y la posición de cada uno."""
    resultado, pos = [], desde
    for trozo in texto.split("1"):
        if trozo == "":
            raise CodificacionInvalida("Hay un 1 de más: dos separadores seguidos o un separador al principio o al final", pos)
        resultado.append((len(trozo), pos))
        pos += len(trozo) + 1
    return resultado


def decodificar(codigo: str, simbolos: list[str] | None = None) -> tuple[MaquinaTuring, str]:
    """Reconstruye (M, w) a partir de ⟨M, w⟩. ``simbolos`` da el nombre de X₁, X₂, … (X₁ siempre es el blanco);
    sin ella, X₂, X₃, … se llaman a, b, c, … Lanza :class:`CodificacionInvalida` con la posición del error."""
    codigo = re.sub(r"\s+", "", codigo)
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
        raise CodificacionInvalida("No hay ninguna transición antes del 111.", 0)

    nombres = list(simbolos) if simbolos else [BLANCO]
    def simbolo(k: int) -> str:
        while len(nombres) < k:
            nombres.append(chr(ord("a") + len(nombres) - 1) if len(nombres) <= 26 else f"x{len(nombres)}")
        return nombres[k - 1]

    transiciones, vistas, pos = [], {}, 0
    for trozo in parte_m.split("11"):
        if trozo == "" or trozo.startswith("1") or trozo.endswith("1"):
            raise CodificacionInvalida("Separador de transiciones mal puesto (se esperaba 11 entre dos transiciones)", pos)
        campos = _bloques(trozo, pos)
        if len(campos) != 5:
            raise CodificacionInvalida(f"Una transición debe tener 5 campos (estado, leído, escrito, destino, movimiento) "
                                       f"y ésta tiene {len(campos)}", pos)
        (i, _), (j, _), (l, _), (k, _), (d, pd) = campos
        if d not in (1, 2):
            raise CodificacionInvalida(f"Movimiento inválido: {'0' * d} (sólo 0 = L o 00 = R)", pd)
        if (i, j) in vistas:
            raise CodificacionInvalida(f"Dos transiciones para q{i} con X{j}: la máquina no sería determinista", pos)
        vistas[(i, j)] = pos
        transiciones.append(TransicionMT(f"q{i}", (simbolo(j),), f"q{k}", (simbolo(l),), ("L" if d == 1 else "R",)))
        pos += len(trozo) + 2
    entrada = ""
    if parte_w:
        bloques = _bloques(parte_w, corte + 3)
        for k, p in bloques:
            if k == 1:
                raise CodificacionInvalida("La entrada no puede contener el blanco (X₁ = 0)", p)
        entrada = "".join(simbolo(k) for k, _ in bloques)
    numeros = sorted({int(q[1:]) for t in transiciones for q in (t.origen, t.destino)} | {1, 2})
    estados = [f"q{n}" for n in numeros]
    gamma = set(nombres) | {s for t in transiciones for s in t.lee + t.escribe}
    sigma = (gamma - {BLANCO})
    m = MaquinaTuring(estados, sigma, gamma, BLANCO, "q1", ["q2"], transiciones, 1, "decodificada")
    return m, entrada


@dataclass
class EjecucionUniversal:
    maquina: MaquinaTuring
    entrada: str
    universal: ResultadoMT          # lo que obtuvo la MTU a partir de la codificación
    directa: ResultadoMT            # M corrida directamente sobre w

    @property
    def coinciden(self) -> bool:
        return (self.universal.resultado == self.directa.resultado and self.universal.pasos == self.directa.pasos
                and self.universal.cintas == self.directa.cintas)


def ejecutar(codigo: str, simbolos: list[str] | None = None, limite: int = 10000,
             original: MaquinaTuring | None = None, w: str | None = None) -> EjecucionUniversal:
    """La MTU del software: decodifica ⟨M, w⟩ y simula M sobre w. Si se da la máquina ``original`` y su entrada
    ``w``, la «directa» es esa máquina; si no, la directa es la misma máquina decodificada."""
    m, entrada = decodificar(codigo, simbolos)
    universal = m.correr(entrada, limite)
    if original is not None:
        directa = _preparar(original).correr(w if w is not None else entrada, limite)
    else:
        directa = universal
    return EjecucionUniversal(m, entrada, universal, directa)
