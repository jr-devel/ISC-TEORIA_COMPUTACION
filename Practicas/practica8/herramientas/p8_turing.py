"""Práctica 8, Ejercicio 1: máquinas de Turing de la Lista 7 (393–408) con JFLAP y con el simulador del software.

Para cada máquina de ``p8_catalogo.py``:

1. la carga con ``src/nucleo/turing.py`` y la verifica con todas las entradas cortas (lenguaje o función);
2. elige las cadenas de prueba (cinco del lenguaje y cinco que no lo son, o al menos cinco entradas de una
   función) y las cadenas del paso a paso;
3. con ``--capturar`` ejecuta JFLAP 7.1 (Multiple Run y Step) y guarda lo que respondió en
   ``tests/datos/jflap_p8.json``;
4. escribe ``docs/practica8/01-maquinas-jflap.md``.

Uso (desde la raíz del repositorio): python3 herramientas/p8_turing.py [--capturar]
"""
from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from p8_catalogo import CATALOGO  # noqa: E402
from nucleo.turing import ACEPTA, BLANCO, INCONCLUSO, RECHAZA, MaquinaTuring, SimulacionMT, mostrar  # noqa: E402

DIR = os.path.join(RAIZ, "automatas", "practica8")
IMG = os.path.join(RAIZ, "evidencias", "practica8", "jflap")
DATOS = os.path.join(RAIZ, "tests", "datos", "jflap_p8.json")
DOC = os.path.join(RAIZ, "docs", "practica8", "01-maquinas-jflap.md")
CAP = os.environ.get("TC_CAPTURAS", os.path.join(RAIZ, "herramientas", "capturas-jflap"))
TAREA7 = os.environ.get("TC_TAREA7", "/home/claude/entrega/tareas/tarea7/jff")


def bal(w):
    d = 0
    for c in w:
        d += 1 if c == "(" else -1
        if d < 0:
            return False
    return d == 0


def abc(w):
    k = len(w) // 3
    return len(w) % 3 == 0 and w == "a" * k + "b" * k + "c" * k


def aiba(w):
    if w.count("b") != 1:
        return False
    x, y = w.split("b")
    return set(x + y) <= {"a"} and len(x) == len(y)


def s396(w):
    v = bin(int(w or "0", 2) + 4)[2:]
    return v.zfill(len(w)) if len(w) >= 3 else v


def s404(w):
    sal, unos = [], 0
    for c in w:
        if c == "1":
            unos += 1
            sal.append("0" if unos % 2 == 1 else "1")
        else:
            sal.append("0")
    return "".join(sal)


def s401(w):
    return bin(len(w) % 3)[2:]


def mult(w):
    a, b = w.split("*")
    return "1" * (len(a) * len(b))


# tipo, Σ, predicado (lenguaje) o salida (función), longitud de la verificación exhaustiva, entradas extra
INFO = {
    "393": ("lenguaje", "01", lambda w: w.count("0") == w.count("1"), 10, None, "Números binarios con tantos 0 como 1"),
    "394": ("lenguaje", "01", lambda w: w.count("1") == w.count("0") + 1, 10, None, "Números binarios con $n$ ceros y $n + 1$ unos"),
    "395": ("lenguaje", "abc", abc, 7, None, "$a^nb^nc^n$"),
    "396": ("funcion", "01", s396, 9, None, "Suma $100_2$ a un binario"),
    "397": ("funcion", "01", lambda w: bin(int(w, 2) + 3)[2:].zfill(len(w)) if w else "11", 9, None, "Suma $11_2$ a un binario"),
    "398": ("funcion", "01", lambda w: w + w[::-1], 8, None, "$w \\mapsto ww^R$"),
    "399": ("funcion", "1", lambda w: bin(len(w))[2:], 15, None, "Unario a binario"),
    "400": ("funcion", "ab", lambda w: w[::-1], 8, None, "Invierte la cadena"),
    "401": ("funcion", "1", s401, 15, None, "$n \\bmod 3$ en unario → binario"),
    "402": ("generador", "a", None, 0, None, "Genera $a^{2i}$, $i \\ge 1$"),
    "403": ("generador", "01", None, 0, None, "Genera $\\{0, 1\\}^*$ en orden canónico"),
    "404": ("funcion", "01", s404, 10, None, "Análisis de la máquina dada"),
    "405": ("funcion", "1+", lambda w: "1" * w.count("1"), 9,
            lambda w: w.count("+") == 1, "Suma en unario"),
    "406": ("lenguaje", "()", bal, 12, None, "Paréntesis balanceados"),
    "407": ("funcion", "1*", mult, 7, lambda w: w.count("*") == 1, "Producto en unario (dos cintas)"),
    "408": ("lenguaje", "ab", aiba, 11, None, "$a^iba^i$ (dos cintas)"),
}


