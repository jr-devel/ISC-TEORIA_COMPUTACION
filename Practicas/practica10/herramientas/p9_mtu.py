"""Práctica 9, Ejercicio 2: las tres máquinas, sus codificaciones y las 18 simulaciones en la MTU.

Uso (desde la raíz del repositorio):
    python3 herramientas/p9_mtu.py              # .jff de las máquinas, codificaciones y documento 02
    python3 herramientas/p9_mtu.py --capturar   # además corre todo en JFLAP 7.1 y toma las capturas

Con --capturar se necesitan JFLAP 7.1 y las clases de herramientas/capturas-jflap compiladas
(TC_CAPTURAS apunta a esa carpeta) y, para la comparación, la MTU de lyhng/universal-tm (LYHNG apunta a su
src/main.jff). Lo que responde JFLAP se guarda en tests/datos/jflap_p9.json, que usan las pruebas.
"""

import json
import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from nucleo.turing import BLANCO, MaquinaTuring, mostrar  # noqa: E402
from nucleo.universal import cargar_mtu, codificar, ejecutar  # noqa: E402
from p9_maquinas import MAQUINAS, esperado  # noqa: E402

DIR_M = os.path.join(RAIZ, "automatas", "practica9", "maquinas")
DIR_U = os.path.join(RAIZ, "automatas", "practica9", "mtu")
IMG = os.path.join(RAIZ, "evidencias", "practica9", "jflap")
DOC = os.path.join(RAIZ, "docs", "practica9", "02-mtu-jflap.md")
DATOS = os.path.join(RAIZ, "tests", "datos", "jflap_p9.json")
COD = os.path.join(RAIZ, "automatas", "practica9", "codificaciones.txt")
CAP = os.environ.get("TC_CAPTURAS", os.path.join(RAIZ, "herramientas", "capturas-jflap"))
LYHNG = os.environ.get("LYHNG", "")
MTU_C = os.path.join(DIR_U, "mtu-corregida.jff")
MTU_O = os.path.join(DIR_U, "copstein-melo-jflap71.jff")


def maquina(d):
    return MaquinaTuring.de_texto(d["texto"], d["inicial"], d["finales"], d["sigma"], [], "B", d["clave"], permitir_s=True)


# ======================================================================== formato de lyhng (CS 154)
def lyhng(m: MaquinaTuring, w: str) -> str:
    """w primero (símbolos en unario, 0 entre ellos), luego cada regla «D origen 0 lee 0 destino 0 escribe 0 mov»
    y al final «F» con los estados de aceptación. Estado inicial = 1, blanco = 1, L = 1, R = 11. No tiene S:
    se usa la máquina equivalente sin S (Práctica 8)."""
    m = m.sin_movimiento_s() if m.usa_s() else m
    estados = {m.inicial: 1}
    for q in m.estados:
        estados.setdefault(q, len(estados) + 1)
    simbolos = {BLANCO: 1}
    for s in sorted(m.alfabeto, key=lambda x: (x not in "01", x)) + [x for x in m.alfabeto_cinta if x not in m.alfabeto]:
        simbolos.setdefault(s, len(simbolos) + 1)
    u = lambda n: "1" * n  # noqa: E731
    reglas = "".join("D" + "0".join([u(estados[t.origen]), u(simbolos[t.lee[0]]), u(estados[t.destino]),
                                      u(simbolos[t.escribe[0]]), u(1 if t.mueve[0] == "L" else 2)]) for t in m.transiciones)
    finales = "F" + "0".join(u(estados[f]) for f in m.orden(m.finales))
    return "0".join(u(simbolos[s]) for s in w) + reglas + finales


# ======================================================================== JFLAP
def jflap(clase, lineas, nombre, propiedades=()):
    ordenes, res = os.path.join(IMG, f".{nombre}.txt"), os.path.join(IMG, f".res-{nombre}.txt")
    with open(ordenes, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    if os.path.exists(res):
        os.remove(res)
    subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1600x1000x24", "java", "-Xmx3g", *propiedades, "-cp",
                    f"{CAP}/JFLAP7.1.jar{os.pathsep}{CAP}/build", clase, ordenes, res],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=7200)
    return [linea.rstrip("\n").split("\t") for linea in open(res, encoding="utf-8")]


