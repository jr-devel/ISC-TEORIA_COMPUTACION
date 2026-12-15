# Práctica 5. Uso de la Herramienta JFLAP para Transformar una Gramática a la Forma Normal de Chomsky y Extensión de Software Interactivo para Visualizar Autómatas

| | |
|---|---|
| **Alumno** | Rico Espluga Juan Diego |
| **Boleta** | 2025630474 |
| **Grupo** | 4CV4 |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Unidad de aprendizaje** | Teoría de la Computación |
| **Profesor** | Gabriel Hurtado Avilés |
| **Fecha de entrega** | 17 de noviembre de 2026 |

Instituto Politécnico Nacional · Escuela Superior de Cómputo

Reporte en PDF: [`reporte/main.pdf`](reporte/main.pdf) (fuente LaTeX en `reporte/`).

## Práctica 5 (etiqueta `practica5`)

1. [Forma Normal de Chomsky con JFLAP](docs/practica5/01-chomsky.md)
2. [Forma Normal de Greibach y Forma de Backus-Naur](docs/practica5/02-greibach-bnf.md)
3. [Visualización de autómatas en el software interactivo](docs/practica5/03-visualizacion.md)
4. [Conclusiones](docs/practica5/conclusiones.md) · [Bibliografía](docs/practica5/bibliografia.md)

### Evidencias

```text
automatas/practica5/gramaticas/     # 341, 343, propia y 344: originales, FNC exportadas por JFLAP y FNG hechas a mano
evidencias/practica5/jflap/         # cada etapa de Transform Grammar, Test for Grammar Type, Multiple Brute Force Parse y CYK Parse
evidencias/practica5/app/           # capturas de la sección Visualizador
herramientas/                       # p5_gramaticas.py y programas Java que automatizan las capturas de JFLAP 7.1
```

### Funciones nuevas

- **Visualizador** (menú lateral): dibuja el autómata activo con un procedimiento propio de colocación (capas desde el estado inicial, orden por baricentro y bandas en zigzag); los estados se arrastran con el ratón. *Qué dibujar* muestra, junto al original, el resultado de quitar λ, de la construcción de subconjuntos, del AFD mínimo o de una expresión regular (Thompson y AFD mínimo).
- **Simulación gráfica**: escriba la palabra, *Preparar*, y use ⏮ ◀ ▶ ⏭ para ir al inicio, retroceder, avanzar o ir al final. Se resaltan el estado o el conjunto de estados activos y las transiciones usadas; al final aparece si la palabra se acepta.
- El cálculo del dibujo y de la animación está en `src/nucleo/visual.py` y se prueba en `tests/test_visual.py` sin abrir ventanas.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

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