def palabras(alfabeto, n):
    for k in range(n + 1):
        for t in itertools.product(alfabeto, repeat=k):
            yield "".join(t)


def esparcir(lista, k=5):
    if len(lista) <= k:
        return list(lista)
    paso = (len(lista) - 1) / (k - 1)
    return [lista[round(i * paso)] for i in range(k)]


def maquina(clave) -> MaquinaTuring:
    c = CATALOGO[clave]
    m = MaquinaTuring.de_texto("\n".join(c["transiciones"]), c["inicial"], c["finales"], INFO[clave][1],
                               nombre=f"lista7-{clave}", permitir_s=True)
    return m


def contenido_cinta(r, cinta=0):
    return r.final.cintas[cinta].contenido


def verificar(clave, m):
    tipo, sigma, f, n, valida, _ = INFO[clave]
    if tipo == "generador":
        return 0
    cuenta = 0
    for w in palabras(sigma, n):
        r = m.correr(w, 20000)
        assert r.resultado != INCONCLUSO, (clave, w)
        if tipo == "lenguaje":
            assert (r.resultado == ACEPTA) == f(w), (clave, w, r.resultado)
        else:
            ok = valida(w) if valida else True
            assert (r.resultado == ACEPTA) == ok, (clave, w, r.resultado)
            if ok:
                salida = contenido_cinta(r, 1 if m.cintas > 1 else 0)
                assert salida == f(w), (clave, w, salida, f(w))
        cuenta += 1
    return cuenta


def elegir(clave, m):
    tipo, sigma, f, n, valida, _ = INFO[clave]
    entradas = CATALOGO[clave]["entradas"] or []
    if tipo == "lenguaje":
        si = [w for w in palabras(sigma, min(n, 9)) if f(w)]
        no = [w for w in palabras(sigma, 7) if not f(w)]
        if clave == "395":                       # lenguaje escaso: se agregan aaabbbccc y a⁴b⁴c⁴
            si += ["aaabbbccc", "aaaabbbbcccc"]
        si_el = ([""] if "" in si else []) + esparcir([w for w in si if w][:60], 5 - (1 if "" in si else 0))
        no_el = ([""] if "" in no else []) + esparcir([w for w in no if w], 5 - (1 if "" in no else 0))
        # las de la Tarea 7 también entran (son las que se usaron entonces)
        for w in entradas:
            (si_el if f(w) else no_el).append(w)
        return list(dict.fromkeys(si_el)), list(dict.fromkeys(no_el))
    if tipo == "funcion":
        extra = {"396": ["", "111"], "397": ["11"], "398": ["10"], "399": ["1111"], "400": ["baab"], "401": ["11111111"],
                 "404": ["0"], "405": ["1+1", "11+"], "407": ["1*1", "111*11"]}.get(clave, [])
        todas = list(dict.fromkeys(entradas + extra))
        return [w for w in todas if not valida or valida(w)], [w for w in todas if valida and not valida(w)]
    return [], []


# ======================================================================== JFLAP
def jflap(clase, lineas, ordenes, res, propiedades=(), limite=None):
    with open(ordenes, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    if os.path.exists(res):
        os.remove(res)
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", "java", *propiedades, "-cp",
                    f"{CAP}/JFLAP7.1.jar{os.pathsep}{CAP}/build", clase, ordenes, res] + ([str(limite)] if limite else []),
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2400)
    salida = {}
    for linea in open(res, encoding="utf-8"):
        partes = linea.rstrip("\n").split("\t")
        salida[partes[0]] = partes          # ruta del .jff (Captura) o de la imagen (Especial)
    return salida


