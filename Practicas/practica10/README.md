# Práctica 10. Uso de AUTECH para identificar la detención de una máquina de Turing en problemas decidibles y modelado de problemas computacionales

| | |
|---|---|
| **Alumno** | Rico Espluga Juan Diego |
| **Boleta** | 2025630474 |
| **Grupo** | 4CV4 |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Unidad de aprendizaje** | Teoría de la Computación |
| **Profesor** | Gabriel Hurtado Avilés |
| **Fecha de entrega** | 14 de diciembre de 2026 |

Instituto Politécnico Nacional · Escuela Superior de Cómputo

Como pide el enunciado, el reporte es este repositorio: este README es la portada y el índice. Además, hay una versión en PDF en [`reporte/main.pdf`](reporte/main.pdf), con la fuente LaTeX en `reporte/`.

## Práctica 10 (etiqueta `practica10`)

1. [Introducción: problemas decidibles e indecidibles](docs/practica10/00-introduccion.md): reconocer y decidir, el problema de la detención, el teorema de Rice, decidible frente a eficiente.
2. [Ejercicio 1. Detención en problemas decidibles](docs/practica10/01-detencion.md): M1 (tantos 0 como 1, ejercicio 393) y M2 (aⁿbⁿcⁿ, ejercicio 395) en AUTECH, con su tupla, tabla de transiciones, diez corridas cada una, capturas de *Simulación* y *Grafo* y el argumento de detención con su cota de pasos; la variante V1, que reconoce L₁ sin decidirlo.
3. [Ejercicio 2. Modelado de problemas](docs/practica10/02-modelado.md): jarrones (AFD y Bézout en el anillo ℤ), hobbits y ogros (gráfica de estados y AFD), rompecabezas de 8 piezas (gráfica y grupo simétrico), mochila (máquinas de Turing, NP) y Torres de Hanói (gramática y gráfica), cada uno como lenguaje, con su decisión y su costo.
4. [Ejercicio 3. Teoría de la Computación y compiladores](docs/practica10/03-compiladores.md): las fases y su modelo; la expresión regular de los identificadores y su AFD en AUTECH; la gramática de expresiones con la derivación de `i+i*i`; el código inalcanzable como propiedad indecidible.
5. [El software en esta práctica](docs/practica10/04-software.md): sección *Modelado de problemas*, herramientas y pruebas.
6. [Conclusiones](docs/practica10/conclusiones.md) · [Bibliografía](docs/practica10/bibliografia.md)

### Evidencias

```text
evidencias/practica10/autech/                 # capturas de AUTECH (Definición, Simulación, Grafo) y la guía con que se tomaron
evidencias/practica10/diagramas/              # diagramas de Graphviz (.dot y .png): M1, M2, V1, AFD, gráficas de estados, árboles
evidencias/practica10/app/                    # capturas de la sección «Modelado de problemas»
automatas/practica10/                         # m1.jff, m2.jff, v1.jff (máquinas de Turing) e identificadores, jarrones y hobbits (AFD)
src/nucleo/problemas.py                       # los cinco modelos del Ejercicio 2
tests/test_practica10.py                      # detención, cotas, V1, AFD, modelos
herramientas/p10_maquinas.py                  # M1, M2, V1, el AFD de identificadores y las cotas de pasos
herramientas/p10_documentos.py                # genera .jff, diagramas y docs/practica10 desde docs/practica10/plantillas
```

### Funciones nuevas

- **Modelado de problemas** (menú lateral): jarrones, hobbits y ogros, rompecabezas de 8, mochila y Hanói. Decide cualquier instancia (Bézout, paridad, búsqueda en anchura, programación dinámica), muestra la instancia codificada y los datos del modelo, y recorre la solución más corta resaltando el estado en la gráfica.
- M1, M2 y V1 se abren en *Máquinas de Turing*; con V1 y la cadena `0`, el límite de pasos da **inconcluso**.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q          # 829 pruebas
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

Sólo las pruebas de esta práctica: `pytest -q tests/test_practica10.py`. Para regenerar diagramas y documentos: `python3 herramientas/p10_documentos.py` (necesita Graphviz).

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
| **Modelado de problemas** | jarrones, hobbits y ogros, rompecabezas de 8, mochila y Hanói como lenguajes: decisión, modelo (gráfica, AFD, grupo, gramática) y la solución más corta paso a paso. |
| **Máquina universal** | ⟨M, w⟩, decodificación con errores, la MTU de cuatro cintas paso a paso (importada de JFLAP), comparación con M directa. |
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
