# Ejercicio 2. Simulación de máquinas de Turing en el software interactivo

La sección nueva **Máquinas de Turing** define, dibuja y simula máquinas de Turing paso a paso, procesa varias cadenas y, como puntaje adicional, codifica una máquina y la ejecuta a partir de su codificación. Reutiliza el lienzo de la Práctica 5 (el diagrama lo dibuja el propio software, sin bibliotecas de autómatas ni herramientas externas de diagramas). La lógica está en el núcleo y no depende de Flet:

| Capa | Archivo | Qué hace |
|---|---|---|
| Lógica | `src/nucleo/turing.py` | `Cinta` (crece hacia los dos lados), `MaquinaTuring` (definición, validación, lectura de texto y de `.jff`, tabla δ, eliminación del movimiento S), `SimulacionMT` (avance, retroceso, límite de pasos, descripciones instantáneas) y `procesar_lote` (reporte). |
| Lógica | `src/nucleo/universal.py` | Codificación ⟨M, w⟩ sobre {0, 1}, decodificación con mensajes de error y ejecución de la máquina reconstruida (puntaje adicional). |
| Interfaz | `src/interfaz/vistas/turing.py` | La sección *Máquinas de Turing*. |
| Interfaz | `src/interfaz/lienzo.py` | El lienzo de la Práctica 5; se le agregó un margen configurable para que quepan las etiquetas de varios renglones de los lazos. |

## 2.1. Definición de la máquina

Cada transición se escribe en un renglón con el formato del enunciado, `estado_actual, símbolo_cinta > estado_siguiente, símbolo_escribir, dirección`, por ejemplo `q0, a > q1, X, R`. A un lado se indican Σ, Γ (opcional: si se deja vacío, se completa con Σ, el blanco y los símbolos de las transiciones), el símbolo blanco (`B` por omisión; en la pantalla se dibuja □), el estado inicial y los de aceptación. Los estados son los que aparecen en las transiciones, el inicial y los de aceptación. Las máquinas de varias cintas se escriben con `|` entre cintas: `q0, a|B > q0, a|a, R|R`.

*Aplicar* valida la definición y, si hay un error, lo muestra con el renglón y no cierra el programa:

| Validación | Qué se revisa |
|---|---|
| Formato del renglón | falta `>` o un campo |
| Dirección | sólo `L` o `R` (el movimiento `S` de JFLAP se admite al importar un `.jff` y se convierte) |
| Símbolos | cada símbolo leído o escrito pertenece a Γ, y Σ ⊆ Γ |
| Blanco | el blanco no pertenece a Σ |
| Determinismo | no hay dos transiciones para el mismo estado y el mismo símbolo |
| Estados | el inicial y los de aceptación existen |

Con la definición válida se muestran la tupla $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ y la tabla δ con una fila por estado y una columna por símbolo de cinta, igual que en el Ejercicio 1. *Guardar .jff* escribe la máquina en el formato de JFLAP (con las posiciones del lienzo).

![El ejemplo de la sección (palíndromos sobre {a, b}): transiciones, Σ, blanco, estado inicial y de aceptación; a la derecha, la tupla y la tabla δ.](../../evidencias/practica8/app/01-definicion.png)

![El diagrama de la misma máquina, con «leído ; escrito, movimiento» en cada transición. Está resaltada la transición q2 → q3 del paso 6 de abba.](../../evidencias/practica8/app/01-diagrama.png)

**Importar desde JFLAP.** La lista desplegable muestra los `.jff` de tipo `turing` de la biblioteca, entre ellos los 16 del Ejercicio 1 (`automatas/practica8/`). Al importar, se leen los estados, el inicial, los finales, las transiciones y las posiciones; el blanco vacío de JFLAP se toma como □. Si la máquina usa el movimiento S, el software lo cambia por un movimiento a la derecha hacia un estado auxiliar (marcado con `'`) que regresa a la izquierda sin cambiar la cinta, y avisa del cambio. Es la misma construcción que se explica en el Ejercicio 1; hay una prueba que verifica que la máquina convertida da el mismo resultado y la misma cinta con todas las entradas cortas de las 14 máquinas de una cinta.