# ======================================================================== Markdown
def cel(s):
    return "□" if s == BLANCO else s


def md_w(w):
    return f"`{w}`" if w else "λ"


def tabla_delta(m: MaquinaTuring) -> str:
    if m.cintas == 1:
        cols = list(m.alfabeto_cinta)
        filas = ["| δ | " + " | ".join(cel(x) for x in cols) + " |", "|---|" + "---|" * len(cols)]
        for q in m.estados:
            marca = ("→" if q == m.inicial else "") + ("*" if q in m.finales else "")
            celdas = []
            for x in cols:
                t = m.delta.get((q, (x,)))
                celdas.append(f"({t.destino}, {cel(t.escribe[0])}, {t.mueve[0]})" if t else "—")
            filas.append(f"| {marca}{q} | " + " | ".join(celdas) + " |")
        return "\n".join(filas)
    filas = ["| Estado | Lee (cinta 1, cinta 2) | Destino | Escribe | Mueve |", "|---|---|---|---|---|"]
    for t in m.transiciones:
        filas.append(f"| {t.origen} | ({', '.join(map(cel, t.lee))}) | {t.destino} | ({', '.join(map(cel, t.escribe))}) | "
                     f"({', '.join(t.mueve)}) |")
    return "\n".join(filas) + "\n\nUna celda que no aparece significa que la máquina se detiene."


DETIENE = {
    "393": "Sí. Cada pasada tacha dos símbolos o se detiene, así que hay a lo más $|w|/2 + 1$ pasadas de $O(|w|)$ pasos.",
    "394": "Sí. Tacha un 1 en una sola pasada (o se detiene si no hay) y después hace lo mismo que 393, que siempre se detiene.",
    "395": "Sí. Cada pasada tacha una $a$, una $b$ y una $c$ o se detiene; la comprobación final es un solo recorrido. "
           "$\\{a^nb^nc^n\\}$ no es independiente del contexto, pero sí recursivo.",
    "396": "Sí. Recorre la entrada hasta el final, el acarreo avanza a la izquierda a lo más $|w| + 1$ celdas y regresa al inicio.",
    "397": "Sí. Son dos sumas de 1 con acarreo y tres recorridos de la entrada, cada uno de longitud acotada.",
    "398": "Sí. Cada vuelta marca un símbolo de $w$ que no estaba marcado, así que hay $|w|$ vueltas y una pasada final.",
    "399": "Sí. Cada vuelta tacha un 1 de la entrada; tras $n$ vueltas se borran las marcas y se detiene.",
    "400": "Sí. Como en 398, cada vuelta marca un símbolo; tras $|w|$ vueltas se borra el original y se detiene.",
    "401": "Sí. Recorre la entrada una sola vez y escribe a lo más dos dígitos.",
    "402": "No. Es un enumerador: escribe en la cinta, una tras otra, las palabras $aa$, $aaaa$, $aaaaaa$, $\\ldots$ y nunca se detiene; "
           "no tiene estados de aceptación.",
    "403": "No. Es un enumerador: escribe en la cinta $\\lambda$, 0, 1, 00, 01, 10, 11, 000, $\\ldots$ y nunca se detiene; no "
           "tiene estados de aceptación.",
    "404": "Sí. Recorre la entrada una sola vez de izquierda a derecha y se detiene en $q_2$ al llegar al blanco.",
    "405": "Sí. Recorre la entrada una vez hasta el blanco y retrocede una celda; con una entrada mal formada se detiene en un "
           "estado que no es de aceptación.",
    "406": "Sí. Cada vuelta tacha un «)» y su «(», o se detiene; la revisión final es un solo recorrido.",
    "407": "Sí. Por cada 1 del primer factor recorre una vez el segundo; con una entrada mal formada se detiene en un estado "
           "que no es de aceptación.",
    "408": "Sí. Las dos cabezas avanzan en cada paso sobre la cinta 1, así que hace a lo más $|w| + 1$ pasos.",
}


