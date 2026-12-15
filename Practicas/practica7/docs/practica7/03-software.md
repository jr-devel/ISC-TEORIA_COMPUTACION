# Ejercicio 2. Extensión del software interactivo

La sección nueva **Gramática ↔ AP** convierte una gramática independiente del contexto en un autómata de pila, procesa la misma cadena con los dos modelos y los compara. Reutiliza el lienzo de la Práctica 5 y el simulador de pila de la Práctica 6. La lógica está en el núcleo y no depende de Flet:

| Capa | Archivo | Qué hace |
|---|---|---|
| Lógica | `src/nucleo/gramatica.py` | `Gramatica`: lectura, símbolos útiles, análisis de palabras, derivación más a la izquierda y conversión a AP (`a_automata_pila`). `ap_a_gramatica`: la conversión inversa (puntaje adicional). |
| Lógica | `src/nucleo/comparacion.py` | `comparar`: procesa cada cadena con los dos modelos y clasifica el resultado (coincide, discrepa o no concluyente); exporta el reporte en Markdown y CSV. |
| Lógica | `src/nucleo/pila.py` | El simulador de la Práctica 6, sin cambios de comportamiento; se le agregó una **poda** opcional. |
| Interfaz | `src/interfaz/simulacion_pila.py` | La tarjeta de simulación de la Práctica 6, separada para que la usen las dos secciones. |
| Interfaz | `src/interfaz/vistas/gramatica_ap.py` | La sección *Gramática ↔ AP*. |

## 2.1. Definición y conversión

La gramática se escribe con una producción por renglón y alternativas separadas por `|`, por ejemplo `S -> aSb | λ`. El lado izquierdo debe ser **una sola variable**; si no lo es, se muestra el error con el renglón y el programa no se cierra. Una letra mayúscula es variable, y también un nombre entre corchetes (`[q0Zq1]`, como en la construcción de ternas) o entre `< >` (como en BNF); los demás caracteres son terminales. También se pueden abrir gramáticas `.jff` de JFLAP.

*Convertir a AP* aplica la construcción del Ejercicio 1.2, la misma que *Convert CFG to PDA (LL)* de JFLAP. La tabla de correspondencia muestra cada paso con su número y su color: la transición inicial, una transición λ por producción, una de lectura por terminal y la salida. El diagrama usa los mismos números, y debajo de la tabla se indica el criterio de aceptación: estado final $q_2$, y también pila vacía, porque $q_2$ se alcanza con la pila vacía.

![El ejemplo de clase S → aSb | λ: correspondencia numerada y coloreada entre cada paso y su transición, y el AP dibujado con los mismos números.](../../evidencias/practica7/app/01-conversion-clase.png)

## 2.2. Simulación y comparación

**Misma cadena en los dos modelos.** *Preparar* procesa la palabra con el analizador de la gramática y con el simulador de pila. Si la gramática la genera, se muestra una derivación más a la izquierda con la producción usada en cada paso. Con ◀ ▶ se avanza o se retrocede una transición en el lienzo. Se muestran el estado, la entrada pendiente, el tope y la pila completa, y para cada transición, el paso de la construcción que la produjo («Paso 4 de la construcción: terminal a»).

![aabb en el ejemplo de clase después de tres transiciones: en la pila queda SbZ (S en el tope) y a la derecha la derivación S ⇒ aSb ⇒ aaSbb ⇒ aabb.](../../evidencias/practica7/app/02-simulacion-y-derivacion.png)

**El analizador de la gramática** no depende de la forma de la gramática: admite λ, producciones unitarias, ciclos ($S \to E$, $E \to S$ en 378) y recursión izquierda ($S \to S0$ en 380). Para cada segmento de la palabra, del más corto al más largo, calcula qué variables lo derivan y repite cada segmento hasta que no cambie nada. Siempre termina y siempre da un resultado concluyente. A partir de esa tabla se reconstruye un árbol de derivación, y de él la derivación más a la izquierda.

**Alternativas del autómata.** Las transiciones λ operan sin consumir entrada. En el modo *Todas las ramas* se avanzan a la vez todas las configuraciones (estado, entrada pendiente, pila), cada una una transición por paso; las que ya aparecieron no se repiten. La cadena se acepta si al menos un recorrido consume toda la entrada y cumple el criterio.

![380 con 01100001 en el modo «Todas las ramas», paso 6: catorce configuraciones activas, una por cada forma de expandir las variables, y las que ya se detuvieron.](../../evidencias/practica7/app/04-ramas-380.png)

**Límite de exploración y poda.** En el AP que sale de una gramática con recursión izquierda, la transición $\lambda, S/S0$ apila sin consumir entrada. La búsqueda no termina por sí sola: cada vuelta produce una configuración nueva. Por eso hay un **límite de configuraciones** y, si se alcanza sin aceptar, el resultado es **inconcluso**. Además, la casilla *Podar configuraciones imposibles* descarta una configuración cuando su pila ya exige más símbolos de los que quedan por leer. Cada terminal de la pila consumirá un símbolo y cada variable $A$ al menos $\min\{|w| : A \Rightarrow^* w\}$. La poda es correcta: lo que descarta nunca podría aceptar, así que no cambia ningún resultado concluyente (hay una prueba que lo verifica), y con ella el AP de 380 da resultados concluyentes. Sin poda y con un límite de 3000 configuraciones, las tres cadenas rechazadas quedan inconclusas:

