# Práctica 7. Equivalencia entre gramáticas independientes del contexto y autómatas de pila

| | |
|---|---|
| **Alumno** | Rico Espluga Juan Diego |
| **Boleta** | 2025630474 |
| **Grupo** | 4CV4 |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Unidad de aprendizaje** | Teoría de la Computación |
| **Profesor** | Gabriel Hurtado Avilés |
| **Fecha de entrega** | 9 de diciembre de 2026 |

Instituto Politécnico Nacional · Escuela Superior de Cómputo

Reporte en PDF: [`reporte/main.pdf`](reporte/main.pdf) (fuente LaTeX en `reporte/`).

## Práctica 7 (etiqueta `practica7`)

1. [De un autómata de pila a una gramática](docs/practica7/01-ap-a-gic.md): ejemplo de clase (el kit JFLAP de las diapositivas, original y normalizado), reactivos 368 (como en las láminas 232 a 240, con el control `010101`) y 369 de la Lista 6 y, como puntaje adicional, el AP 357 diseñado en la Práctica 6. Transiciones numeradas y coloreadas, producciones de cada transición, símbolo inicial, simplificación, mismas cadenas en los modelos, derivación y recorrido.
2. [De una gramática a un autómata de pila](docs/practica7/02-gic-a-ap.md): gramática del ejemplo de clase ($S \to aSb \mid \lambda$) y reactivos 377 a 380. Transición inicial, una por producción, una por terminal y la salida, con el mismo número y color en la tabla y en el diagrama; comparación con el AP que construye JFLAP.
3. [Extensión del software](docs/practica7/03-software.md): sección *Gramática ↔ AP*, conversión, simulación, reporte por cadena, pruebas y la conversión inversa (puntaje adicional).
4. [Conclusiones](docs/practica7/conclusiones.md) · [Bibliografía](docs/practica7/bibliografia.md)

### Evidencias

```text
automatas/practica7/ap-gic/      # AP de partida (.jff), copia para Convert to Grammar (-jflap), gramática del software (-gic) y la que exportó JFLAP (-jflap-gic)
automatas/practica7/gic-ap/      # gramáticas (.jff), AP del software (-ap) y AP que exportó JFLAP (-jflap-ap)
evidencias/practica7/diagramas/  # diagramas con las transiciones numeradas y coloreadas (Graphviz)
evidencias/practica7/jflap/      # Convert to Grammar, Convert CFG to PDA (LL), Multiple Run y Multiple Brute Force Parse
evidencias/practica7/app/        # capturas de la sección «Gramática ↔ AP»
tests/test_gramatica.py          # 88 pruebas: gramáticas, conversiones, comparación y JFLAP
tests/datos/jflap_p7.json        # lo que respondió JFLAP en cada corrida (lo usan las pruebas)
herramientas/p7_conversiones.py  # conversiones, verificación, capturas de JFLAP y documentos 01 y 02 (requiere Graphviz y JFLAP 7.1)
```

### Funciones nuevas

- **Gramática ↔ AP** (menú lateral): gramática con una variable a la izquierda de cada producción (`S -> aSb | λ`); *Convertir a AP* con la tabla de correspondencia paso → transición (número y color) y el AP dibujado con los mismos números.
- **Misma cadena en los dos modelos**: derivación más a la izquierda si la gramática la genera y recorrido del AP transición por transición (*Un recorrido* o *Todas las ramas*), con estado, entrada pendiente, tope, pila y el paso de la construcción que produjo cada transición.
- **Comparación por cadenas**: reporte con acepta, rechaza o inconcluso por modelo; una discrepancia entre resultados concluyentes refuta la equivalencia. *Guardar reporte* escribe Markdown y CSV en `salidas/`. Límite de configuraciones y poda opcional de configuraciones imposibles.
- **Puntaje adicional, AP → GIC**: construcción de ternas `[pXq]` desde un `.jff`, con el tratamiento del criterio de aceptación (estado final → pila vacía), las producciones de cada transición y la gramática simplificada.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q          # 607 pruebas
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

Sólo las pruebas de esta práctica: `pytest -q tests/test_gramatica.py`.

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
