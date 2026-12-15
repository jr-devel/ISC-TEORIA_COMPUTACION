# Práctica 6. Implementación de autómatas de pila en JFLAP y simulación en el software interactivo

| | |
|---|---|
| **Alumno** | Rico Espluga Juan Diego |
| **Boleta** | 2025630474 |
| **Grupo** | 4CV4 |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Unidad de aprendizaje** | Teoría de la Computación |
| **Profesor** | Gabriel Hurtado Avilés |
| **Fecha de entrega** | 4 de diciembre de 2026 |

Instituto Politécnico Nacional · Escuela Superior de Cómputo

Reporte en PDF: [`reporte/main.pdf`](reporte/main.pdf) (fuente LaTeX en `reporte/`).

## Práctica 6 (etiqueta `practica6`)

1. [Autómatas de pila en JFLAP](docs/practica6/01-automatas-pila.md): ejercicios 345 a 351 y 357 a 361 de la Lista 5; diseño, tupla, transiciones, *Multiple Run* y paso a paso de una cadena aceptada y una rechazada.
2. [Simulación gráfica de autómatas de pila en el software](docs/practica6/02-simulador.md): definición, procesamiento, simulación por transición y pruebas.
3. [Conclusiones](docs/practica6/conclusiones.md) · [Bibliografía](docs/practica6/bibliografia.md)

### Evidencias

```text
automatas/practica6/pda/            # los 13 autómatas de pila (.jff de JFLAP 7.1)
evidencias/practica6/jflap/         # por autómata: Multiple Run, Step by State y Trace de una cadena aceptada y una rechazada
evidencias/practica6/app/           # capturas de la sección «Autómatas de pila»
tests/test_pila.py                  # 75 pruebas: pila, transiciones λ, criterios, simulación y comparación con JFLAP
tests/datos/jflap_p6.json           # lo que respondió JFLAP en cada corrida (lo usan las pruebas)
herramientas/p6_pilas.py            # verifica los autómatas, toma las capturas de JFLAP y escribe docs/practica6/01-automatas-pila.md
```

### Funciones nuevas

- **Autómatas de pila** (menú lateral): transiciones `origen, lee, retira ; destino, apila`, estado inicial, finales, símbolo inicial de pila y criterio (estado final o pila vacía). También abre y guarda `.jff` de JFLAP. El diagrama usa el dibujo de la Práctica 5, con etiquetas `a, X/γ`.
- **Simulación**: ⏮ ◀ ▶ ⏭ avanzan o retroceden **una transición**. Se resaltan el estado y la transición usada, y se muestran la entrada pendiente, el tope y la pila completa. Modo *Un recorrido* (el que acepta o el que más avanza) y modo *Todas las ramas* (todas las configuraciones a la vez, como *Step by State* de JFLAP).
- Las transiciones λ no consumen entrada. Si un ciclo λ apila sin fin, la búsqueda se detiene en un límite y responde *inconcluso* en lugar de rechazar.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q          # 513 pruebas
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

Sólo las pruebas de esta práctica: `pytest -q tests/test_pila.py`.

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
