"""Herramientas para resolver y verificar las Listas 5–8 de Teoría de la Computación.

Gramáticas independientes del contexto, autómatas de pila y máquinas de Turing con la
semántica de JFLAP 7.1, verificación por fuerza bruta y escritura de archivos .jff.
"""
from __future__ import annotations

import itertools
import re
import xml.etree.ElementTree as ET
from collections import deque
from dataclasses import dataclass, field

LAM = ""
INF = float("inf")


def palabras(alfabeto, n_max, n_min=0):
    for n in range(n_min, n_max + 1):
        for t in itertools.product(sorted(alfabeto), repeat=n):
            yield "".join(t)


# ----------------------------------------------------------------------------------------------
# Gramáticas
# ----------------------------------------------------------------------------------------------

class Gramatica:
    """GIC con símbolos de un carácter: variables = letras mayúsculas, el resto son terminales."""

    def __init__(self, producciones, inicio="S"):
        self.prods = [(a, tuple(b)) for a, b in producciones]
        self.inicio = inicio

    @classmethod
    def de_texto(cls, texto, inicio=None):
        prods = []
        for linea in re.split(r"[;\n]", texto):
            if "->" not in linea and "→" not in linea:
                continue
            izq, der = re.split(r"->|→", linea, maxsplit=1)
            izq = izq.strip()
            for alt in der.split("|"):
                alt = alt.strip().replace(" ", "")
                if alt in ("λ", "ε", "lambda"):
                    alt = ""
                prods.append((izq, alt))
        return cls(prods, inicio or prods[0][0])

    # -- consultas básicas ------------------------------------------------------------------------
    @property
    def variables(self):
        vs = []
        for a, b in self.prods:
            for s in (a, *b):
                if s.isupper() and s not in vs:
                    vs.append(s)
        if self.inicio not in vs:
            vs.insert(0, self.inicio)
        return vs

    @property
    def terminales(self):
        ts = []
        for _, b in self.prods:
            for s in b:
                if not s.isupper() and s not in ts:
                    ts.append(s)
        return ts

    def de(self, a):
        return [b for x, b in self.prods if x == a]

    def anulables(self):
        nul = set()
        cambio = True
        while cambio:
            cambio = False
            for a, b in self.prods:
                if a not in nul and all(s in nul for s in b):
                    nul.add(a); cambio = True
        return nul

    def generadoras(self):
        gen = set()
        cambio = True
        while cambio:
            cambio = False
            for a, b in self.prods:
                if a not in gen and all((not s.isupper()) or s in gen for s in b):
                    gen.add(a); cambio = True
        return gen

    def alcanzables(self):
        alc = {self.inicio}
        pila = [self.inicio]
        while pila:
            a = pila.pop()
            for b in self.de(a):
                for s in b:
                    if s.isupper() and s not in alc:
                        alc.add(s); pila.append(s)
        return alc

    # -- análisis de una palabra --------------------------------------------------------------------
    def _tabla(self, w):
        """Hechos (A, i, j) con A ⇒* w[i:j], con un apuntador para reconstruir un árbol."""
        n = len(w)
        tabla = {}

        def deriva(x, i, j):
            if not x.isupper():
                return j == i + 1 and w[i] == x
            return (x, i, j) in tabla

        def secuencia(b, i, j):
            # posiciones alcanzables tras consumir b[0:k]; guarda el camino
            caminos = {i: []}
            for x in b:
                nuevos = {}
                for p, cam in caminos.items():
                    rango = (p + 1,) if not x.isupper() else range(p, j + 1)
                    for q in rango:
                        if q > j:
                            continue
                        if q not in nuevos and deriva(x, p, q):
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
                    for k, (a, b) in enumerate(self.prods):
                        if (a, i, j) in tabla:
                            continue
                        cam = secuencia(b, i, j)
                        if cam is not None:
                            tabla[(a, i, j)] = (k, cam)
                            cambio = True
        return tabla

    def pertenece(self, w):
        cache = self.__dict__.setdefault("_cache", {})
        if w not in cache:
            cache[w] = (self.inicio, 0, len(w)) in self._tabla(w)
        return cache[w]

    def arbol(self, w, variable=None):
        tabla = self._tabla(w)
        raiz = (variable or self.inicio, 0, len(w))
        if raiz not in tabla:
            return None

        def construir(x, i, j):
            if not x.isupper():
                return (x, [])
            k, cam = tabla[(x, i, j)]
            hijos = [construir(*h) for h in cam]
            if not hijos:
                hijos = [("λ", [])]
            return (x, hijos)

        return construir(*raiz)

    def num_arboles(self, w, tope=10):
        """Número de árboles de derivación de w (INF si hay infinitos), acotado por `tope`."""
        tabla = self._tabla(w)
        memo, en_curso = {}, set()

        def deriva(x, i, j):
            if not x.isupper():
                return 1 if (j == i + 1 and w[i] == x) else 0
            if (x, i, j) not in tabla:
                return 0
            clave = (x, i, j)
            if clave in memo:
                return memo[clave]
            if clave in en_curso:
                return INF
            en_curso.add(clave)
            total = 0
            for a, b in self.prods:
                if a != x:
                    continue
                total += secuencias(b, 0, i, j)
                if total >= tope:
                    break
            en_curso.discard(clave)
            memo[clave] = min(total, tope) if total != INF else INF
            return memo[clave]

        def secuencias(b, k, p, j):
            if k == len(b):
                return 1 if p == j else 0
            total = 0
            for q in range(p, j + 1):
                c = deriva(b[k], p, q)
                if c:
                    r = secuencias(b, k + 1, q, j)
                    if r:
                        total += c * r
                if total >= tope:
                    return total
            return total

        return deriva(self.inicio, 0, len(w))

    def arboles(self, w, maximo=2):
        """Hasta `maximo` árboles distintos de w (para mostrar ambigüedad)."""
        tabla = self._tabla(w)
        sal = []

        def gen(x, i, j, camino):
            if not x.isupper():
                if j == i + 1 and w[i] == x:
                    yield (x, [])
                return
            if (x, i, j) not in tabla or (x, i, j) in camino:
                return
            camino = camino | {(x, i, j)}
            for a, b in self.prods:
                if a != x:
                    continue
                for hijos in gen_seq(b, 0, i, j, camino):
                    yield (x, hijos if hijos else [("λ", [])])

        def gen_seq(b, k, p, j, camino):
            if k == len(b):
                if p == j:
                    yield []
                return
            rango = (p + 1,) if not b[k].isupper() else range(p, j + 1)
            for q in rango:
                if q > j:
                    continue
                for t in gen(b[k], p, q, camino):
                    for resto in gen_seq(b, k + 1, q, j, camino):
                        yield [t] + resto

        for t in gen(self.inicio, 0, len(w), frozenset()):
            if t not in sal:
                sal.append(t)
            if len(sal) >= maximo:
                break
        return sal

    def lenguaje(self, n_max, alfabeto=None):
        alfabeto = alfabeto or self.terminales
        return {w for w in palabras(alfabeto, n_max) if self.pertenece(w)}

    # -- formatos -------------------------------------------------------------------------------
    def texto(self, sep=" | ", flecha=" → "):
        orden = []
        for a, _ in self.prods:
            if a not in orden:
                orden.append(a)
        if self.inicio in orden:
            orden.remove(self.inicio); orden.insert(0, self.inicio)
        lineas = []
        for a in orden:
            alts = ["".join(b) if b else "λ" for b in self.de(a)]
            lineas.append(a + flecha + sep.join(alts))
        return lineas

    def latex(self):
        """Producciones en LaTeX, una variable por renglón."""
        def sim(s):
            return {"×": r"\times ", "*": r"*", "|": r"\mid ", "{": r"\{", "}": r"\}", "#": r"\#",
                    "(": "(", ")": ")"}.get(s, s)
        orden = []
        for a, _ in self.prods:
            if a not in orden:
                orden.append(a)
        if self.inicio in orden:
            orden.remove(self.inicio); orden.insert(0, self.inicio)
        lineas = []
        for a in orden:
            alts = ["".join(sim(s) for s in b) if b else r"\lambda" for b in self.de(a)]
            lineas.append(f"{a} &\\to " + r" \mid ".join(alts))
        return lineas

    def bnf(self, nombres=None):
        nombres = nombres or {}
        def nt(v):
            return f"<{nombres.get(v, v)}>"
        orden = []
        for a, _ in self.prods:
            if a not in orden:
                orden.append(a)
        lineas = []
        for a in orden:
            alts = []
            for b in self.de(a):
                if not b:
                    alts.append('""')
                    continue
                partes, buf = [], ""
                for s in b:
                    if s.isupper():
                        if buf:
                            partes.append(f'"{buf}"'); buf = ""
                        partes.append(nt(s))
                    else:
                        buf += s
                if buf:
                    partes.append(f'"{buf}"')
                alts.append(" ".join(partes))
            lineas.append(f"{nt(a)} ::= " + " | ".join(alts))
        return lineas

    def jff(self, ruta):
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "grammar"
        for a, b in self.prods:
            p = ET.SubElement(raiz, "production")
            ET.SubElement(p, "left").text = a
            der = ET.SubElement(p, "right")
            if b:
                der.text = "".join(b)
        _escribir_xml(raiz, ruta)


