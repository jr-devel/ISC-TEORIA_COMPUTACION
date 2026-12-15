"""Comparación por cadenas entre una gramática y un autómata de pila (Práctica 7, 2.2).

Para cada cadena se obtiene el resultado del analizador de la gramática (siempre concluyente: genera o
no genera) y el del simulador de pila (acepta, rechaza o inconcluso si se alcanzó el límite de
exploración). Una discrepancia entre dos resultados concluyentes **refuta** la equivalencia; las
coincidencias sólo **respaldan** los casos probados: la equivalencia la justifica la construcción.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Iterable

from .automata import LAMBDA
from .gramatica import Gramatica
from .pila import AutomataPila

COINCIDE, DISCREPA, NO_CONCLUYENTE = "coincide", "discrepa", "no concluyente"


@dataclass(frozen=True)
class FilaComparacion:
    cadena: str
    gramatica: str            # "acepta" o "rechaza"
    automata: str             # "acepta", "rechaza" o "inconcluso"
    configuraciones: int
    derivacion: str

    @property
    def estado(self) -> str:
        if self.automata == "inconcluso":
            return NO_CONCLUYENTE
        return COINCIDE if self.gramatica == self.automata else DISCREPA


@dataclass
class Comparacion:
    filas: list[FilaComparacion]

    @property
    def discrepancias(self) -> list[FilaComparacion]:
        return [f for f in self.filas if f.estado == DISCREPA]

    @property
    def inconclusas(self) -> list[FilaComparacion]:
        return [f for f in self.filas if f.estado == NO_CONCLUYENTE]

    def conclusion(self) -> str:
        n = len(self.filas)
        if self.discrepancias:
            ws = ", ".join(f"«{f.cadena or LAMBDA}»" for f in self.discrepancias)
            return f"Hay {len(self.discrepancias)} discrepancia(s) entre resultados concluyentes ({ws}): los modelos NO son equivalentes."
        texto = f"Cadenas con resultado concluyente: {n - len(self.inconclusas)}; en todas coinciden los dos modelos."
        if self.inconclusas:
            texto += f" Inconclusas en el AP (límite de exploración): {len(self.inconclusas)}; no cuentan."
        return texto + (" Esto respalda los casos probados; la equivalencia la justifica la construcción, "
                        "no las pruebas.")

    def markdown(self, titulo: str = "Comparación gramática / autómata de pila") -> str:
        renglones = [f"# {titulo}", "", "| Cadena | Gramática | AP | Configuraciones | Resultado | Derivación |",
                     "|---|---|---|---:|---|---|"]
        for f in self.filas:
            renglones.append(f"| {f.cadena or LAMBDA} | {f.gramatica} | {f.automata} | {f.configuraciones} | "
                             f"{f.estado} | {f.derivacion or '—'} |")
        return "\n".join(renglones + ["", self.conclusion(), ""])

    def csv(self) -> str:
        salida = io.StringIO()
        w = csv.writer(salida)
        w.writerow(["cadena", "gramatica", "automata", "configuraciones", "resultado", "derivacion"])
        for f in self.filas:
            w.writerow([f.cadena or LAMBDA, f.gramatica, f.automata, f.configuraciones, f.estado, f.derivacion])
        return salida.getvalue()


def comparar(gramatica: Gramatica, automata: AutomataPila, cadenas: Iterable[str], limite: int = 20000) -> Comparacion:
    """Procesa cada cadena con los dos modelos. Un símbolo que un modelo no conoce cuenta como rechazo en él."""
    filas = []
    for w in cadenas:
        if set(w) <= set(gramatica.terminales):
            analisis = gramatica.analizar(w)
            g, deriv = ("acepta" if analisis.acepta else "rechaza"), (analisis.texto() if analisis.acepta else "")
        else:
            g, deriv = "rechaza", ""
        if set(w) <= set(automata.alfabeto):
            exploracion = automata.explorar(w, limite)
            a, n = exploracion.resultado, exploracion.configuraciones
        else:
            a, n = "rechaza", 0
        filas.append(FilaComparacion(w, g, a, n, deriv))
    return Comparacion(filas)


def leer_cadenas(texto: str) -> list[str]:
    """Una cadena por renglón; ``#`` inicia un comentario y ``λ`` (o ``ε``) es la cadena vacía."""
    cadenas = []
    for linea in texto.splitlines():
        if "#" in linea:
            linea = linea.split("#")[0]
            if not linea.strip():
                continue
        linea = linea.strip()
        if linea in (LAMBDA, "ε", "lambda"):
            cadenas.append("")
        elif linea:
            cadenas.append(linea)
    return cadenas