def cinta_jflap(texto: str, k: int) -> tuple[str, str]:
    """De la salida de CorrerTM: el contenido de la cinta k (sin la marca de la cabeza) y el símbolo bajo la cabeza."""
    c = texto.split("|")[k]
    bajo = c[c.index("[") + 1] if "[" in c else ""
    return c.replace("[", "").replace("]", "").replace(" ", ""), bajo


def decodificar_cinta2(c: str, nombres: dict) -> str:
    from nucleo.universal import nombre_simbolo
    import re
    return "".join(nombre_simbolo(len(b), nombres) for b in re.findall("0+", c)).strip(BLANCO)


def correr_jflap(casos):
    lineas = []
    for d, m, c, w, x in casos:
        lineas += [f"{MTU_C}\t{x}\t5000000", f"{MTU_O}\t{x}\t5000000",
                   f"{os.path.join(DIR_M, d['clave'] + '.jff')}\t{w}\t100000"]
        if LYHNG:
            lineas.append(f"{LYHNG}\t{lyhng(m, w)}\t20000000")
    r = jflap("CorrerTM", lineas, "corridas")
    datos, i = {}, 0
    for d, m, c, w, x in casos:
        nombres = c.nombres()
        u, o, mm = r[i], r[i + 1], r[i + 2]
        i += 3
        fila = dict(maquina=d["clave"], w=w, codigo=x,
                    mtu=dict(resultado=u[2], pasos=int(u[3]), estado=u[4], cinta=decodificar_cinta2(cinta_jflap(u[5], 1)[0], nombres)),
                    original=dict(resultado=o[2], pasos=int(o[3]), estado=o[4]),
                    directa=dict(resultado=mm[2], pasos=int(mm[3]), estado=mm[4], cinta=cinta_jflap(mm[5], 0)[0].strip(BLANCO)))
        if LYHNG:
            ly = r[i]
            i += 1
            fila["lyhng"] = dict(codigo=lyhng(m, w), pasos=int(ly[3]), estado=ly[4], letra=cinta_jflap(ly[5], 0)[1])
        datos[f"{d['clave']}:{w}"] = fila
    return datos


def capturas(casos, datos):
    pasos, multiples = [], []
    for d in MAQUINAS:
        filas = [(w, x) for dd, m, c, w, x in casos if dd is d]
        acepta = min((f for f in filas if f[0] in d["acepta"] and f[0]), key=lambda f: datos[f"{d['clave']}:{f[0]}"]["mtu"]["pasos"])
        rechaza = min((f for f in filas if f[0] in d["rechaza"]), key=lambda f: datos[f"{d['clave']}:{f[0]}"]["mtu"]["pasos"])
        for etiqueta, (w, x) in (("aceptada", acepta), ("rechazada", rechaza)):
            k = datos[f"{d['clave']}:{w}"]["mtu"]["pasos"]
            pasos.append(f"pasotm\t{MTU_C}\t{IMG}/mtu-{d['clave']}-{etiqueta}.png\t{x}\t{k}")
        multiples.append(f"{os.path.join(DIR_M, d['clave'] + '.jff')}\t{IMG}/{d['clave']}-multiple.png\t" +
                         "\x1f".join(d["acepta"] + d["rechaza"]))
    jflap("Especial", pasos, "pasos", ("-Despera=0",))
    recortar([ln.split("\t")[2] for ln in pasos])
    r = jflap("Captura", multiples, "multiples")
    return {fila[0].rsplit("/", 1)[-1][:-4]: fila[2] if len(fila) > 2 else "" for fila in r}