def limpiar_ternas(prods, inicio="S"):
    """Quita variables no generadoras e inalcanzables de una gramática cuyas variables son ternas o 'S'."""
    es_var = lambda s: isinstance(s, tuple) or s == inicio
    gen = set()
    cambio = True
    while cambio:
        cambio = False
        for a, b in prods:
            if a not in gen and all((not es_var(s)) or s in gen for s in b):
                gen.add(a); cambio = True
    p1 = [(a, b) for a, b in prods if a in gen and all((not es_var(s)) or s in gen for s in b)]
    alc = {inicio}
    pila = [inicio]
    while pila:
        v = pila.pop()
        for a, b in p1:
            if a == v:
                for s in b:
                    if es_var(s) and s not in alc:
                        alc.add(s); pila.append(s)
    return [(a, b) for a, b in p1 if a in alc], gen, alc


def ternas_a_letras(prods, inicio="S"):
    """Gramática con una letra por terna (para JFLAP) y el diccionario usado."""
    letras = [c for c in "ABCDEFGHIJKLMNOPQRTUVWXYZ"]
    nombres = {inicio: "S"}
    for a, b in prods:
        for s in (a, *b):
            if isinstance(s, tuple) and s not in nombres:
                nombres[s] = letras.pop(0)
    g = [(nombres[a], "".join(nombres[s] if isinstance(s, tuple) or s == inicio else s for s in b)) for a, b in prods]
    return Gramatica(g, "S"), nombres