![393 importada desde su .jff: el movimiento S se cambió por R y L con el estado auxiliar qf'.](../../evidencias/practica8/app/04-importar-393.png)

![393 con 1100: se detiene en qf después de 20 pasos, uno más que la máquina original con S (19), por el paso del estado auxiliar.](../../evidencias/practica8/app/04-simulacion-393.png)

## 2.2. Simulación gráfica

Se escribe la palabra (λ es la vacía) y el límite de pasos, y se pulsa *Preparar*. Los botones ⏮ ◀ ▶ ⏭ van al inicio, retroceden un paso, avanzan un paso o corren hasta que la máquina se detiene o se alcanza el límite. En cada paso se muestran:

- **la cinta**, con la cabeza en la celda guinda y su posición. La cinta crece hacia los dos lados: `Cinta.escribir` agrega celdas a la izquierda o a la derecha cuando la cabeza llega a una celda en blanco que no se había usado, y `Cinta.leer` devuelve el blanco fuera de lo escrito;
- **el estado actual** y **la operación realizada**: el símbolo leído, el escrito, el movimiento y la transición ($q_2 \to q_3$);
- **la siguiente transición**, o el aviso de que no hay ninguna y la máquina se detiene;
- en el **diagrama**, el estado actual y la transición del paso resaltados en guinda;
- la **sucesión de descripciones instantáneas** $X_1 \cdots X_{i-1}\, q\, X_i \cdots X_n$, con la actual en negritas. Como en Hopcroft et al. (2007, §8.2.3), no se escriben los blancos de los extremos, salvo el de la celda de la cabeza y los que quedan entre ella y lo escrito.

El retroceso no deshace operaciones sobre la cinta: la simulación guarda la configuración de cada paso, así que retroceder es volver a la anterior. Esto también permite ir a cualquier paso sin volver a correr.

![abba en la máquina de palíndromos después de 6 pasos: estado q3, la operación «leyó a, escribió B y movió L (q2 → q3)», la siguiente transición y las descripciones instantáneas.](../../evidencias/practica8/app/02-simulacion-abba.png)

**Detención y límite de pasos.** La máquina se detiene cuando no hay transición para el estado y el símbolo leído, o al entrar a un estado de aceptación (así lo hace JFLAP). Una máquina de Turing puede no detenerse nunca, así que el simulador tiene un **límite de pasos** configurable (1000 por omisión). Si se alcanza sin que la máquina se detenga, el resultado es **inconcluso**: no se informa como rechazo, porque con más pasos la máquina podría aceptar.

![402 (el generador de a²ⁱ) con la cinta vacía y un límite de 200 pasos: la máquina no se detiene y el resultado es inconcluso. En la cinta ya están aa#aaaa#.](../../evidencias/practica8/app/03-inconcluso-402.png)

## 2.3. Verificación y reporte

La máquina **acepta** si se detiene en un estado de aceptación y **rechaza** si se detiene en uno que no lo es. En *Varias cadenas* se escribe una cadena por renglón (λ es la vacía) y *Procesar* corre cada una con el límite de pasos. El reporte da, para cada cadena, el resultado (acepta, rechaza o inconcluso), el número de pasos y el contenido final de la cinta (o de cada cinta), y al final el resumen. *Guardar reporte* escribe `salidas/reporte-turing.md` (con la definición de la máquina) y `salidas/reporte-turing.csv`.

![El reporte de las siete cadenas del ejemplo: cinco aceptadas, dos rechazadas, ninguna inconclusa, con los pasos y la cinta final.](../../evidencias/practica8/app/05-lote.png)

## 2.4. Pruebas automatizadas

`tests/test_turing.py` (101 casos) se suma a las pruebas de las prácticas anteriores; el repositorio pasa 706 pruebas en Python 3.11, 3.12 y 3.13, y la integración continua las corre en las tres versiones.

| Grupo | Qué comprueba |
|---|---|
| Cinta | Leer fuera de lo escrito da el blanco; la cinta crece a la izquierda y a la derecha; una máquina que escribe a los dos lados de la entrada; formato de las descripciones instantáneas. |
| Validación | Formato del renglón, dirección inválida, S sólo al importar, no determinismo, blanco en Σ, símbolo fuera de Γ, Σ ⊆ Γ, estado inicial y finales, entrada con símbolos fuera de Σ, varias cintas con distinto número de campos. |
| Simulación | Palíndromos; avanzar y retroceder; no avanza después de detenerse; **una máquina que nunca se detiene da inconcluso** (no rechazo); se detiene al entrar a un estado de aceptación; dos cintas (407); reporte por lotes. |
| Formatos y S | Importación de los 16 `.jff` del Ejercicio 1; ida y vuelta `.jff`; la máquina sin S es equivalente a la original. |
| Comparación con JFLAP | Las 16 máquinas del Ejercicio 1 con **las mismas cadenas que se probaron en JFLAP** (*Multiple Run*) y el estado y la cinta del paso a paso (*Step*): los resultados coinciden. Los datos de JFLAP están en `tests/datos/jflap_p8.json`. |
| Máquina universal | Ejemplo codificado a mano, ida y vuelta con cinco máquinas del Ejercicio 1, decodificación, codificaciones mal formadas y la posición del error, y una máquina que no se detiene (la MTU también da inconcluso). |
| Interfaz | La sección aplica el ejemplo, simula, avanza y retrocede, informa inconcluso, procesa y guarda el reporte, codifica y ejecuta la MTU, carga la máquina decodificada, importa un `.jff` con S y muestra el error de no determinismo sin cerrarse. |

## 2.5. Puntaje adicional: máquina universal

La última tarjeta codifica la máquina actual y una entrada como una cadena ⟨M, w⟩ sobre {0, 1}, y ejecuta una máquina a partir de su codificación: la decodifica, la reconstruye y la simula sobre w. Se puede pegar cualquier codificación, no sólo la que produce el software.

**Esquema de codificación.** Combina los de Hopcroft et al. (2007, §9.1.2) y Copstein y Melo (2016). Del primero toma $q_1$ como estado inicial y $q_2$ como el único de aceptación, L = 0, R = 00 y el separador 11 entre transiciones; del segundo, el orden de los campos (el símbolo escrito antes del estado destino) y la entrada codificada símbolo por símbolo después de 111. El blanco es $X_1$ (en Hopcroft es $X_3$, porque $X_1$ y $X_2$ son 0 y 1); así el código del blanco no depende de Σ.

| Elemento | Codificación |
|---|---|
| Estados | $q_1$ es el inicial y $q_2$ el de aceptación (si hay varios, se funden en $q_2$: en todos la máquina se detiene y acepta); los demás son $q_3, q_4, \ldots$ en el orden en que aparecen. $q_k$ se escribe $0^k$. |
| Símbolos de cinta | $X_1$ es el blanco; $X_2, X_3, \ldots$ son los de Σ en orden y después el resto de Γ. $X_k$ se escribe $0^k$. |
| Movimientos | L se escribe 0 y R se escribe 00 (una máquina con S se convierte antes a L y R). |
| Transición | $\delta(q_i, X_j) = (q_k, X_l, D)$ se escribe $0^i\,1\,0^j\,1\,0^l\,1\,0^k\,1\,0^d$: estado, leído, escrito, destino y movimiento. |
| Separadores | 11 entre transiciones, 111 entre la máquina y la entrada, 1 entre los símbolos de la entrada. |

Cada campo tiene al menos un 0, así que dentro de la parte de la máquina nunca aparece 111 y el primer 111 separa la máquina de la entrada sin ambigüedad. Por ejemplo, la máquina que recorre su entrada y acepta al llegar al blanco, $\delta(q_1, X_2) = (q_1, X_2, R)$, $\delta(q_1, X_3) = (q_1, X_3, R)$, $\delta(q_1, X_1) = (q_2, X_1, R)$, con la entrada $X_2X_2X_3$, se codifica

```text
010010010100 11 01000100010100 11 01010100100 111 00 1 00 1 000
```

(sin los espacios, que sólo separan las partes). Decodificada con los nombres por omisión ($X_2 = a$, $X_3 = b$), es la entrada $aab$, que se acepta en 4 pasos; es la primera prueba de `TestUniversal`.

**Uso.** *Codificar la máquina actual* escribe ⟨M, w⟩ y la tabla de correspondencia (cada estado con su $q_k$ y cada símbolo con su $X_k$). Para el ejemplo de palíndromos, ⟨M⟩ tiene 306 símbolos y ⟨M, abba⟩, 322. *Decodificar y ejecutar* reconstruye la máquina (estados $q_1, q_2, \ldots$ y símbolos con sus nombres originales o, si la codificación se pegó, $a, b, c, \ldots$), la corre con el límite de pasos y, si la codificación salió de la máquina actual, compara el resultado con el de la máquina corrida directamente: deben coincidir el veredicto, los pasos y la cinta. *Usar la máquina decodificada arriba* la pasa a la definición para dibujarla y simularla paso a paso.

![La máquina de palíndromos codificada con w = abba: la correspondencia de estados y símbolos, la máquina reconstruida (q1 a q7) y la comparación. La MTU y M aceptan en 15 pasos con la cinta vacía.](../../evidencias/practica8/app/06-mtu.png)

**Codificaciones mal formadas.** La decodificación no supone que la cadena sea correcta. Informa, con la posición del carácter, una cadena vacía, un símbolo distinto de 0 y 1, la falta del separador 111, una máquina sin transiciones, una transición con más o menos de cinco campos, un movimiento que no es 0 ni 00, dos transiciones para el mismo estado y símbolo, y el blanco dentro de la entrada. La interfaz marca el carácter del error entre corchetes.

![Una codificación con dos transiciones para q1 con X2: el error indica el carácter 16 y lo marca en la cadena.](../../evidencias/practica8/app/07-mtu-error.png)

**Alcance.** Esta máquina universal es un programa que lee ⟨M, w⟩ y simula M con el simulador del software; no es una máquina de Turing que lea la codificación en su cinta. Esa construcción, como máquina de JFLAP, corresponde a la Práctica 9.