def recortar(rutas):
    """De la ventana de JFLAP se conserva el panel de la configuración (estado y cuatro cintas), al doble de tamaño:
    el diagrama de la MTU completa no se lee a ese tamaño (está en mtu-corregida-diagrama.png)."""
    from PIL import Image
    for ruta in rutas:
        im = Image.open(ruta).convert("RGB").crop((0, 518, 378, 664))
        im.resize((im.width * 2, im.height * 2), Image.LANCZOS).save(ruta)


# ======================================================================== principal
def main():
    capturar = "--capturar" in sys.argv
    os.makedirs(DIR_M, exist_ok=True)
    os.makedirs(IMG, exist_ok=True)
    mtu = cargar_mtu(MTU_C)
    casos, software = [], {}
    for d in MAQUINAS:
        m = maquina(d)
        ruta = os.path.join(DIR_M, d["clave"] + ".jff")
        if not os.path.exists(ruta):                # se dibuja una vez; las posiciones se conservan
            m.a_jff(ruta)
            subprocess.run([sys.executable, os.path.join(CAP, "disposicion.py"), ruta], stdout=subprocess.DEVNULL)
        c = codificar(m)
        for w in d["acepta"] + d["rechaza"]:
            x = c.con_entrada(w)
            r = ejecutar(x, mtu, c.nombres(), original=m, w=w)
            esp, _ = esperado(d["clave"], w)
            assert r.coinciden and r.universal.resultado == esp, (d["clave"], w)
            software[f"{d['clave']}:{w}"] = r
            casos.append((d, m, c, w, x))
            print(d["clave"], repr(w), r.universal.resultado, r.universal.pasos, flush=True)
    with open(COD, "w", encoding="utf-8") as f:
        f.write("# Práctica 9: las 18 codificaciones <M, w> del Ejercicio 2 (esquema de la MTU corregida).\n"
                "# Campos separados por tabuladores: máquina, w (λ = vacía), resultado esperado, <M, w>.\n")
        for d, m, c, w, x in casos:
            f.write(f"{d['clave']}\t{w or 'λ'}\t{esperado(d['clave'], w)[0]}\t{x}\n")
    datos = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) else {}
    if capturar:
        datos = dict(corridas=correr_jflap(casos))
        datos["multiples"] = capturas(casos, datos["corridas"])
        with open(DATOS, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    escribir_doc(casos, software, datos)


# ======================================================================== documento
def md_w(w):
    return f"`{w}`" if w else "λ"


def tabla_delta(m):
    cols = list(m.alfabeto_cinta)
    filas = ["| δ | " + " | ".join(mostrar(x).replace("B", "□") for x in cols) + " |", "|---|" + "---|" * len(cols)]
    for q in m.estados:
        marca = ("→" if q == m.inicial else "") + ("*" if q in m.finales else "")
        celdas = []
        for x in cols:
            t = m.delta.get((q, (x,)))
            celdas.append(f"({t.destino}, {mostrar(t.escribe[0]).replace('B', '□')}, {t.mueve[0]})" if t else "—")
        filas.append(f"| {marca}{q} | " + " | ".join(celdas) + " |")
    return "\n".join(filas)


def partir(cadena, n=60):
    return "\n".join(cadena[i:i + n] for i in range(0, len(cadena), n))


def escribir_doc(casos, software, datos):
    corridas = datos.get("corridas", {})
    s = ["# Ejercicio 2. Máquina de Turing universal en JFLAP", ""]
    s += [open(os.path.join(RAIZ, "docs", "practica9", "plantillas", "02-intro.md"), encoding="utf-8").read().rstrip(), ""]
    resumen = ["| Máquina | Tipo | Estados | Reglas en ⟨M⟩ | Longitud de ⟨M⟩ | Aceptadas / no aceptadas (MTU = M) |",
               "|---|---|---:|---:|---:|---|"]
    for d in MAQUINAS:
        m = maquina(d)
        c = codificar(m)
        ok = sum(1 for dd, _, _, w, _ in casos if dd is d and software[f"{d['clave']}:{w}"].coinciden)
        resumen.append(f"| {d['nombre']} | {d['tipo']} | {len(m.estados)} | {len(c.transiciones)} | "
                       f"{len(c.codigo)} | {ok} de 6 coinciden |")
    s += ["## 2.4. Las tres máquinas y las 18 simulaciones", "", *resumen, ""]
    for d in MAQUINAS:
        m = maquina(d)
        c = codificar(m)
        s += ["", f"### {d['nombre']}", "", f"**(a) Descripción.** {d['idea']}", "",
              f"$M = (Q, \\Sigma, \\Gamma, \\delta, {m.inicial}, \\square, F)$ con "
              f"$Q = \\{{{', '.join(m.estados)}\\}}$, $\\Sigma = \\{{{', '.join(mostrar(x) for x in m.alfabeto)}\\}}$, "
              f"$\\Gamma = \\{{{', '.join(mostrar(x).replace('B', chr(92) + 'square') for x in m.alfabeto_cinta)}\\}}$, "
              f"$F = \\{{{', '.join(m.orden(m.finales))}\\}}$. El archivo es `automatas/practica9/maquinas/{d['clave']}.jff`.", "",
              tabla_delta(m), "",
              "**(b) Codificación ⟨M⟩.** Números de los estados y de los símbolos:", "",
              "| Estado de M | Número | Código | | Símbolo | Número | Código |", "|---|---|---|---|---|---|---|"]
        est = [(q, t.split(" = ")) for q, t in c.tabla_estados()]
        sim = [(mostrar(x).replace("B", "□"), t.split(" = ")) for x, t in c.tabla_simbolos()]
        for k in range(max(len(est), len(sim))):
            e = f"{est[k][0]} | {est[k][1][0]} | `{est[k][1][1]}`" if k < len(est) else " | | "
            x = f"{sim[k][0]} | {sim[k][1][0]} | `{sim[k][1][1]}`" if k < len(sim) else " | | "
            s.append(f"| {e} | | {x} |")
        s += ["",
              "| Regla de M | Con los números del código | Código |", "|---|---|---|"]
        for t, cod in c.transiciones:
            e, x = c.estados, c.simbolos
            s.append(f"| δ({t.origen}, {mostrar(t.lee[0]).replace('B', '□')}) = ({t.destino}, "
                     f"{mostrar(t.escribe[0]).replace('B', '□')}, {t.mueve[0]}) | "
                     f"δ(q{e[t.origen]}, X{x[t.lee[0]]}) = (q{e[t.destino]}, X{x[t.escribe[0]]}, {t.mueve[0]}) | `{cod}` |")
        s += ["", f"⟨M⟩ tiene {len(c.codigo)} símbolos (las reglas en este orden, separadas por 11):", "", "```text",
              partir(c.codigo), "```", "",
              "**(c) Las seis entradas.** «Esperado» sale de la definición del lenguaje o de la suma, no de la máquina. "
              "Las columnas de JFLAP son las corridas de la MTU corregida y de M en JFLAP 7.1; la de la MTU del software "
              "es la misma MTU corrida con el simulador de la Práctica 8.", "",
              "| w | ⟨M, w⟩ (después de ⟨M⟩111) | Esperado | M en JFLAP | MTU en JFLAP | MTU en el software | Cinta de M al final |",
              "|---|---|---|---|---|---|---|"]
        for dd, mm, cc, w, x in casos:
            if dd is not d:
                continue
            k = f"{d['clave']}:{w}"
            r = software[k]
            j = corridas.get(k, {})
            jm = j.get("directa", {})
            ju = j.get("mtu", {})
            pasos = lambda n: "—" if n is None else f"{n} paso" + ("" if n == 1 else "s")  # noqa: E731
            s.append(f"| {md_w(w)} | `111{x[len(c.codigo) + 3:]}` | {esperado(d['clave'], w)[0]} | "
                     f"{jm.get('resultado', '—')}, {pasos(jm.get('pasos'))} | "
                     f"{ju.get('resultado', '—')} en {ju.get('estado', '—')}, {pasos(ju.get('pasos'))} | "
                     f"{r.universal.resultado}, {pasos(r.universal.pasos)} | {('`' + r.cinta_universal + '`') if r.cinta_universal else 'vacía'} |")
        s += ["", "**(d) Capturas de JFLAP.** M sola, con las seis entradas en *Multiple Run*:", "",
              f"![{d['nombre']} en JFLAP con las seis entradas.](../../evidencias/practica9/jflap/{d['clave']}-multiple.png)", ""]
        for etiqueta in ("aceptada", "rechazada"):
            orden = os.path.join(IMG, ".pasos.txt")
            w = next((ln.split("\t")[3] for ln in open(orden, encoding="utf-8") if f"mtu-{d['clave']}-{etiqueta}.png" in ln), None) \
                if os.path.exists(orden) else None
            if w is None:
                continue
            fila = next(v for v in corridas.values() if v["codigo"] == w)
            texto = "acepta" if etiqueta == "aceptada" else "no acepta"
            s += [f"![La MTU corregida con {md_w(fila['w'])} ({texto}): JFLAP después de {fila['mtu']['pasos']} pasos con Step; "
                  f"termina en {fila['mtu']['estado']}. Cinta 2: la cinta de M ({md_w(fila['mtu']['cinta'])}); "
                  f"cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-{d['clave']}-{etiqueta}.png)", ""]
    s += [open(os.path.join(RAIZ, "docs", "practica9", "plantillas", "02-lyhng.md"), encoding="utf-8").read().rstrip(), ""]
    if corridas and "lyhng" in next(iter(corridas.values())):
        s += ["| Máquina | w | Esperado | MTU corregida (JFLAP) | MTU original (JFLAP) | MTU de lyhng (JFLAP) | Pasos de lyhng |",
              "|---|---|---|---|---|---|---:|"]
        for k, v in corridas.items():
            letra = {"A": "acepta (A)", "R": "rechaza (R)"}.get(v["lyhng"]["letra"], v["lyhng"]["letra"] or "—")
            s.append(f"| {v['maquina']} | {md_w(v['w'])} | {esperado(v['maquina'], v['w'])[0]} | {v['mtu']['resultado']} | "
                     f"{v['original']['resultado']} ({v['original']['estado']}) | {letra} | {v['lyhng']['pasos']} |")
        bien_l = sum(1 for v in corridas.values() if {"A": "acepta", "R": "rechaza"}.get(v["lyhng"]["letra"]) == esperado(v["maquina"], v["w"])[0])
        mal_o = [v for v in corridas.values() if v["original"]["resultado"] != esperado(v["maquina"], v["w"])[0]]
        razon = sum(v["lyhng"]["pasos"] for v in corridas.values()) / sum(v["mtu"]["pasos"] for v in corridas.values())
        s += ["", f"**Resultado.** La MTU corregida y la de lyhng dan el resultado esperado en las 18 entradas ({bien_l} de 18 en la "
              f"de lyhng). La original falla en {len(mal_o)}: rechaza λ en las dos máquinas que la aceptan, porque con la cinta 2 "
              f"vacía no encuentra regla, y acepta "
              f"{sum(1 for v in mal_o if v['original']['resultado'] == 'acepta')} entradas que M rechaza porque M se movió a la "
              "derecha desde el último símbolo antes de detenerse. Las fallas son las del documento de correcciones (E2 y E5). "
              f"La de lyhng da, en total, unas {razon:.0f} veces más pasos que la corregida: en una sola cinta, cada consulta "
              "a la cinta de M, a las reglas o al estado obliga a recorrer toda la cinta."]
    s += ["", "## Reproducir", "", "```bash",
          "python3 herramientas/p9_corregir_mtu.py automatas/practica9/mtu/copstein-melo-original.jff automatas/practica9/mtu/mtu-corregida.jff 3",
          "python3 herramientas/p9_mtu.py              # codificaciones y este documento",
          "python3 herramientas/p9_mtu.py --capturar   # además corre todo en JFLAP 7.1 (TC_CAPTURAS, LYHNG)", "```", ""]
    with open(DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(s))


if __name__ == "__main__":
    main()