def terna_tex(t):
    if isinstance(t, tuple):
        q, x, p = t
        xs = {"Z": "Z"}.get(x, x)
        return f"[{q}{xs}{p}]"
    return t


def derivacion(arbol, izquierda=True):
    """Formas sentenciales de la derivación más a la izquierda (o derecha) de un árbol."""
    # cada forma es una lista de nodos (árbol) o terminales ya fijos
    forma = [arbol]
    pasos = ["".join(x[0] for x in forma)]
    while True:
        idx = [k for k, x in enumerate(forma) if x[0].isupper()]
        if not idx:
            break
        k = idx[0] if izquierda else idx[-1]
        nodo = forma[k]
        hijos = [h for h in nodo[1] if h[0] != "λ"]
        forma = forma[:k] + hijos + forma[k + 1:]
        pasos.append("".join(x[0] for x in forma) or "λ")
    return pasos


def forest(arbol):
    """Árbol en sintaxis del paquete forest."""
    def etiqueta(s):
        if s == "λ":
            return r"{$\lambda$}"
        if s == "×":
            return r"{$\times$}"
        return "{" + {"(": "(", ")": ")", "{": r"\{", "}": r"\}", "|": r"$\mid$", "#": r"\#"}.get(s, s) + "}"

    def rec(n):
        s, hijos = n
        if not hijos:
            return f"[{etiqueta(s)}, terminal]" if not s.isupper() else f"[{etiqueta(s)}]"
        return f"[{etiqueta(s)} " + " ".join(rec(h) for h in hijos) + "]"
    return rec(arbol)