![Comparación de 380 sin poda y con límite 3000: las cadenas aceptadas coinciden y las rechazadas quedan «no concluyente», que no cuenta ni a favor ni en contra.](../../evidencias/practica7/app/03-comparacion-inconclusos-380.png)

**Reporte por cadena.** En *Comparación por cadenas* se escribe una cadena por renglón (λ es la vacía). La tabla muestra, para cada una, el resultado de la gramática, el del AP (acepta, rechaza o inconcluso), las configuraciones exploradas, la clasificación y la derivación. La conclusión distingue tres casos:

- una **discrepancia** entre dos resultados concluyentes **refuta** la equivalencia;
- las **coincidencias** sólo **respaldan** los casos probados (la equivalencia la justifica la construcción, no las pruebas);
- un resultado **inconcluso** no cuenta.

*Guardar reporte* escribe `salidas/comparacion-gic-ap.md` (con la gramática) y `salidas/comparacion-gic-ap.csv`.

## 2.3. Puntaje adicional: de un AP a una gramática

En la última tarjeta se elige un AP `.jff` y su criterio. Al elegir el archivo se propone *pila vacía* si el AP no tiene estados finales, porque JFLAP no guarda el criterio. *Convertir a gramática* aplica `ap_a_gramatica`, la construcción del Ejercicio 1.1:

1. **Criterio de aceptación.** La construcción de ternas produce $N(M)$, lo que el AP acepta por pila vacía. Si el AP de entrada acepta por **estado final**, primero se construye uno equivalente por pila vacía (Hopcroft et al., 2007, teorema 6.11). Se agrega un estado inicial nuevo que pone el fondo original $Z$ sobre un fondo nuevo, y desde cada estado final, transiciones λ a un estado que vacía la pila. El fondo nuevo es necesario: sin él, el AP original podría vaciar la pila en un estado no final y la construcción aceptaría palabras que el AP rechaza. Si el AP ya acepta por pila vacía, se usa tal cual.
2. **Normalización.** Una transición que no retira nada se cambia por una por cada símbolo de la pila, y una que retira varios se parte en una cadena de transiciones.
3. **Ternas** $[pXq]$, la regla inicial $S \to [q_0 Z p]$, y las producciones que aporta cada transición (se listan junto a la transición original de la que provienen).
4. Se quitan los símbolos inútiles y se compacta la gramática: se sustituyen las variables de una sola producción que no se mencionan a sí mismas.

La gramática resultante se compara con el AP de entrada con las mismas cadenas, y *Usar esta gramática arriba* la lleva a la primera tarjeta para convertirla otra vez en AP. Así se cierra el ciclo AP → GIC → AP del ejemplo de clase.

![El AP normalizado del kit de clase (pila vacía): la construcción se aplica directamente, cada transición con sus producciones, y quedan las tripletas de la lámina 219 con la forma compacta S → a[q0Yq1] | λ, [q0Yq1] → a[q0Yq1]b | b, que coincide con el AP en las cinco cadenas del enunciado.](../../evidencias/practica7/app/05-ap-a-gic-clase.png)

## 2.4. Pruebas automatizadas

`tests/test_gramatica.py` (92 casos) se suma a las pruebas de las prácticas anteriores; el repositorio pasa 607 pruebas en Python 3.11, 3.12 y 3.13 y la integración continua las corre en las tres versiones.

| Grupo | Qué comprueba |
|---|---|
| Definición | Separación en símbolos (letras, `[pXq]`, `< >`, λ). Errores cuando el lado izquierdo no es una sola variable o falta la flecha. Variable inicial explícita. Ida y vuelta texto, `.jff` y renombrado con letras para JFLAP. |
| Análisis | $a^nb^n$ con todas las palabras de longitud ≤ 10. El ciclo unitario con λ de 378 y la recursión izquierda. Que cada paso de la derivación sustituya la variable más a la izquierda con la producción indicada. Derivación de λ, palabra no generada, símbolo ajeno. Símbolos inútiles y longitudes mínimas. |
| GIC → AP | Estructura de la construcción: número, tipo y orden de los pasos, la transición inicial y la salida, y cada producción con su transición. Mismo lenguaje que la gramática por estado final y por pila vacía en las cinco gramáticas del Ejercicio 1. La poda no cambia los resultados concluyentes; sin poda, la recursión izquierda queda inconclusa. |
| Comparación | Las cinco cadenas del ejemplo de clase. Una discrepancia detectada y reportada como refutación. Una cadena inconclusa que no cuenta. Lectura de cadenas con λ y comentarios. |
| AP → GIC | El kit de clase: original por estado final y normalizado por pila vacía, con las tripletas de la lámina 219. El reactivo 368 como en las láminas 232 a 240 (22 producciones, tres variables inútiles, gramática abreviada y la copia errónea que genera `010101`). Las producciones exactas de una transición. Una transición que retira varios símbolos. Los 13 AP de la Práctica 6 y los reactivos 368 y 369 (gramática y AP coinciden). La forma compacta conserva el lenguaje. |
| Comparación con JFLAP | El AP de las cinco gramáticas tiene **las mismas transiciones** que el que exporta *Convert CFG to PDA (LL)*. Los veredictos de *Multiple Run* y *Multiple Brute Force Parse* de las 23 corridas del Ejercicio 1 coinciden con el software. La gramática que exporta *Convert to Grammar* genera lo mismo que la del software. Los datos de JFLAP están en `tests/datos/jflap_p7.json`. |
| Interfaz | La sección convierte, simula, muestra el paso de la construcción, compara, guarda el reporte, muestra los errores sin cerrarse y hace la conversión inversa. |