def sin_tupla(idea: str) -> str:
    """407 y 408 traen la tupla dentro de la idea; aquí se escribe aparte."""
    corte = idea.find(" $M = (")
    return idea[:corte] if corte > 0 else idea


def conjunto(nombre: str, elementos: list[str]) -> str:
    """$Q = \\{a$, $b$, …, $z\\}$: un bloque de matemáticas por elemento para que LaTeX pueda cortar el renglón."""
    if not elementos:
        return f"${nombre} = \\varnothing$"
    if len(elementos) == 1:
        return f"${nombre} = \\{{{elementos[0]}\\}}$"
    medio = "".join(f", ${e}$" for e in elementos[1:-1])
    return f"${nombre} = \\{{{elementos[0]}$" + medio + f", ${elementos[-1]}\\}}$"


def tupla_md(m: MaquinaTuring) -> str:
    gamma = ["\\square" if s == BLANCO else "\\#" if s == "#" else s for s in m.alfabeto_cinta]
    sigma = ["\\#" if s == "#" else s for s in m.alfabeto]
    return (f"$M = (Q, \\Sigma, \\Gamma, \\delta, {m.inicial}, \\square, F)$ con {conjunto('Q', list(m.estados))}, "
            f"{conjunto('\\Sigma', sigma)}, {conjunto('\\Gamma', gamma)}, {conjunto('F', m.orden(m.finales))}"
            + (f" y {m.cintas} cintas" if m.cintas > 1 else "") + ".")


