# Práctica 9. Máquina de Turing universal en JFLAP y en el software interactivo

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

## Práctica 9 (etiqueta `practica9`)

1. [Análisis de implementaciones existentes](docs/practica9/01-analisis-repositorios.md): los dos simuladores de AFD del curso CS 154 (cómo representan y procesan el AFD, resultados con sus casos de prueba en JFLAP 7.1, por qué no son universales) y el ejercicio 461 de la Lista 8.
2. [Máquina de Turing universal en JFLAP](docs/practica9/02-mtu-jflap.md): las dos MTU probadas y la elegida, el esquema de codificación, cómo la MTU lee ⟨M⟩, localiza la regla y simula un paso, y las 18 simulaciones (palíndromos, 0\*1\* y suma en binario) en la MTU corregida, en la original y en la de lyhng.
3. [Las Listas 7 y 8 en la MTU](docs/practica9/02b-listas-7-8.md): las 14 máquinas de una cinta de la Lista 7 y la 409 de la Lista 8 codificadas para la MTU corregida, con 3 entradas aceptadas y 3 no aceptadas (o 6 aceptadas con el resultado comprobado en las de cálculo), los generadores comparados después de N pasos y por qué 407 y 408 (multicinta) quedan fuera.
4. [Correcciones a la MTU de Copstein y Melo](docs/practica9/03-correcciones-mtu.md): qué se corrigió, cómo y por qué; los casos de la lámina 225.
5. [La máquina universal en el software](docs/practica9/04-software.md): sección *Máquina universal*, decodificación con errores, la MTU de cuatro cintas paso a paso, comparación con M directa y pruebas.
6. [Conclusiones](docs/practica9/conclusiones.md) · [Bibliografía](docs/practica9/bibliografia.md)

### Evidencias

```text
listas/Tarea8_Lista8.pdf                      # la Lista 8 resuelta (incluye el ejercicio 461)
automatas/practica9/mtu/mtu-corregida.jff     # la MTU elegida, corregida (4 cintas, JFLAP 7.1)
automatas/practica9/mtu/copstein-melo-*.jff   # la original (JFLAP 6.4) y su copia para JFLAP 7.1, sin cambios de comportamiento
automatas/practica9/maquinas/                 # palindromos.jff, ceros-unos.jff, suma-binaria.jff y lista8-409.jff
automatas/practica8/lista7-*.jff              # las máquinas de la Lista 7 que se codifican para la MTU
automatas/practica9/codificaciones.txt        # las 18 cadenas <M, w> del Ejercicio 2
evidencias/practica9/jflap/                   # Multiple Run de cada M, la MTU al detenerse (Step) y las correcciones
evidencias/practica9/jflap/listas-*.png       # las Listas 7 y 8: Multiple Run de M y la MTU al detenerse
evidencias/practica9/app/                     # capturas de la sección «Máquina universal»
tests/test_universal.py                       # comodín, esquema, mal formadas, las 18 simulaciones, correcciones
tests/datos/jflap_p9.json                     # lo que respondió JFLAP 7.1 en cada corrida (lo usan las pruebas)
herramientas/p9_corregir_mtu.py               # genera la MTU corregida a partir de la original
herramientas/p9_mtu.py                        # codificaciones, corridas y capturas de JFLAP y el documento 02
herramientas/p9_maquinas.py                   # las tres máquinas y sus seis entradas
herramientas/p9_listas.py                     # las Listas 7 y 8 en la MTU: corridas, capturas de JFLAP y el documento 02b
herramientas/capturas-jflap/CorrerTM.java     # corre máquinas de Turing con el simulador de JFLAP 7.1 sin ventanas
```

### Funciones nuevas

- **Máquina universal** (menú lateral): los 18 ejemplos, la máquina de *Máquinas de Turing* codificada con una entrada o cualquier cadena pegada. *Decodificar* valida la cadena (errores con la posición) y dibuja M con su tabla.
- **La MTU de cuatro cintas paso a paso**, importada de su `.jff`: estado y fase de la MTU, las cuatro cintas con las cabezas, lo que la MTU sabe de M (su descripción instantánea) y el estado de M resaltado en su diagrama. Avanza por pasos de la MTU o por pasos de M; el límite de pasos da **inconcluso**.
- **Comparación** con M corrida directamente: resultado, pasos, estado final y cinta.
- El simulador de máquinas de Turing admite el comodín `~` de JFLAP en máquinas de varias cintas.

## Entorno y pruebas

```bash
cd entorno
docker compose build                              # construye las tres imágenes
docker compose run --rm py311 python --version    # 3.11.x (igual con py312 y py313)
docker compose run --rm py311 pytest -q          # 825 pruebas
docker compose run --rm py312 pytest -q
docker compose run --rm py313 pytest -q
docker compose up py312                           # interfaz en http://localhost:8550
docker compose down
```

Sólo las pruebas de esta práctica: `pytest -q tests/test_universal.py`.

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