def comparar(acepta_a, acepta_b, alfabeto, n_max):
    """Palabras de longitud ≤ n_max donde dos criterios no coinciden."""
    return [w for w in palabras(alfabeto, n_max) if bool(acepta_a(w)) != bool(acepta_b(w))]


def elegir(acepta, alfabeto, n_max=10, k=3, rng_semilla=1, n_min=0):
    """3 palabras aceptadas y 3 rechazadas, variadas (corta, media, larga)."""
    si, no = [], []
    for w in palabras(alfabeto, n_max, n_min):
        (si if acepta(w) else no).append(w)

    def repartir(lista):
        if len(lista) <= k:
            return lista
        # la más corta, una de longitud media y una larga
        res = [lista[0]]
        largos = sorted({len(x) for x in lista})
        objetivos = [largos[len(largos) // 2], largos[-1] if len(largos) > 1 else largos[0]]
        for obj in objetivos:
            cands = [x for x in lista if len(x) == obj and x not in res]
            if cands:
                res.append(cands[(len(cands) * 7) // 13 % len(cands)])
        for x in lista:
            if len(res) >= k:
                break
            if x not in res:
                res.append(x)
        return res[:k]
    return repartir(si), repartir(no)


# ----------------------------------------------------------------------------------------------
# Autómatas de pila (semántica de JFLAP: se lee 0 o 1 símbolo, se retira una cadena del tope
# y se apila una cadena con su primer símbolo como nueva cima)
# ----------------------------------------------------------------------------------------------

@dataclass
class AP:
    trans: list                      # (q, lee, retira, p, apila)
    inicial: str
    finales: set = field(default_factory=set)
    fondo: str = "Z"
    estados: list = None

    def __post_init__(self):
        if self.estados is None:
            vs = [self.inicial]
            for q, _, _, p, _ in self.trans:
                for x in (q, p):
                    if x not in vs:
                        vs.append(x)
            for f in sorted(self.finales):
                if f not in vs:
                    vs.append(f)
            self.estados = vs

    def pasos(self, conf, w):
        q, i, pila = conf
        for k, (a, lee, ret, p, ap) in enumerate(self.trans):
            if a != q:
                continue
            if lee and (i >= len(w) or w[i] != lee):
                continue
            if not pila.startswith(ret):
                continue
            yield k, (p, i + len(lee), ap + pila[len(ret):])

    def ejecutar(self, w, modo="final", max_conf=200000, max_pila=None):
        """Devuelve el camino de configuraciones de una corrida que acepta, o None."""
        max_pila = max_pila if max_pila is not None else 2 * len(w) + 8
        ini = (self.inicial, 0, self.fondo)
        padre = {ini: None}
        cola = deque([ini])
        while cola:
            c = cola.popleft()
            q, i, pila = c
            if i == len(w) and ((modo == "final" and q in self.finales) or (modo == "vacia" and pila == "")):
                cam = []
                while c is not None:
                    cam.append(c if padre[c] is None else (c, padre[c][1]))
                    c = padre[c][0] if padre[c] else None
                cam.reverse()
                return [x if isinstance(x[1], int) else x for x in cam]
            for k, d in self.pasos(c, w):
                if len(d[2]) > max_pila or d in padre:
                    continue
                padre[d] = (c, k)
                cola.append(d)
                if len(padre) > max_conf:
                    raise RuntimeError("demasiadas configuraciones")
        return None

    def acepta(self, w, modo="final"):
        return self.ejecutar(w, modo) is not None

    def traza(self, w, modo="final"):
        """Lista de (estado, entrada pendiente, pila, índice de transición) de una corrida aceptada."""
        cam = self.ejecutar(w, modo)
        if cam is None:
            return None
        sal = []
        for x in cam:
            if isinstance(x[0], tuple):
                (q, i, pila), k = x
            else:
                (q, i, pila), k = x, None
            sal.append((q, w[i:], pila, k))
        return sal

    def todas_las_ramas(self, w, max_pila=None, max_nodos=400):
        """Árbol de todas las configuraciones (para mostrar por qué se rechaza)."""
        max_pila = max_pila if max_pila is not None else 2 * len(w) + 8
        nodos = 0

        def rec(c, visto):
            nonlocal nodos
            nodos += 1
            if nodos > max_nodos:
                return (c, None, [])
            hijos = []
            for k, d in self.pasos(c, w):
                if len(d[2]) > max_pila or d in visto:
                    continue
                hijos.append((k, rec(d, visto | {d})))
            return (c, None, hijos)
        ini = (self.inicial, 0, self.fondo)
        return rec(ini, {ini})

    def _renombrar_fondo(self, nuevo):
        """Copia de las transiciones con el fondo Z renombrado (JFLAP siempre empieza con Z en la pila)."""
        r = lambda c: c.replace(self.fondo, nuevo)
        return [(q, a, r(x), p, r(g)) for q, a, x, p, g in self.trans]

    def a_pila_vacia(self, viejo_fondo="Y", vaciar="qv", nuevo_inicial="qi"):
        """Construcción del libro (estado final → pila vacía). El fondo nuevo es Z, como en JFLAP;
        el fondo original se renombra ``viejo_fondo``."""
        tr = [(nuevo_inicial, "", "Z", self.inicial, viejo_fondo + "Z")]
        tr += self._renombrar_fondo(viejo_fondo)
        simbolos = {"Z", viejo_fondo}
        for _, _, x, _, g in tr:
            simbolos |= set(x) | set(g)
        for f in sorted(self.finales):
            for c in sorted(simbolos):
                tr.append((f, "", c, vaciar, ""))
        for c in sorted(simbolos):
            tr.append((vaciar, "", c, vaciar, ""))
        return AP(tr, nuevo_inicial, set(), "Z")

    def a_estado_final(self, viejo_fondo="Y", final="qf", nuevo_inicial="qi"):
        """De aceptación por pila vacía a estado final (fondo nuevo Z; el original se renombra)."""
        tr = [(nuevo_inicial, "", "Z", self.inicial, viejo_fondo + "Z")]
        tr += self._renombrar_fondo(viejo_fondo)
        for q in self.estados:
            tr.append((q, "", "Z", final, ""))
        return AP(tr, nuevo_inicial, {final}, "Z")

    def simbolos_pila(self):
        gam = [self.fondo]
        for _, _, x, _, g in self.trans:
            for c in x + g:
                if c not in gam:
                    gam.append(c)
        return gam

    def normalizar_retiro(self):
        """Toda transición retira exactamente un símbolo (las que retiran λ se abren por cada símbolo Y)."""
        tr = []
        for q, a, x, p, g in self.trans:
            if x == "":
                for y in self.simbolos_pila():
                    tr.append((q, a, y, p, g + y))
            else:
                tr.append((q, a, x, p, g))
        return AP(tr, self.inicial, set(self.finales), self.fondo, list(self.estados))

    def producciones_terna(self, t, inicial=True):
        """Producciones [pXq] que aporta la transición t = (q, a, X, p, γ) (aceptación por pila vacía)."""
        q, a, x, p, g = t
        assert len(x) == 1
        sal = []
        if not g:
            return [((q, x, p), (a,) if a else ())]
        for medios in itertools.product(self.estados, repeat=len(g)):
            # medios[-1] es el estado final r; los anteriores son intermedios
            cuerpo = [a] if a else []
            ant = p
            for sim, sig in zip(g, medios):
                cuerpo.append((ant, sim, sig))
                ant = sig
            sal.append(((q, x, medios[-1]), tuple(cuerpo)))
        return sal

    def a_gic(self):
        """GIC con variables [pXq] para el lenguaje N(M) (cada transición debe retirar un símbolo)."""
        prods = [("S", ((self.inicial, self.fondo, r),)) for r in self.estados]
        aportes = []
        for t in self.trans:
            ps = self.producciones_terna(t)
            aportes.append((t, ps))
            prods += ps
        return prods, aportes

    def es_determinista(self):
        """Condiciones de AP determinista (Hopcroft et al., §6.4) con retiros de un símbolo."""
        for k, (q, a, x, _, _) in enumerate(self.trans):
            for m, (q2, a2, x2, _, _) in enumerate(self.trans):
                if m <= k or q != q2:
                    continue
                if (x.startswith(x2) or x2.startswith(x)) and (a == a2 or a == "" or a2 == ""):
                    return False
        return True

    def para_convertir(self, viejo_fondo="X", inicio="qs", final="qf"):
        """Copia lista para «Convert to Grammar» de JFLAP: fondo nuevo Z, único estado final al retirar Z,
        cada transición retira un símbolo y apila 0 o 2. Devuelve (AP, transiciones auxiliares)."""
        ren = lambda s: s.replace(self.fondo, viejo_fondo)
        base = self.normalizar_retiro()
        gam = [ren(s) for s in base.simbolos_pila()]
        tr = [(inicio, "", "Z", self.inicial, viejo_fondo + "Z")]
        aux = [0]
        k = 0
        for q, a, x, p, g in base.trans:
            x, g = ren(x), ren(g)
            if len(g) in (0, 2):
                tr.append((q, a, x, p, g))
            elif len(g) == 1:
                k += 1
                r = f"r{k}"
                tr.append((q, a, x, r, ""))
                for w in gam + ["Z"]:
                    tr.append((r, "", w, p, g + w))
            else:
                # apila 3 o más: se parte en pasos de dos símbolos
                k += 1
                r = f"r{k}"
                tr.append((q, a, x, r, g[-2:]))
                resto = g[:-2]
                cur = r
                while resto:
                    k += 1
                    nxt = f"r{k}" if len(resto) > 1 else p
                    sim = resto[-1]
                    for w in gam + ["Z"]:
                        tr.append((cur, "", w, nxt if len(resto) == 1 else f"r{k}", sim + w))
                    resto = resto[:-1]
                    cur = f"r{k}"
        for q in self.estados:
            tr.append((q, "", "Z", final, ""))
        return AP(tr, inicio, {final}, "Z")

    def jff(self, ruta, nombres=None, posiciones=None):
        nombres = nombres or {}
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "pda"
        aut = ET.SubElement(raiz, "automaton")
        ids = {q: str(k) for k, q in enumerate(self.estados)}
        for k, q in enumerate(self.estados):
            s = ET.SubElement(aut, "state", id=ids[q], name=nombres.get(q, q))
            x, y = (posiciones or {}).get(q, (100 + 160 * k, 200))
            ET.SubElement(s, "x").text = f"{x:.1f}"
            ET.SubElement(s, "y").text = f"{y:.1f}"
            if q == self.inicial:
                ET.SubElement(s, "initial")
            if q in self.finales:
                ET.SubElement(s, "final")
        for q, lee, ret, p, ap in self.trans:
            t = ET.SubElement(aut, "transition")
            ET.SubElement(t, "from").text = ids[q]
            ET.SubElement(t, "to").text = ids[p]
            for etq, val in (("read", lee), ("pop", ret), ("push", ap)):
                e = ET.SubElement(t, etq)
                if val:
                    e.text = val
        _escribir_xml(raiz, ruta)


# ----------------------------------------------------------------------------------------------
# Máquinas de Turing (una o varias cintas, semántica de JFLAP: L, R, S; blanco □)
# ----------------------------------------------------------------------------------------------

BLANCO = "□"


@dataclass
class MT:
    trans: dict                     # (q, (s1,..,sk)) -> (p, (e1,..,ek), (m1,..,mk))
    inicial: str
    finales: set
    cintas: int = 1
    estados: list = None

    def __post_init__(self):
        if self.estados is None:
            vs = [self.inicial]
            for (q, _), (p, _, _) in self.trans.items():
                for x in (q, p):
                    if x not in vs:
                        vs.append(x)
            for f in sorted(self.finales):
                if f not in vs:
                    vs.append(f)
            self.estados = vs

    @classmethod
    def de_tabla(cls, filas, inicial, finales, cintas=1):
        """filas: 'q, a > p, b, R' (una cinta) o 'q, a|b > p, c|d, R|L' (varias)."""
        tr = {}
        for f in filas:
            izq, der = f.split(">")
            q, s = [x.strip() for x in izq.split(",")]
            p, e, m = [x.strip() for x in der.split(",")]
            s = tuple(x.replace("B", BLANCO) if x == "B" else x for x in s.split("|"))
            e = tuple(x.replace("B", BLANCO) if x == "B" else x for x in e.split("|"))
            m = tuple(m.split("|"))
            if (q, s) in tr:
                raise ValueError(f"no determinista: {q}, {s}")
            tr[(q, s)] = (p, e, m)
        return cls(tr, inicial, set(finales), cintas)

    def correr(self, w, max_pasos=20000, cintas_ini=None):
        cintas = [dict(enumerate(w))] + [dict() for _ in range(self.cintas - 1)]
        if cintas_ini:
            cintas = [dict(enumerate(x)) for x in cintas_ini]
        cab = [0] * self.cintas
        q = self.inicial
        historia = []
        for paso in range(max_pasos + 1):
            historia.append((q, [dict(c) for c in cintas], list(cab)))
            simb = tuple(cintas[k].get(cab[k], BLANCO) for k in range(self.cintas))
            if (q, simb) not in self.trans:
                return ("acepta" if q in self.finales else "rechaza"), historia, cintas, cab, q
            p, esc, mov = self.trans[(q, simb)]
            for k in range(self.cintas):
                if esc[k] == BLANCO:
                    cintas[k].pop(cab[k], None)
                else:
                    cintas[k][cab[k]] = esc[k]
                cab[k] += {"R": 1, "L": -1, "S": 0}[mov[k]]
            q = p
            # JFLAP detiene al entrar a un estado final
            if q in self.finales:
                historia.append((q, [dict(c) for c in cintas], list(cab)))
                return "acepta", historia, cintas, cab, q
        return "inconcluso", historia, cintas, cab, q

    @staticmethod
    def contenido(cinta):
        if not cinta:
            return ""
        a, b = min(cinta), max(cinta)
        return "".join(cinta.get(i, BLANCO) for i in range(a, b + 1)).strip(BLANCO)

    @staticmethod
    def di(q, cinta, cabeza):
        """Descripción instantánea X1…Xi−1 q Xi…Xn."""
        idx = set(cinta) | {cabeza}
        a, b = min(idx), max(idx)
        izq = "".join(cinta.get(i, BLANCO) for i in range(a, cabeza))
        der = "".join(cinta.get(i, BLANCO) for i in range(cabeza, b + 1))
        izq = izq.lstrip(BLANCO)
        der = der.rstrip(BLANCO) or BLANCO
        return izq, q, der

    def jff(self, ruta, nombres=None, posiciones=None):
        nombres = nombres or {}
        raiz = ET.Element("structure")
        ET.SubElement(raiz, "type").text = "turing"
        if self.cintas > 1:
            ET.SubElement(raiz, "tapes").text = str(self.cintas)
        aut = ET.SubElement(raiz, "automaton")
        ids = {q: str(k) for k, q in enumerate(self.estados)}
        for k, q in enumerate(self.estados):
            # JFLAP 7.1 guarda los estados de una MT como «block» (bloques de construcción)
            # (las de varias cintas, como «state»)
            if self.cintas == 1:
                s = ET.SubElement(aut, "block", id=ids[q], name=nombres.get(q, q))
                ET.SubElement(s, "tag").text = "Machine0"
            else:
                s = ET.SubElement(aut, "state", id=ids[q], name=nombres.get(q, q))
            x, y = (posiciones or {}).get(q, (100 + 160 * k, 200))
            ET.SubElement(s, "x").text = f"{x:.1f}"
            ET.SubElement(s, "y").text = f"{y:.1f}"
            if q == self.inicial:
                ET.SubElement(s, "initial")
            if q in self.finales:
                ET.SubElement(s, "final")
        for (q, sim), (p, esc, mov) in self.trans.items():
            t = ET.SubElement(aut, "transition")
            ET.SubElement(t, "from").text = ids[q]
            ET.SubElement(t, "to").text = ids[p]
            for k in range(self.cintas):
                at = {"tape": str(k + 1)} if self.cintas > 1 else {}
                for etq, val in (("read", sim[k]), ("write", esc[k]), ("move", mov[k])):
                    e = ET.SubElement(t, etq, **at)
                    if etq == "move" or val != BLANCO:
                        e.text = val
        _escribir_xml(raiz, ruta)


def _escribir_xml(raiz, ruta):
    ET.indent(raiz, space="  ")
    arbol = ET.ElementTree(raiz)
    arbol.write(ruta, encoding="UTF-8", xml_declaration=True)