def ids_md(m, w, maximo=40):
    s = SimulacionMT(m, w, 20000)
    s.completar()
    confs = s.configuraciones
    if m.cintas == 1:
        dis = [c.di() for c in confs]
        if len(dis) > maximo:
            dis = dis[: maximo // 2] + ["⋯"] + dis[-maximo // 2:]
        texto = " ⊢ ".join(d.replace(BLANCO, "□") for d in dis)
        return f"```text\n{partir(texto)}\n```", s
    filas = ["| Paso | Estado | Cinta 1 | Cinta 2 |", "|---:|---|---|---|"]
    indices = list(range(len(confs)))
    if len(indices) > maximo:
        indices = indices[: maximo // 2] + indices[-maximo // 2:]
    for i in indices:
        c = confs[i]
        filas.append(f"| {i} | {c.estado} | `{c.di(0).replace(c.estado, '', 1).strip().replace(BLANCO, '□')}` | "
                     f"`{c.di(1).replace(c.estado, '', 1).strip().replace(BLANCO, '□')}` |")
    return "\n".join(filas) + "\n\n(En cada cinta, la cabeza está sobre el primer símbolo después del espacio donde iba el estado.)", s


def partir(texto, ancho=96):
    """Parte las descripciones instantáneas en renglones de a lo más ``ancho`` caracteres (por los ⊢)."""
    piezas, renglon, salida = texto.split(" ⊢ "), "", []
    for p in piezas:
        candidato = (renglon + " ⊢ " + p) if renglon else p
        if len(candidato) > ancho and renglon:
            salida.append(renglon + " ⊢")
            renglon = p
        else:
            renglon = candidato
    salida.append(renglon)
    return "\n".join(salida)


def explicacion_s(m: MaquinaTuring) -> str:
    con_s = [t for t in m.transiciones if "S" in t.mueve]
    if not con_s:
        return ""
    if m.cintas > 1:
        texto = ("Usa el movimiento S de JFLAP (la cabeza no se mueve) en " + ("la transición " if len(con_s) == 1 else
                 "las transiciones ") + ", ".join(f"`{t.texto}`" for t in con_s) + ". En las máquinas de varias cintas, "
                 "Hopcroft et al. (2007, §8.5.1) permiten que cada cabeza se mueva a la izquierda, a la derecha o se quede en "
                 "su lugar, así que el movimiento S es parte del modelo. ")
        if all(set(t.mueve) == {"S"} for t in con_s):
            return texto + ("Aquí todas las cabezas se quedan en su lugar, así que con sólo L y R basta un estado auxiliar: "
                            "la transición mueve todas las cabezas a la derecha y el estado auxiliar, con cualquier símbolo, "
                            "las regresa a la izquierda sin cambiar las cintas.")
        return texto + ("Donde una cabeza se mueve y otra se queda, no se puede sustituir con L y R transición por "
                        "transición: en cada paso se mueven todas las cabezas, de modo que después de $k$ pasos el "
                        "desplazamiento de cada una tiene la paridad de $k$, y esa transición produce desplazamientos de "
                        "paridad distinta. Para eliminar S habría que cambiar la representación (por ejemplo, simular las "
                        "cintas en una sola, Hopcroft et al., 2007, teorema 8.9).")
    sin = m.sin_movimiento_s()
    nuevas = [t for t in sin.transiciones if t not in m.transiciones]
    return ("**Movimiento S.** Usa S (la cabeza se queda en su lugar) en " + ", ".join(f"`{t.texto}`" for t in con_s) +
            ". Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier "
            "símbolo, lo deja igual y regresa a la izquierda: " + ", ".join(f"`{t.texto}`" for t in nuevas) +
            ". Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.")


def main():
    capturar = "--capturar" in sys.argv
    os.makedirs(DIR, exist_ok=True)
    os.makedirs(IMG, exist_ok=True)
    trabajos = []
    for clave in CATALOGO:
        m = maquina(clave)
        n = verificar(clave, m)
        si, no = elegir(clave, m)
        origen = os.path.join(TAREA7, f"lista7-{clave}.jff")
        destino = os.path.join(DIR, f"lista7-{clave}.jff")
        if os.path.exists(origen):
            shutil.copy(origen, destino)              # el .jff de la Tarea 7 (con las posiciones acomodadas)
        else:
            m.a_jff(destino)
        importada = MaquinaTuring.de_jff(destino, INFO[clave][1])
        assert set(importada.transiciones) == set(m.transiciones), clave
        tipo = INFO[clave][0]
        if tipo == "generador":
            entrada, pasos = CATALOGO[clave]["pasos"]
            paso_si, paso_no = ("", pasos), None
        else:
            w_si = next((w for w in si if 2 <= len(w) <= 6), si[0])
            # la rechazada que más pasos da antes de detenerse (la más ilustrativa), sin pasar de 6 símbolos
            cortas = [w for w in no if len(w) <= 6] or no
            w_no = max(cortas, key=lambda w: (m.correr(w).pasos, -len(w))) if cortas else None
            paso_si = (w_si, m.correr(w_si).pasos)
            paso_no = (w_no, m.correr(w_no).pasos) if w_no is not None else None
        trabajos.append(dict(id=clave, m=m, n=n, si=si, no=no, paso_si=paso_si, paso_no=paso_no, jff=destino, tipo=tipo))
        print(clave, tipo, n, si, no, paso_si, paso_no, flush=True)

    datos = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) and not capturar else {}
    if capturar:
        multiples, pasos = [], []
        for t in trabajos:
            if t["tipo"] != "generador" and t["id"] != "407":       # 407: el Multiple Run de JFLAP no termina
                multiples.append(f"{t['jff']}\t{IMG}/lista7-{t['id']}-multiple.png\t" + "\x1f".join(t["si"] + t["no"]))
            w, k = t["paso_si"]
            pasos.append(f"pasotm\t{t['jff']}\t{IMG}/lista7-{t['id']}-paso-{'generada' if t['tipo'] == 'generador' else 'aceptada'}.png\t{w}\t{k}")
            if t["paso_no"]:
                w, k = t["paso_no"]
                pasos.append(f"pasotm\t{t['jff']}\t{IMG}/lista7-{t['id']}-paso-rechazada.png\t{w}\t{k}")
        res_m = jflap("Captura", multiples, os.path.join(IMG, ".multiples.txt"), os.path.join(IMG, ".res-multiples.txt"), (), 30000)
        res_p = jflap("Especial", pasos, os.path.join(IMG, ".pasos.txt"), os.path.join(IMG, ".res-pasos.txt"))
        for t in trabajos:
            d = {"tipo": t["tipo"], "sigma": INFO[t["id"]][1]}
            r = res_m.get(t["jff"])
            if r:
                d["multiple"] = {"estado": r[1], "cadenas": t["si"] + t["no"], "veredictos": re.findall("Accept|Reject", r[2] if len(r) > 2 else "")}
            d["pasos"] = {}
            for nombre in ("aceptada", "rechazada", "generada"):
                png = f"{IMG}/lista7-{t['id']}-paso-{nombre}.png"
                if png in res_p:
                    w, k = t["paso_si"] if nombre != "rechazada" else t["paso_no"]
                    d["pasos"][nombre] = {"cadena": w, "pasos": k, "estado": res_p[png][1]}
            datos[t["id"]] = d
        os.makedirs(os.path.dirname(DATOS), exist_ok=True)
        json.dump(datos, open(DATOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    escribir(trabajos, datos)


def escribir(trabajos, datos):
    s = ["# Ejercicio 1. Máquinas de Turing de la Lista 7 en JFLAP", "",
         "Se sigue la notación de Hopcroft, Motwani y Ullman (2007, cap. 8): $M = (Q, \\Sigma, \\Gamma, \\delta, q_0, B, F)$; "
         "el blanco $B$ (que JFLAP dibuja □) está en $\\Gamma$ pero no en $\\Sigma$, y la cabeza empieza sobre el primer símbolo "
         "de la entrada. $\\delta(q, X) = (p, Y, D)$: en $q$ leyendo $X$, escribe $Y$, mueve la cabeza en la dirección $D$ y "
         "pasa a $p$. La máquina se detiene cuando no hay transición o al entrar a un estado de aceptación (así lo hace JFLAP); "
         "acepta si se detiene en un estado de aceptación y rechaza si se detiene en otro. Las descripciones instantáneas se "
         "escriben $X_1 \\cdots X_{i-1}\\, q\\, X_i \\cdots X_n$.", "",
         "En la tabla de transiciones hay una fila por estado y una columna por símbolo de cinta: la celda es "
         "$(p, Y, D)$, y «—» indica que la máquina se detiene; → marca el estado inicial y * los de aceptación.", "",
         "Cada máquina se verificó con `herramientas/p8_turing.py`, que la corre en el simulador del software con **todas** las "
         "entradas hasta cierta longitud. Después se corrieron en JFLAP 7.1 las mismas cadenas (*Input → Multiple Run*) y el paso "
         "a paso de una aceptada y una rechazada (*Input → Step*). Las respuestas de JFLAP están en `tests/datos/jflap_p8.json` "
         "y los `.jff` en `automatas/practica8/`.", "",
         "| Ejercicio | Qué hace | Tipo | Cintas | Estados | Verificada con | ¿Se detiene siempre? |",
         "|----|--------------|------|---:|---:|------|--------|"]
    for t in trabajos:
        m = t["m"]
        ver = f"{t['n']} entradas" if t["n"] else "paso a paso"
        siempre = "no: es un generador" if t["tipo"] == "generador" else "sí: recursivo" if t["tipo"] == "lenguaje" else "sí"
        s.append(f"| [{t['id']}](#ejercicio-{t['id']}) | {INFO[t['id']][5]} | {t['tipo'].replace('funcion', 'función')} | {m.cintas} | {len(m.estados)} | {ver} | {siempre} |")
    for t in trabajos:
        m, c, d = t["m"], CATALOGO[t["id"]], datos.get(t["id"], {})
        s += ["", f"## Ejercicio {t['id']}", "", f"**Enunciado.** {c['enunciado']}", "", sin_tupla(c["idea"]), "", tupla_md(m), "", tabla_delta(m), ""]
        e = explicacion_s(m)
        if e:
            s += [e, ""]
        if t["tipo"] != "generador":
            mult = d.get("multiple", {})
            ver = dict(zip(mult.get("cadenas", []), mult.get("veredictos", []))) if mult.get("veredictos") and \
                len(mult["veredictos"]) == len(mult["cadenas"]) else {}
            cintas = "Cinta 2 al final" if m.cintas > 1 else "Cinta al final"
            s += ["| Entrada | Software | Pasos | " + cintas + " | JFLAP |", "|---|---|---:|---|---|"]
            for w in t["si"] + t["no"]:
                r = m.correr(w)
                cinta = r.final.cintas[1 if m.cintas > 1 else 0].contenido.replace(BLANCO, "□")
                s.append(f"| {md_w(w)} | {r.resultado} | {r.pasos} | {md_w(cinta) if cinta else 'vacía'} | {ver.get(w, '—')} |")
            s.append("")
            if t["tipo"] == "lenguaje":
                s.append(f"La máquina coincide con la definición del lenguaje en las {t['n']} entradas de longitud ≤ {INFO[t['id']][3]}.")
            else:
                s.append(f"En las {t['n']} entradas de longitud ≤ {INFO[t['id']][3]}, la cinta final es la esperada"
                         + (" y las entradas mal formadas se rechazan." if INFO[t["id"]][4] else "."))
            if t["id"] != "407":
                s += ["", f"![Multiple Run de {t['id']} en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-{t['id']}-multiple.png)"]
            else:
                s += ["", "Con esta máquina de dos cintas, *Multiple Run* de JFLAP no termina; las corridas se muestran con *Step*."]
        w, k = t["paso_si"]
        texto, sim = ids_md(m, w, 60 if t["tipo"] != "generador" else 30)
        if t["tipo"] == "generador":
            sim = SimulacionMT(m, "", k)
            sim.completar()
            cinta = sim.actual.cintas[0].contenido.replace(BLANCO, "□")
            s += ["", f"**Simulación.** Es un enumerador: nunca se detiene. Con la cinta vacía, después de {k} pasos la cinta "
                  f"contiene `{cinta}` (con un límite de {k} pasos, el simulador del software informa *inconcluso*).", "",
                  f"![JFLAP después de {k} pasos con Step.](../../evidencias/practica8/jflap/lista7-{t['id']}-paso-generada.png)"]
        else:
            etiqueta = "aceptada" if t["tipo"] == "lenguaje" else "con entrada válida"
            s += ["", f"**Descripciones instantáneas de {md_w(w)}** ({etiqueta}, {k} pasos):", "", texto, "",
                  f"![JFLAP con {w or 'λ'} después de {k} pasos con Step: la máquina se detuvo en {sim.actual.estado}.]"
                  f"(../../evidencias/practica8/jflap/lista7-{t['id']}-paso-aceptada.png)"]
            if t["paso_no"]:
                w, k = t["paso_no"]
                texto, sim = ids_md(m, w)
                s += ["", f"**Descripciones instantáneas de {md_w(w)}** (rechazada, {k} pasos; se detiene en {sim.actual.estado}, "
                      f"que no es de aceptación):", "", texto, "",
                      f"![JFLAP con {w or 'λ'} después de {k} pasos con Step: se detuvo en {sim.actual.estado}.]"
                      f"(../../evidencias/practica8/jflap/lista7-{t['id']}-paso-rechazada.png)"]
        s += ["", "**¿Se detiene con toda entrada?** " + DETIENE[t["id"]] + {
            "lenguaje": f" En las {t['n']} entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje "
                        "que reconoce no sólo es recursivamente enumerable: es **recursivo**.",
            "funcion": f" En las {t['n']} entradas probadas se detuvo siempre: calcula una función total.",
            "generador": ""}[t["tipo"]]]
    s += ["", "## Reproducir", "", "```bash", "python3 herramientas/p8_turing.py              # verifica y reescribe este documento",
          "python3 herramientas/p8_turing.py --capturar   # además vuelve a correr JFLAP", "```", ""]
    os.makedirs(os.path.dirname(DOC), exist_ok=True)
    open(DOC, "w", encoding="utf-8").write("\n".join(s))


if __name__ == "__main__":
    main()
