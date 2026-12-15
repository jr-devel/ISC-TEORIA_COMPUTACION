# Ejercicio 3. La máquina universal en el software interactivo

La sección nueva **Máquina universal** recibe una cadena ⟨M, w⟩, reconstruye y dibuja M, y ejecuta paso a paso la MTU de cuatro cintas del Ejercicio 2, importada desde su `.jff`. Al final compara el resultado con el de M corrida directamente. La lógica está en el núcleo y no depende de Flet:

| Capa | Archivo | Qué se agregó |
|---|---|---|
| Lógica | `src/nucleo/turing.py` | El comodín `~` de JFLAP en las máquinas de varias cintas: al leer coincide con cualquier símbolo, incluido el blanco; al escribir deja el símbolo como estaba. La validación rechaza dos reglas del mismo estado que puedan aplicarse a la misma combinación de símbolos. |
| Lógica | `src/nucleo/universal.py` | El esquema de codificación del Ejercicio 2 (`codificar`), la decodificación con mensajes de error y posición (`decodificar`), la carga de la MTU (`cargar_mtu`), la lectura de la configuración de M en las cintas de la MTU (`leer_m`) y la comparación con M directa (`ejecutar`). |
| Interfaz | `src/interfaz/vistas/universal.py` | La sección *Máquina universal*. |
| Interfaz | `src/interfaz/vistas/turing.py` | La tarjeta de MTU de la Práctica 8 se quitó. Esa MTU era un programa que simulaba M y usaba otro esquema (el blanco era $X_1$ y no había S). Ahora la máquina definida en *Máquinas de Turing* se puede traer a la sección nueva. |

## 3.1. Decodificación

En la tarjeta **1. La cadena ⟨M, w⟩** hay tres formas de obtener la cadena:

- elegir uno de los 18 ejemplos del Ejercicio 2, que se leen de `automatas/practica9/codificaciones.txt`;
- traer la máquina de la sección *Máquinas de Turing*, escribir w y pulsar *Codificar*;
- pegar cualquier cadena de ceros y unos. Los espacios y saltos de línea se ignoran.

*Decodificar* valida la cadena y reconstruye M: sus estados $q_1, q_2, \ldots$, con $q_1$ inicial y $q_2$ de aceptación, la tupla, la tabla de transiciones y el diagrama en el lienzo de la Práctica 5. Si la cadena salió de una máquina conocida (un ejemplo o *Codificar*), los símbolos conservan sus nombres. Si se pegó, $X_1$ = 0, $X_2$ = 1, $X_3$ = □, $X_4$ = a, $X_5$ = b, … (los nombres de Hopcroft para $X_1$ y $X_2$).

![La suma en binario con w = 10+11, decodificada: 10 estados, 25 reglas y 633 símbolos en ⟨M, w⟩; la tupla, la tabla y el diagrama de M.](../../evidencias/practica9/app/01-decodificar-suma.png)

**Validación.** `decodificar` no supone que la cadena sea correcta. Informa cada error con el carácter donde está y la interfaz lo marca entre corchetes:

| Error | Ejemplo | Mensaje |
|---|---|---|
| Cadena vacía | — | «La codificación está vacía» |
| Un símbolo que no es 0 ni 1 | `0101x` | «Sólo se admiten 0 y 1; hay «x» (carácter 5)» |
| Falta 111 | `01010100100` | «Falta el separador 111…» |
| No hay reglas | `111010` | «No hay ninguna regla antes del 111» |
| Una regla sin 5 campos | `01010100111` | «Una regla debe tener 5 campos… y ésta tiene 4» |
| Movimiento que no es 0, 00 ni 000 | `0101010010000111` | «Movimiento inválido: 0000 (carácter 10)» |
| Dos reglas para el mismo estado y símbolo | `01010100100 11 01010100100 111` | «Dos reglas para q1 con X1: la máquina no sería determinista (carácter 14)» |
| El blanco en la entrada | `01010100100 111 000` | «La entrada no puede contener el blanco (X₃ = 000)» |
| Separadores de más | `01010100100 111 01100` | «Hay un 1 de más…» |

Con una cadena mal formada no se puede preparar la MTU: aparece un aviso y el programa sigue funcionando.

![Una cadena con dos reglas para q1 con X1: el error dice qué pasa y marca el carácter 14.](../../evidencias/practica9/app/04-codificacion-mal-formada.png)

## 3.2. La MTU paso a paso

La tarjeta **3** importa la MTU desde un `.jff`. Por omisión es `automatas/practica9/mtu/mtu-corregida.jff`; la lista muestra cualquier máquina de cuatro cintas de la biblioteca, incluida la copia de la original. Así la MTU no está escrita en Python: es la misma máquina de JFLAP, con sus 50 estados y 115 transiciones, ejecutada por el simulador de la Práctica 8. Para importarla, el simulador tuvo que admitir el comodín `~`: las 115 transiciones lo usan en alguna cinta.

*Preparar* pone ⟨M, w⟩ en la cinta 1. Los botones ⏮ ◀ ▶ ⏭ van al inicio, retroceden, avanzan un paso de la MTU o corren hasta que se detiene. *Siguiente paso de M* avanza hasta que la MTU termina de simular un paso completo de M, es decir, hasta que vuelve a C9 después de mover la cabeza. En cada paso se muestran:

