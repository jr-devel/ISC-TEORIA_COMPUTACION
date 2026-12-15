# Práctica 8. Máquinas de Turing en JFLAP y en el software interactivo

| | |
|---|---|
| **Alumno** | Rico Espluga Juan Diego |
| **Boleta** | 2025630474 |
| **Grupo** | 4CV4 |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Unidad de aprendizaje** | Teoría de la Computación |
| **Profesor** | Gabriel Hurtado Avilés |
| **Fecha de entrega** | 12 de diciembre de 2026 |

Instituto Politécnico Nacional · Escuela Superior de Cómputo

Reporte en PDF: [`reporte/main.pdf`](reporte/main.pdf) (fuente LaTeX en `reporte/`).

## Práctica 8 (etiqueta `practica8`)

1. [Máquinas de Turing de la Lista 7 en JFLAP](docs/practica8/01-maquinas-jflap.md): ejercicios 393 a 406 (una cinta) y 407 y 408 (dos cintas). Idea, tupla, tabla δ, movimiento S y cómo sustituirlo, cadenas aceptadas y rechazadas (o cinta antes y después), descripciones instantáneas con *Step*, y si la máquina se detiene siempre.
2. [Simulación en el software](docs/practica8/02-software.md): sección *Máquinas de Turing*, definición y validación, importación de `.jff`, simulación paso a paso con cinta, diagrama y descripciones instantáneas, límite de pasos e inconcluso, reporte por lotes, pruebas y la máquina universal (puntaje adicional).
3. [Conclusiones](docs/practica8/conclusiones.md) · [Bibliografía](docs/practica8/bibliografia.md)

### Evidencias

```text
listas/Tarea7_Lista7.pdf          # la Lista 7 resuelta (los ejercicios de esta práctica)
automatas/practica8/              # las 16 máquinas en .jff (lista7-393.jff … lista7-408.jff)
evidencias/practica8/jflap/       # Multiple Run (…-multiple.png) y Step de una aceptada y una rechazada (…-paso-*.png)
evidencias/practica8/app/         # capturas de la sección «Máquinas de Turing»
tests/test_turing.py              # cinta, validación, simulación, inconcluso, JFLAP y máquina universal
tests/datos/jflap_p8.json         # lo que respondió JFLAP en cada corrida (lo usan las pruebas)
herramientas/p8_turing.py         # verificación exhaustiva, capturas de JFLAP y el documento 01 (requiere JFLAP 7.1)
herramientas/p8_catalogo.py       # transiciones, enunciados e ideas de las 16 máquinas
```

### Funciones nuevas

- **Máquinas de Turing** (menú lateral): transiciones con el formato `q0, a > q1, X, R` (varias cintas: `q0, a|B > q0, a|a, R|R`), Σ, Γ, blanco, estado inicial y de aceptación. Valida los símbolos, que el blanco no esté en Σ y el determinismo; muestra la tupla y la tabla δ. Importa y guarda `.jff` (el movimiento S de JFLAP se convierte a R y L con un estado auxiliar).
- **Simulación paso a paso**: ⏮ ◀ ▶ ⏭ con la cinta (crece hacia los dos lados), la cabeza, el estado, la operación (leído, escrito, movimiento), la transición resaltada en el diagrama y las descripciones instantáneas. Límite de pasos configurable: si se alcanza, el resultado es **inconcluso**, no rechazo.
- **Varias cadenas**: reporte con acepta, rechaza o inconcluso, pasos y cinta final; *Guardar reporte* escribe Markdown y CSV en `salidas/`.
- **Puntaje adicional, máquina universal**: codifica la máquina y una entrada como ⟨M, w⟩ sobre {0, 1}, la decodifica (con la posición de cualquier error), la ejecuta y compara con la máquina original; la máquina decodificada se puede cargar arriba.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q          # 706 pruebas
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

Sólo las pruebas de esta práctica: `pytest -q tests/test_turing.py`.

Sin contenedores: `python -m venv venv`, activar el entorno, `pip install -r requirements.txt`, `pytest -q` y `python src/app.py` (abre la ventana de escritorio).
Versiones: Python 3.11, 3.12 y 3.13 · Flet 0.86.5 · FastAPI 0.115.12 (fijada porque `flet-web` 0.86.5 no funciona con versiones posteriores) · pytest 8.3.4.
Si usa Podman, sustituya `docker` por `podman` en todas las órdenes.

Variables opcionales al abrir la interfaz: `TC_SECCION=<clave>` abre directamente una sección y `TC_AUTOMATA=<ruta>` carga un autómata al iniciar (por ejemplo `TC_AUTOMATA=automatas/... python src/app.py`).

## Uso de la interfaz

La ventana tiene un menú lateral con las secciones; cada una explica sus pasos con el botón **¿Cómo se usa?**. Arriba a la derecha se ve el autómata activo, con el que trabajan las secciones que lo necesitan.

| Sección | Qué hace |
|---|---|
| **Inicio** | accesos directos y el flujo de trabajo sugerido. |
| **Editor** | Σ, Q, q₀ y F; tabla de transiciones con destinos separados por comas (vacío = sin transición); interruptor de columna λ; vista previa con diagrama, tabla y tipo deducido. |
| **Máquinas de Turing** | definición, importación de `.jff`, diagrama, simulación paso a paso con cinta y descripciones instantáneas, límite de pasos, reporte por lotes y máquina universal. |
| **Gramática ↔ AP** | conversión GIC → AP con correspondencia numerada, simulación de la misma cadena en los dos modelos, reporte por cadena y conversión AP → GIC. |
| **Autómatas de pila** | definición, dibujo y simulación por transición de autómatas de pila, con la pila dibujada y la lista de configuraciones. |
| **Visualizador** | dibujo arrastrable del autómata activo y del resultado de una conversión; simulación gráfica con avance y retroceso por símbolo. |
| **Biblioteca** | busca y abre `.jff`, `.json` o `.xml`; guarda el autómata activo en uno o en los tres formatos (carpeta `salidas/`). |
| **Simulador** | *Validar* procesa la palabra completa; *Paso a paso* y *Siguiente* leen un símbolo a la vez, con cinta, estados activos, transiciones usadas, traza y cerraduras λ. |
| **Transformaciones** | quitar λ, construcción de subconjuntos y minimización (tabla de pares), cada una paso a paso; *Usar resultado* y *Guardar .jff*. |
| **Equivalencia** | compara dos autómatas por sus AFD mínimos; muestra la correspondencia o el contraejemplo más corto. |
| **Validación por lotes** | una palabra por línea (`#` comenta, `λ` es la palabra vacía); tabla de resultados e informe en `salidas/`. |
| **ER → AFD** | analiza la expresión mientras se escribe (errores con posición), construye el AFN-λ por partes y lo lleva al AFD mínimo; exporta cada etapa a `.jff` y prueba palabras contra el AFD y `re.fullmatch`. |
| **AFD → ER** | verifica el determinismo, elimina estados paso a paso (orden propio o automático) o aplica el lema de Arden, y compara con otra expresión (por ejemplo, la de JFLAP). |
| **Validadores** | correo, teléfono y URL: expresión del curso, traducción a `re`, AFD mínimo y validación en vivo. |
| **Palabras** | prefijos, sufijos, subcadenas, reflexión y potencia, calculados al escribir; *Guardar .txt*. |
| **Cerraduras** | Σ*, Σ⁺ y Σⁿ hasta la longitud elegida; el contador avisa antes de pasar de 200 000 cadenas. |
| **Lenguajes** | unión, intersección, diferencia, concatenación, potencia, reflexión y cerraduras de lenguajes finitos. |