- el **número de paso y el estado de la MTU**, y la **fase** en palabras (por ejemplo, «Compara el símbolo que lee la regla con el que está bajo la cabeza de M»);
- las **cuatro cintas** con la cabeza resaltada: el programa, la cinta de M codificada, el estado de M y la auxiliar;
- **lo que la MTU sabe de M**: el estado de la cinta 3 y la cinta 2 decodificada, como descripción instantánea de M (`00 q1 11`). A mitad de un paso de M, mientras la MTU reescribe un símbolo, se indica que la posición de la cabeza no está definida;
- en el **diagrama de M**, el estado que dice la cinta 3, resaltado. Así se ve cómo avanza M dentro de la MTU.

![0*1* con w = 0011 después de dos pasos de M (359 pasos de la MTU): la MTU está en C9, la cinta 3 dice q1 y la cinta 2 tiene 0011 con la cabeza de M en el tercer símbolo; en el diagrama está resaltado q1.](../../evidencias/practica9/app/02-mtu-paso-a-paso.png)

**Límite de pasos.** El límite de pasos de la MTU es configurable (2 000 000 por omisión). Si se alcanza antes de que la MTU se detenga, el resultado es **inconcluso**, no rechazo: con más pasos podría aceptar. Es necesario porque, si M no se detiene, la MTU tampoco. La simulación guarda cada configuración, de modo que retroceder es volver a la anterior.

## 3.3. Comparación con la ejecución directa

*Comparar* corre la MTU sobre ⟨M, w⟩ hasta que se detiene (o hasta el límite) y corre M sobre w con el simulador de la Práctica 8. Después compara el resultado, los pasos, el estado final y la cinta de M: la de la MTU es la cinta 2 decodificada y sin los blancos de los extremos. *Coinciden* exige el mismo resultado y la misma cinta. Los pasos no tienen por qué coincidir, porque cada paso de M cuesta cientos a la MTU.

![La suma 10 + 11: la MTU acepta en 46 203 pasos y M en 49; las dos terminan con 101 en la cinta.](../../evidencias/practica9/app/03-mtu-suma-acepta.png)

![abba con un límite de 2000 pasos: la MTU no termina (inconcluso), mientras que M acepta en 15 pasos. La comparación dice que no coinciden y aclara que un inconcluso no dice si M acepta.](../../evidencias/practica9/app/05-inconcluso.png)

## 3.4. Pruebas automatizadas

`tests/test_universal.py` (135 casos) se suma a las pruebas de las prácticas anteriores. El repositorio pasa 825 pruebas en Python 3.11, 3.12 y 3.13.

| Grupo | Qué comprueba |
|---|---|
| Comodín | `~` lee cualquier símbolo, incluido el blanco, y deja el símbolo al escribir; dos reglas que se traslapan son no deterministas; una regla exacta y una con comodín conviven si difieren en otra cinta; la MTU se importa con sus 50 estados y 115 transiciones. |
| Esquema | El ejemplo del documento de correcciones; □ = $X_3$, S = 000, 0 y 1 primero; varios estados de aceptación en $q_2$; estado inicial de aceptación; sólo una cinta; ida y vuelta de las tres máquinas (la decodificada es la misma con los estados renumerados); nombres por omisión. |
| Mal formadas | Diez cadenas mal formadas con su mensaje y la posición exacta del error. |
| **Las 18 simulaciones** | Para cada máquina y entrada del Ejercicio 2: la MTU importada, corrida por el software, da el resultado esperado, el mismo que M directa y la misma cinta (en la suma, x + y en binario). Además coincide con **lo que respondió JFLAP 7.1** (`tests/datos/jflap_p9.json`): el mismo resultado, **el mismo número de pasos** y la misma cinta de la MTU, y la letra de la MTU de lyhng. También se revisa que `codificaciones.txt` tenga exactamente esas 18 cadenas. |
| Correcciones | Los casos C1, C2, C4, C5, C6 y C9 del documento de correcciones, en la MTU original y en la corregida, con el estado final y los pasos del documento; los cuatro casos de la lámina 225 con la cadena del informe (419, 525, 160 y 477 pasos) y la versión renumerada, que coincide. |
| Lista 7 | Cuatro máquinas de la Práctica 8 (393, 398, 405 y 406) en la MTU contra la ejecución directa, con todas las entradas de longitud 3 o 4. |
| Listas 7 y 8 | Las 78 corridas de las 13 máquinas que se detienen (393 a 401, 404, 405, 406 y 409) en la MTU: el mismo veredicto que M y que lo esperado, la cinta de cálculo comprobada y los mismos pasos que JFLAP 7.1; las de cálculo no rechazan ninguna palabra de longitud ≤ 5; los generadores 402 y 403 dan la misma cinta después de N pasos de M. |
| Configuración de M | `leer_m` entre pasos da la sucesión de descripciones instantáneas de M (`0 q1 011`, `00 q1 11`, …); con una máquina que no se detiene, la MTU y M dan inconcluso. |
| Interfaz | La sección carga los 18 ejemplos, decodifica, avanza y retrocede, avanza un paso de M, compara, marca el error de una cadena mal formada sin cerrarse, da inconcluso con un límite bajo y trae la máquina de *Máquinas de Turing*. |
