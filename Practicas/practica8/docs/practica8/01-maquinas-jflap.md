# Ejercicio 1. Máquinas de Turing de la Lista 7 en JFLAP

Se sigue la notación de Hopcroft, Motwani y Ullman (2007, cap. 8): $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$; el blanco $B$ (que JFLAP dibuja □) está en $\Gamma$ pero no en $\Sigma$, y la cabeza empieza sobre el primer símbolo de la entrada. $\delta(q, X) = (p, Y, D)$: en $q$ leyendo $X$, escribe $Y$, mueve la cabeza en la dirección $D$ y pasa a $p$. La máquina se detiene cuando no hay transición o al entrar a un estado de aceptación (así lo hace JFLAP); acepta si se detiene en un estado de aceptación y rechaza si se detiene en otro. Las descripciones instantáneas se escriben $X_1 \cdots X_{i-1}\, q\, X_i \cdots X_n$.

En la tabla de transiciones hay una fila por estado y una columna por símbolo de cinta: la celda es $(p, Y, D)$, y «—» indica que la máquina se detiene; → marca el estado inicial y * los de aceptación.

Cada máquina se verificó con `herramientas/p8_turing.py`, que la corre en el simulador del software con **todas** las entradas hasta cierta longitud. Después se corrieron en JFLAP 7.1 las mismas cadenas (*Input → Multiple Run*) y el paso a paso de una aceptada y una rechazada (*Input → Step*). Las respuestas de JFLAP están en `tests/datos/jflap_p8.json` y los `.jff` en `automatas/practica8/`.

| Ejercicio | Qué hace | Tipo | Cintas | Estados | Verificada con | ¿Se detiene siempre? |
|----|--------------|------|---:|---:|------|--------|
| [393](#ejercicio-393) | Números binarios con tantos 0 como 1 | lenguaje | 1 | 5 | 2047 entradas | sí: recursivo |
| [394](#ejercicio-394) | Números binarios con $n$ ceros y $n + 1$ unos | lenguaje | 1 | 6 | 2047 entradas | sí: recursivo |
| [395](#ejercicio-395) | $a^nb^nc^n$ | lenguaje | 1 | 6 | 3280 entradas | sí: recursivo |
| [396](#ejercicio-396) | Suma $100_2$ a un binario | función | 1 | 6 | 1023 entradas | sí |
| [397](#ejercicio-397) | Suma $11_2$ a un binario | función | 1 | 7 | 1023 entradas | sí |
| [398](#ejercicio-398) | $w \mapsto ww^R$ | función | 1 | 7 | 511 entradas | sí |
| [399](#ejercicio-399) | Unario a binario | función | 1 | 10 | 16 entradas | sí |
| [400](#ejercicio-400) | Invierte la cadena | función | 1 | 7 | 511 entradas | sí |
| [401](#ejercicio-401) | $n \bmod 3$ en unario → binario | función | 1 | 5 | 16 entradas | sí |
| [402](#ejercicio-402) | Genera $a^{2i}$, $i \ge 1$ | generador | 1 | 14 | paso a paso | no: es un generador |
| [403](#ejercicio-403) | Genera $\{0, 1\}^*$ en orden canónico | generador | 1 | 13 | paso a paso | no: es un generador |
| [404](#ejercicio-404) | Análisis de la máquina dada | función | 1 | 3 | 2047 entradas | sí |
| [405](#ejercicio-405) | Suma en unario | función | 1 | 5 | 1023 entradas | sí |
| [406](#ejercicio-406) | Paréntesis balanceados | lenguaje | 1 | 4 | 8191 entradas | sí: recursivo |
| [407](#ejercicio-407) | Producto en unario (dos cintas) | función | 2 | 6 | 255 entradas | sí |
| [408](#ejercicio-408) | $a^iba^i$ (dos cintas) | lenguaje | 2 | 3 | 4095 entradas | sí: recursivo |

## Ejercicio 393

**Enunciado.** Diseñe una máquina de Turing que detecte los números binarios con la misma cantidad de 0’s que de 1’s.

**Idea.** En cada pasada se tacha (con $X$) el primer símbolo sin tachar y, más a la derecha, un símbolo del otro tipo; después se regresa al inicio. Si al buscar la pareja se llega al blanco, sobran símbolos de un tipo y la máquina se detiene en $q_1$ o $q_2$ (no finales): rechaza. Si en $q_0$ ya no queda nada sin tachar, acepta. $q_1$ busca un 1 (se tachó un 0), $q_2$ busca un 0 y $q_3$ regresa al inicio.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $qf$, $q3\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $X$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| →q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qf, □, S) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| *qf | — | — | — | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |

**Movimiento S.** Usa S (la cabeza se queda en su lugar) en `q0, B > qf, B, S`. Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier símbolo, lo deja igual y regresa a la izquierda: `q0, B > qf', B, R`, `qf', 0 > qf, 0, L`, `qf', 1 > qf, 1, L`, `qf', X > qf, X, L`, `qf', B > qf, B, L`. Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 1 | vacía | Accept |
| `01` | acepta | 7 | `XX` | Accept |
| `100110` | acepta | 31 | `XXXXXX` | Accept |
| `00110110` | acepta | 51 | `XXXXXXXX` | Accept |
| `01110001` | acepta | 51 | `XXXXXXXX` | Accept |
| `1100` | acepta | 19 | `XXXX` | Accept |
| `0110` | acepta | 17 | `XXXX` | Accept |
| `0` | rechaza | 1 | `X` | Reject |
| `000010` | rechaza | 16 | `XX00X0` | Reject |
| `0001110` | rechaza | 37 | `XXXXXXX` | Reject |
| `1000111` | rechaza | 33 | `XXXXXXX` | Reject |
| `1111111` | rechaza | 7 | `X111111` | Reject |
| `011` | rechaza | 7 | `XXX` | Reject |
| `11010` | rechaza | 21 | `XXXXX` | Reject |

La máquina coincide con la definición del lenguaje en las 2047 entradas de longitud ≤ 10.

![Multiple Run de 393 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-393-multiple.png)

**Descripciones instantáneas de `01`** (aceptada, 7 pasos):

```text
q0 01 ⊢ X q1 1 ⊢ q3 XX ⊢ q3 □XX ⊢ q0 XX ⊢ X q0 X ⊢ XX q0 □ ⊢ XX qf □
```

![JFLAP con 01 después de 7 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-393-paso-aceptada.png)

**Descripciones instantáneas de `11010`** (rechazada, 21 pasos; se detiene en q2, que no es de aceptación):

```text
q0 11010 ⊢ X q2 1010 ⊢ X1 q2 010 ⊢ X q3 1X10 ⊢ q3 X1X10 ⊢ q3 □X1X10 ⊢ q0 X1X10 ⊢ X q0 1X10 ⊢
XX q2 X10 ⊢ XXX q2 10 ⊢ XXX1 q2 0 ⊢ XXX q3 1X ⊢ XX q3 X1X ⊢ X q3 XX1X ⊢ q3 XXX1X ⊢ q3 □XXX1X ⊢
q0 XXX1X ⊢ X q0 XX1X ⊢ XX q0 X1X ⊢ XXX q0 1X ⊢ XXXX q2 X ⊢ XXXXX q2 □
```

![JFLAP con 11010 después de 21 pasos con Step: se detuvo en q2.](../../evidencias/practica8/jflap/lista7-393-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Cada pasada tacha dos símbolos o se detiene, así que hay a lo más $|w|/2 + 1$ pasadas de $O(|w|)$ pasos. En las 2047 entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje que reconoce no sólo es recursivamente enumerable: es **recursivo**.

## Ejercicio 394

**Enunciado.** Diseñe una máquina de Turing que detecte los números binarios con $n$ 0’s y $n + 1$ 1’s, para algún número natural $n$.

**Idea.** Se reduce a 393: el estado $q_a$ busca el primer 1 y lo tacha (si no hay ningún 1, se detiene en el blanco y rechaza); después regresa al inicio y la máquina de 393 comprueba que lo que queda tiene tantos 0 como 1.

$M = (Q, \Sigma, \Gamma, \delta, qa, \square, F)$ con $Q = \{qa$, $q3$, $q0$, $q1$, $q2$, $qf\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $X$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| →qa | (qa, 0, R) | (q3, X, L) | — | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |
| q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qf, □, S) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| *qf | — | — | — | — |

**Movimiento S.** Usa S (la cabeza se queda en su lugar) en `q0, B > qf, B, S`. Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier símbolo, lo deja igual y regresa a la izquierda: `q0, B > qf', B, R`, `qf', 0 > qf, 0, L`, `qf', 1 > qf, 1, L`, `qf', X > qf, X, L`, `qf', B > qf, B, L`. Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `1` | acepta | 4 | `X` | Accept |
| `0010111` | acepta | 50 | `XXXXXXX` | Accept |
| `1001011` | acepta | 44 | `XXXXXXX` | Accept |
| `1101100` | acepta | 42 | `XXXXXXX` | Accept |
| `001011110` | acepta | 70 | `XXXXXXXXX` | Accept |
| `011` | acepta | 14 | `XXX` | Accept |
| λ | rechaza | 0 | vacía | Reject |
| `0` | rechaza | 1 | `0` | Reject |
| `010100` | rechaza | 18 | `XXXX00` | Reject |
| `0011010` | rechaza | 33 | `XXXXXX0` | Reject |
| `1111111` | rechaza | 9 | `XX11111` | Reject |
| `1101` | rechaza | 12 | `XXXX` | Reject |
| `01` | rechaza | 6 | `XX` | Reject |
| `0011` | rechaza | 18 | `XXXX` | Reject |

La máquina coincide con la definición del lenguaje en las 2047 entradas de longitud ≤ 10.

![Multiple Run de 394 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-394-multiple.png)

**Descripciones instantáneas de `011`** (aceptada, 14 pasos):

```text
qa 011 ⊢ 0 qa 11 ⊢ q3 0X1 ⊢ q3 □0X1 ⊢ q0 0X1 ⊢ X q1 X1 ⊢ XX q1 1 ⊢ X q3 XX ⊢ q3 XXX ⊢ q3 □XXX ⊢
q0 XXX ⊢ X q0 XX ⊢ XX q0 X ⊢ XXX q0 □ ⊢ XXX qf □
```

![JFLAP con 011 después de 14 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-394-paso-aceptada.png)

**Descripciones instantáneas de `0011`** (rechazada, 18 pasos; se detiene en q1, que no es de aceptación):

```text
qa 0011 ⊢ 0 qa 011 ⊢ 00 qa 11 ⊢ 0 q3 0X1 ⊢ q3 00X1 ⊢ q3 □00X1 ⊢ q0 00X1 ⊢ X q1 0X1 ⊢ X0 q1 X1 ⊢
X0X q1 1 ⊢ X0 q3 XX ⊢ X q3 0XX ⊢ q3 X0XX ⊢ q3 □X0XX ⊢ q0 X0XX ⊢ X q0 0XX ⊢ XX q1 XX ⊢ XXX q1 X ⊢
XXXX q1 □
```

![JFLAP con 0011 después de 18 pasos con Step: se detuvo en q1.](../../evidencias/practica8/jflap/lista7-394-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Tacha un 1 en una sola pasada (o se detiene si no hay) y después hace lo mismo que 393, que siempre se detiene. En las 2047 entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje que reconoce no sólo es recursivamente enumerable: es **recursivo**.

## Ejercicio 395

**Enunciado.** Diseñe una máquina de Turing que detecte las palabras de la forma $a^nb^nc^n$ para algún número natural $n$.

**Idea.** En cada pasada se tacha la primera $a$ ($X$), la primera $b$ ($Y$) y la primera $c$ ($Z$), y se regresa a la última $X$. Cuando en $q_0$ aparece una $Y$, ya no quedan $a$: $q_4$ comprueba que a la derecha sólo hay $Y$ y $Z$ (no sobran $b$ ni $c$). El orden $a\ldots b\ldots c$ se garantiza porque $q_1$ sólo cruza $a$ y $Y$, y $q_2$ sólo $b$ y $Z$. $\lambda$ se acepta ($n = 0$).

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q4$, $qf$, $q2$, $q3\}$, $\Sigma = \{a$, $b$, $c\}$, $\Gamma = \{X$, $Y$, $Z$, $a$, $b$, $c$, $\square\}$, $F = \{qf\}$.

| δ | X | Y | Z | a | b | c | □ |
|---|---|---|---|---|---|---|---|
| →q0 | — | (q4, Y, R) | — | (q1, X, R) | — | — | (qf, □, S) |
| q1 | — | (q1, Y, R) | — | (q1, a, R) | (q2, Y, R) | — | — |
| q4 | — | (q4, Y, R) | (q4, Z, R) | — | — | — | (qf, □, S) |
| *qf | — | — | — | — | — | — | — |
| q2 | — | — | (q2, Z, R) | — | (q2, b, R) | (q3, Z, L) | — |
| q3 | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | (q3, a, L) | (q3, b, L) | — | — |

**Movimiento S.** Usa S (la cabeza se queda en su lugar) en `q0, B > qf, B, S`, `q4, B > qf, B, S`. Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier símbolo, lo deja igual y regresa a la izquierda: `q0, B > qf', B, R`, `q4, B > qf', B, R`, `qf', X > qf, X, L`, `qf', Y > qf, Y, L`, `qf', Z > qf, Z, L`, `qf', a > qf, a, L`, `qf', b > qf, b, L`, `qf', c > qf, c, L`, `qf', B > qf, B, L`. Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 1 | vacía | Accept |
| `abc` | acepta | 8 | `XYZ` | Accept |
| `aabbcc` | acepta | 23 | `XXYYZZ` | Accept |
| `aaabbbccc` | acepta | 46 | `XXXYYYZZZ` | Accept |
| `aaaabbbbcccc` | acepta | 77 | `XXXXYYYYZZZZ` | Accept |
| `a` | rechaza | 1 | `X` | Reject |
| `bcbccc` | rechaza | 0 | `bcbccc` | Reject |
| `acacacc` | rechaza | 1 | `Xcacacc` | Reject |
| `bcbcbcc` | rechaza | 0 | `bcbcbcc` | Reject |
| `ccccccc` | rechaza | 0 | `ccccccc` | Reject |
| `aabbc` | rechaza | 13 | `XXYYZ` | Reject |
| `abcabc` | rechaza | 7 | `XYZabc` | Reject |
| `acb` | rechaza | 1 | `Xcb` | Reject |

La máquina coincide con la definición del lenguaje en las 3280 entradas de longitud ≤ 7.

![Multiple Run de 395 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-395-multiple.png)

**Descripciones instantáneas de `abc`** (aceptada, 8 pasos):

```text
q0 abc ⊢ X q1 bc ⊢ XY q2 c ⊢ X q3 YZ ⊢ q3 XYZ ⊢ X q0 YZ ⊢ XY q4 Z ⊢ XYZ q4 □ ⊢ XYZ qf □
```

![JFLAP con abc después de 8 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-395-paso-aceptada.png)

**Descripciones instantáneas de `aabbc`** (rechazada, 13 pasos; se detiene en q2, que no es de aceptación):

```text
q0 aabbc ⊢ X q1 abbc ⊢ Xa q1 bbc ⊢ XaY q2 bc ⊢ XaYb q2 c ⊢ XaY q3 bZ ⊢ Xa q3 YbZ ⊢ X q3 aYbZ ⊢
q3 XaYbZ ⊢ X q0 aYbZ ⊢ XX q1 YbZ ⊢ XXY q1 bZ ⊢ XXYY q2 Z ⊢ XXYYZ q2 □
```

![JFLAP con aabbc después de 13 pasos con Step: se detuvo en q2.](../../evidencias/practica8/jflap/lista7-395-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Cada pasada tacha una $a$, una $b$ y una $c$ o se detiene; la comprobación final es un solo recorrido. $\{a^nb^nc^n\}$ no es independiente del contexto, pero sí recursivo. En las 3280 entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje que reconoce no sólo es recursivamente enumerable: es **recursivo**.

## Ejercicio 396

**Enunciado.** Diseñe una máquina de Turing que tome como entrada la representación binaria de un número natural $n$ y deje en la cinta $n + 100$ (el 100 binario es el 4 decimal).

**Idea.** Sumar $100_2$ es sumar 1 a partir del tercer bit menos significativo. $q_0$ va al final de la entrada; $q_1$ y $q_2$ saltan los dos últimos bits (si el número tiene menos de tres bits, escriben 0 en los blancos); $q_3$ suma 1 con acarreo: cada 1 se vuelve 0 y sigue a la izquierda, el primer 0 (o blanco) se vuelve 1. $q_4$ regresa al inicio para dejar la cabeza sobre el resultado.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $q3$, $q4$, $qf\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, □, L) |
| q1 | (q2, 0, L) | (q2, 1, L) | (q2, 0, L) |
| q2 | (q3, 0, L) | (q3, 1, L) | (q3, 0, L) |
| q3 | (q4, 1, L) | (q3, 0, L) | (q4, 1, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (qf, □, R) |
| *qf | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `0` | acepta | 6 | `100` | Accept |
| `1` | acepta | 6 | `101` | Accept |
| `11` | acepta | 7 | `111` | Accept |
| `101` | acepta | 9 | `1001` | Accept |
| `1100` | acepta | 11 | `10000` | Accept |
| `11111` | acepta | 13 | `100011` | Accept |
| λ | acepta | 5 | `100` | Accept |
| `111` | acepta | 9 | `1011` | Accept |

En las 1023 entradas de longitud ≤ 9, la cinta final es la esperada.

![Multiple Run de 396 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-396-multiple.png)

**Descripciones instantáneas de `11`** (con entrada válida, 7 pasos):

```text
q0 11 ⊢ 1 q0 1 ⊢ 11 q0 □ ⊢ 1 q1 1 ⊢ q2 11 ⊢ q3 □11 ⊢ q4 □111 ⊢ qf 111
```

![JFLAP con 11 después de 7 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-396-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Recorre la entrada hasta el final, el acarreo avanza a la izquierda a lo más $|w| + 1$ celdas y regresa al inicio. En las 1023 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 397

**Enunciado.** Diseñe una máquina de Turing que a un número binario le sume 11 (equivalente a 3 en decimal).

**Idea.** $n + 3 = (n + 1) + 2$. Primero se suma 1 en el bit menos significativo ($q_1$, con acarreo); luego se regresa al final ($q_2$), se salta el último bit ($q_3$) y se suma 1 en el segundo bit ($q_4$), que equivale a sumar 2. $q_5$ regresa al inicio.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $q3$, $q4$, $q5$, $qf\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, □, L) |
| q1 | (q2, 1, R) | (q1, 0, L) | (q2, 1, R) |
| q2 | (q2, 0, R) | (q2, 1, R) | (q3, □, L) |
| q3 | (q4, 0, L) | (q4, 1, L) | — |
| q4 | (q5, 1, L) | (q4, 0, L) | (q5, 1, L) |
| q5 | (q5, 0, L) | (q5, 1, L) | (qf, □, R) |
| *qf | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `0` | acepta | 7 | `11` | Accept |
| `1` | acepta | 10 | `100` | Accept |
| `10` | acepta | 9 | `101` | Accept |
| `101` | acepta | 13 | `1000` | Accept |
| `111` | acepta | 17 | `1010` | Accept |
| `1101` | acepta | 15 | `10000` | Accept |
| `11` | acepta | 13 | `110` | Accept |

En las 1023 entradas de longitud ≤ 9, la cinta final es la esperada.

![Multiple Run de 397 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-397-multiple.png)

**Descripciones instantáneas de `10`** (con entrada válida, 9 pasos):

```text
q0 10 ⊢ 1 q0 0 ⊢ 10 q0 □ ⊢ 1 q1 0 ⊢ 11 q2 □ ⊢ 1 q3 1 ⊢ q4 11 ⊢ q4 □01 ⊢ q5 □101 ⊢ qf 101
```

![JFLAP con 10 después de 9 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-397-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Son dos sumas de 1 con acarreo y tres recorridos de la entrada, cada uno de longitud acotada. En las 1023 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 398

**Enunciado.** Diseñe una máquina de Turing que reciba una cadena binaria $w$ y, al terminar el procedimiento, devuelva $ww'$, donde $w'$ es la palabra $w$ escrita al revés.

**Idea.** Se copian los símbolos de $w$ de derecha a izquierda al final de la cinta: en cada vuelta, $q_1$ busca hacia la izquierda el último símbolo sin marcar de $w$, lo marca ($0 \to A$, $1 \to C$) y $q_2$ o $q_3$ lo escriben al final con una marca distinta ($x$ por 0, $y$ por 1). Como se toman de derecha a izquierda, lo copiado es $w'$. Cuando $q_1$ llega al blanco izquierdo ya no quedan símbolos sin marcar y $q_5$ cambia las marcas por los dígitos originales.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $q3$, $q5$, $q6$, $qf\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $A$, $C$, $x$, $y$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | A | C | x | y | □ |
|---|---|---|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | — | — | — | — | (q1, □, L) |
| q1 | (q2, A, R) | (q3, C, R) | (q1, A, L) | (q1, C, L) | (q1, x, L) | (q1, y, L) | (q5, □, R) |
| q2 | — | — | (q2, A, R) | (q2, C, R) | (q2, x, R) | (q2, y, R) | (q1, x, L) |
| q3 | — | — | (q3, A, R) | (q3, C, R) | (q3, x, R) | (q3, y, R) | (q1, y, L) |
| q5 | — | — | (q5, 0, R) | (q5, 1, R) | (q5, 0, R) | (q5, 1, R) | (q6, □, L) |
| q6 | (q6, 0, L) | (q6, 1, L) | — | — | — | — | (qf, □, R) |
| *qf | — | — | — | — | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 4 | vacía | Accept |
| `0` | acepta | 12 | `00` | Accept |
| `01` | acepta | 24 | `0110` | Accept |
| `011` | acepta | 40 | `011110` | Accept |
| `1101` | acepta | 60 | `11011011` | Accept |
| `10010` | acepta | 84 | `1001001001` | Accept |
| `10` | acepta | 24 | `1001` | Accept |

En las 511 entradas de longitud ≤ 8, la cinta final es la esperada.

![Multiple Run de 398 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-398-multiple.png)

**Descripciones instantáneas de `01`** (con entrada válida, 24 pasos):

```text
q0 01 ⊢ 0 q0 1 ⊢ 01 q0 □ ⊢ 0 q1 1 ⊢ 0C q3 □ ⊢ 0 q1 Cy ⊢ q1 0Cy ⊢ A q2 Cy ⊢ AC q2 y ⊢ ACy q2 □ ⊢
AC q1 yx ⊢ A q1 Cyx ⊢ q1 ACyx ⊢ q1 □ACyx ⊢ q5 ACyx ⊢ 0 q5 Cyx ⊢ 01 q5 yx ⊢ 011 q5 x ⊢ 0110 q5 □ ⊢
011 q6 0 ⊢ 01 q6 10 ⊢ 0 q6 110 ⊢ q6 0110 ⊢ q6 □0110 ⊢ qf 0110
```

![JFLAP con 01 después de 24 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-398-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Cada vuelta marca un símbolo de $w$ que no estaba marcado, así que hay $|w|$ vueltas y una pasada final. En las 511 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 399

**Enunciado.** Diseñe una máquina de Turing que convierta un número en notación unaria a notación binaria.

**Idea.** A la izquierda de la entrada se coloca un contador binario en 0 separado por $\#$ ($s_1$, $s_2$). En cada vuelta, $s_3$ busca el primer 1 de la entrada y lo tacha ($X$), $s_4$ regresa al $\#$ y $s_5$ suma 1 al contador (acarreo hacia la izquierda); $s_6$ vuelve al $\#$. Cuando ya no quedan unos, $s_7$ borra las $X$ y el $\#$, y $s_8$ regresa al inicio del contador, que contiene $n$ en binario. Con la entrada vacía escribe 0.

$M = (Q, \Sigma, \Gamma, \delta, s0, \square, F)$ con $Q = \{s0$, $qf$, $s1$, $s2$, $s3$, $s4$, $s7$, $s5$, $s6$, $s8\}$, $\Sigma = \{1\}$, $\Gamma = \{\#$, $0$, $1$, $X$, $\square\}$, $F = \{qf\}$.

| δ | # | 0 | 1 | X | □ |
|---|---|---|---|---|---|
| →s0 | — | — | (s1, 1, L) | — | (qf, 0, S) |
| *qf | — | — | — | — | — |
| s1 | — | — | — | — | (s2, #, L) |
| s2 | — | — | — | — | (s3, 0, R) |
| s3 | (s3, #, R) | (s3, 0, R) | (s4, X, L) | (s3, X, R) | (s7, □, L) |
| s4 | (s5, #, L) | — | — | (s4, X, L) | — |
| s7 | (s8, □, L) | — | — | (s7, □, L) | — |
| s5 | — | (s6, 1, R) | (s5, 0, L) | — | (s6, 1, R) |
| s6 | (s3, #, R) | (s6, 0, R) | (s6, 1, R) | — | — |
| s8 | — | (s8, 0, L) | (s8, 1, L) | — | (qf, □, R) |

**Movimiento S.** Usa S (la cabeza se queda en su lugar) en `s0, B > qf, 0, S`. Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier símbolo, lo deja igual y regresa a la izquierda: `s0, B > qf', 0, R`, `qf', # > qf, #, L`, `qf', 0 > qf, 0, L`, `qf', 1 > qf, 1, L`, `qf', X > qf, X, L`, `qf', B > qf, B, L`. Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 1 | `0` | Accept |
| `1` | acepta | 14 | `1` | Accept |
| `11` | acepta | 25 | `10` | Accept |
| `111` | acepta | 35 | `11` | Accept |
| `11111` | acepta | 66 | `101` | Accept |
| `11111111` | acepta | 129 | `1000` | Accept |
| `1111` | acepta | 52 | `100` | Accept |

En las 16 entradas de longitud ≤ 15, la cinta final es la esperada.

![Multiple Run de 399 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-399-multiple.png)

**Descripciones instantáneas de `11`** (con entrada válida, 25 pasos):

```text
s0 11 ⊢ s1 □11 ⊢ s2 □#11 ⊢ 0 s3 #11 ⊢ 0# s3 11 ⊢ 0 s4 #X1 ⊢ s5 0#X1 ⊢ 1 s6 #X1 ⊢ 1# s3 X1 ⊢
1#X s3 1 ⊢ 1# s4 XX ⊢ 1 s4 #XX ⊢ s5 1#XX ⊢ s5 □0#XX ⊢ 1 s6 0#XX ⊢ 10 s6 #XX ⊢ 10# s3 XX ⊢
10#X s3 X ⊢ 10#XX s3 □ ⊢ 10#X s7 X ⊢ 10# s7 X ⊢ 10 s7 # ⊢ 1 s8 0 ⊢ s8 10 ⊢ s8 □10 ⊢ qf 10
```

![JFLAP con 11 después de 25 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-399-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Cada vuelta tacha un 1 de la entrada; tras $n$ vueltas se borran las marcas y se detiene. En las 16 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 400

**Enunciado.** Construya una máquina de Turing que, dada una cadena $w \in \{a, b\}^*$, calcule $w^R$, es decir, invierta la cadena. a) Describa la idea del funcionamiento de la máquina que propone. b) Escriba todos los elementos de la tupla y la función de transición. c) Muestre con un ejemplo pequeño el funcionamiento de su máquina.

**a) Idea.** Igual que en 398: se copia $w$ al revés a la derecha de la entrada, marcando cada símbolo de $w$ ($a \to A$, $b \to C$) y escribiendo la copia con marcas $x$ ($a$) y $y$ ($b$). Al terminar, $q_5$ borra los símbolos originales (los vuelve blancos) y cambia $x, y$ por $a, b$. Lo que queda en la cinta es exactamente $w^R$, y $q_6$ lleva la cabeza a su primer símbolo.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $q3$, $q5$, $q6$, $qf\}$, $\Sigma = \{a$, $b\}$, $\Gamma = \{A$, $C$, $a$, $b$, $x$, $y$, $\square\}$, $F = \{qf\}$.

| δ | A | C | a | b | x | y | □ |
|---|---|---|---|---|---|---|---|
| →q0 | — | — | (q0, a, R) | (q0, b, R) | — | — | (q1, □, L) |
| q1 | (q1, A, L) | (q1, C, L) | (q2, A, R) | (q3, C, R) | (q1, x, L) | (q1, y, L) | (q5, □, R) |
| q2 | (q2, A, R) | (q2, C, R) | — | — | (q2, x, R) | (q2, y, R) | (q1, x, L) |
| q3 | (q3, A, R) | (q3, C, R) | — | — | (q3, x, R) | (q3, y, R) | (q1, y, L) |
| q5 | (q5, □, R) | (q5, □, R) | — | — | (q5, a, R) | (q5, b, R) | (q6, □, L) |
| q6 | — | — | (q6, a, L) | (q6, b, L) | — | — | (qf, □, R) |
| *qf | — | — | — | — | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 4 | vacía | Accept |
| `a` | acepta | 11 | `a` | Accept |
| `ab` | acepta | 22 | `ba` | Accept |
| `abb` | acepta | 37 | `bba` | Accept |
| `aabab` | acepta | 79 | `babaa` | Accept |
| `babba` | acepta | 79 | `abbab` | Accept |
| `baab` | acepta | 56 | `baab` | Accept |

En las 511 entradas de longitud ≤ 8, la cinta final es la esperada.

![Multiple Run de 400 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-400-multiple.png)

**Descripciones instantáneas de `ab`** (con entrada válida, 22 pasos):

```text
q0 ab ⊢ a q0 b ⊢ ab q0 □ ⊢ a q1 b ⊢ aC q3 □ ⊢ a q1 Cy ⊢ q1 aCy ⊢ A q2 Cy ⊢ AC q2 y ⊢ ACy q2 □ ⊢
AC q1 yx ⊢ A q1 Cyx ⊢ q1 ACyx ⊢ q1 □ACyx ⊢ q5 ACyx ⊢ q5 Cyx ⊢ q5 yx ⊢ b q5 x ⊢ ba q5 □ ⊢ b q6 a ⊢
q6 ba ⊢ q6 □ba ⊢ qf ba
```

![JFLAP con ab después de 22 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-400-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Como en 398, cada vuelta marca un símbolo; tras $|w|$ vueltas se borra el original y se detiene. En las 511 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 401

**Enunciado.** Diseñe una máquina de Turing que calcule el residuo de la división de $n$ por 3, para cualquier número natural $n \ge 1$, escrito en el sistema de numeración unario ($n$ se representa como una secuencia de $n$ unos).

**Idea.** Los estados $r_0$, $r_1$, $r_2$ recuerdan cuántos unos se han leído módulo 3; cada 1 se borra al leerlo. Al llegar al blanco se escribe el residuo en binario ($0$, $1$ o $10$) y la cabeza queda sobre su primer dígito.

$M = (Q, \Sigma, \Gamma, \delta, r0, \square, F)$ con $Q = \{r0$, $r1$, $r2$, $qf$, $t\}$, $\Sigma = \{1\}$, $\Gamma = \{0$, $1$, $\square\}$, $F = \{qf\}$.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →r0 | — | (r1, □, R) | (qf, 0, S) |
| r1 | — | (r2, □, R) | (qf, 1, S) |
| r2 | — | (r0, □, R) | (t, 1, R) |
| *qf | — | — | — |
| t | — | — | (qf, 0, L) |

**Movimiento S.** Usa S (la cabeza se queda en su lugar) en `r0, B > qf, 0, S`, `r1, B > qf, 1, S`. Con sólo L y R se obtiene lo mismo moviendo la cabeza a la derecha hacia un estado auxiliar que, con cualquier símbolo, lo deja igual y regresa a la izquierda: `r0, B > qf', 0, R`, `r1, B > qf', 1, R`, `qf', 0 > qf, 0, L`, `qf', 1 > qf, 1, L`, `qf', B > qf, B, L`. Son dos pasos en lugar de uno y la cinta queda igual; el software hace este cambio al importar el `.jff`.

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `1` | acepta | 2 | `1` | Accept |
| `11` | acepta | 4 | `10` | Accept |
| `111` | acepta | 4 | `0` | Accept |
| `1111` | acepta | 5 | `1` | Accept |
| `11111` | acepta | 7 | `10` | Accept |
| `1111111` | acepta | 8 | `1` | Accept |
| `11111111` | acepta | 10 | `10` | Accept |

En las 16 entradas de longitud ≤ 15, la cinta final es la esperada.

![Multiple Run de 401 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-401-multiple.png)

**Descripciones instantáneas de `11`** (con entrada válida, 4 pasos):

```text
r0 11 ⊢ r1 1 ⊢ r2 □ ⊢ 1 t □ ⊢ qf 10
```

![JFLAP con 11 después de 4 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-401-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Recorre la entrada una sola vez y escribe a lo más dos dígitos. En las 16 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 402

**Enunciado.** Diseñe una máquina de Turing que genere cadenas con un número par positivo de $a$’s sobre $\Sigma = \{a\}$, es decir, el lenguaje $L = \{a^{2i} \mid i \ge 1\}$.

**Idea.** La máquina escribe en la cinta las palabras de $L$ en orden, separadas por $\#$: $aa\#aaaa\#\cdots$. Empieza con la cinta vacía y escribe $aa\#$ ($s_0$–$s_2$). En cada vuelta copia el último bloque al final de la cinta: $s_4$ marca la siguiente $a$ del bloque con $b$, $s_5$ escribe una $a$ al final y $s_6$ regresa a la marca. Cuando el bloque está copiado, $s_7$–$s_9$ agregan $aa\#$ (así el bloque nuevo tiene dos $a$ más), $s_{11}$ restaura las $b$ a $a$ y $s_{12}$, $s_{13}$ y $s_3$ se colocan al inicio del último bloque. Como genera un lenguaje infinito, no tiene estados finales y nunca se detiene; es un enumerador.

$M = (Q, \Sigma, \Gamma, \delta, s0, \square, F)$ con $Q = \{s0$, $s1$, $s2$, $s3$, $s4$, $s5$, $s7$, $s6$, $s8$, $s9$, $s10$, $s11$, $s12$, $s13\}$, $\Sigma = \{a\}$, $\Gamma = \{\#$, $a$, $b$, $\square\}$, $F = \varnothing$.

| δ | # | a | b | □ |
|---|---|---|---|---|
| →s0 | — | — | — | (s1, a, R) |
| s1 | — | — | — | (s2, a, R) |
| s2 | — | — | — | (s3, #, L) |
| s3 | (s4, #, R) | (s3, a, L) | — | (s4, □, R) |
| s4 | (s7, #, R) | (s5, b, R) | — | — |
| s5 | (s5, #, R) | (s5, a, R) | (s5, b, R) | (s6, a, L) |
| s7 | — | (s7, a, R) | — | (s8, a, R) |
| s6 | (s6, #, L) | (s6, a, L) | (s4, b, R) | — |
| s8 | — | — | — | (s9, a, R) |
| s9 | — | — | — | (s10, #, L) |
| s10 | (s11, #, L) | (s10, a, L) | — | — |
| s11 | (s12, #, R) | — | (s11, a, L) | (s12, □, R) |
| s12 | (s12, #, R) | (s12, a, R) | — | (s13, □, L) |
| s13 | (s3, #, L) | — | — | — |


**Simulación.** Es un enumerador: nunca se detiene. Con la cinta vacía, después de 483 pasos la cinta contiene `aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#` (con un límite de 483 pasos, el simulador del software informa *inconcluso*).

![JFLAP después de 483 pasos con Step.](../../evidencias/practica8/jflap/lista7-402-paso-generada.png)

**¿Se detiene con toda entrada?** No. Es un enumerador: escribe en la cinta, una tras otra, las palabras $aa$, $aaaa$, $aaaaaa$, $\ldots$ y nunca se detiene; no tiene estados de aceptación.

## Ejercicio 403

**Enunciado.** Diseñe una máquina de Turing que genere todas las cadenas de ceros y unos en orden lexicográfico: ordenadas por longitud y, entre las de la misma longitud, lexicográficamente (con $0 < 1$).

**Idea.** La cinta guarda las cadenas generadas, cada una precedida por $\#$: $\#\,\#0\#1\#00\#01\#\cdots$ (la primera es $\lambda$). Para obtener la siguiente se copia la última al final ($i_2$–$i_6$, marcando con $x$ y $y$ como en 398) y se le suma 1 en “orden de longitud”: desde la derecha, cada 1 se vuelve 0 ($i_7$); el primer 0 se vuelve 1 y termina; si todos eran 1, se llega al $\#$ y se agrega un 0 al final ($i_9$), de modo que $1\cdots1$ pasa a $0\cdots00$, la primera cadena de la longitud siguiente. $i_{10}$ restaura las marcas y $i_{11}$ abre el siguiente bloque. Nunca se detiene.

$M = (Q, \Sigma, \Gamma, \delta, s, \square, F)$ con $Q = \{s$, $s2$, $i1$, $i2$, $i3$, $i4$, $i5$, $i6$, $i7$, $i8$, $i9$, $i10$, $i11\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{\#$, $0$, $1$, $x$, $y$, $\square\}$, $F = \varnothing$.

| δ | # | 0 | 1 | x | y | □ |
|---|---|---|---|---|---|---|
| →s | — | — | — | — | — | (s2, #, R) |
| s2 | — | — | — | — | — | (i1, #, L) |
| i1 | (i2, #, R) | (i1, 0, L) | (i1, 1, L) | — | — | — |
| i2 | (i5, #, R) | (i3, x, R) | (i4, y, R) | — | — | — |
| i3 | (i3, #, R) | (i3, 0, R) | (i3, 1, R) | — | — | (i6, 0, L) |
| i4 | (i4, #, R) | (i4, 0, R) | (i4, 1, R) | — | — | (i6, 1, L) |
| i5 | — | (i5, 0, R) | (i5, 1, R) | — | — | (i7, □, L) |
| i6 | (i6, #, L) | (i6, 0, L) | (i6, 1, L) | (i2, x, R) | (i2, y, R) | — |
| i7 | (i9, #, R) | (i8, 1, L) | (i7, 0, L) | — | — | — |
| i8 | (i10, #, L) | (i8, 0, L) | (i8, 1, L) | — | — | — |
| i9 | — | (i9, 0, R) | — | — | — | (i8, 0, L) |
| i10 | (i11, #, R) | — | — | (i10, 0, L) | (i10, 1, L) | — |
| i11 | (i11, #, R) | (i11, 0, R) | (i11, 1, R) | — | — | (i1, #, L) |


**Simulación.** Es un enumerador: nunca se detiene. Con la cinta vacía, después de 192 pasos la cinta contiene `##0#1#00#01#10#11#000#` (con un límite de 192 pasos, el simulador del software informa *inconcluso*).

![JFLAP después de 192 pasos con Step.](../../evidencias/practica8/jflap/lista7-403-paso-generada.png)

**¿Se detiene con toda entrada?** No. Es un enumerador: escribe en la cinta $\lambda$, 0, 1, 00, 01, 10, 11, 000, $\ldots$ y nunca se detiene; no tiene estados de aceptación.

## Ejercicio 404

**Enunciado.** Analice el comportamiento de la máquina de Turing descrita por las quíntuplas $(q_0, 0, q_0, 0, R)$, $(q_0, 1, q_1, 0, R)$, $(q_0, B, q_2, B, R)$, $(q_1, 0, q_1, 0, R)$, $(q_1, 1, q_0, 1, R)$, $(q_1, B, q_2, B, R)$. ¿Qué realiza esta máquina cuando recibe una cadena binaria como entrada?

Cada quíntupla es $(q, \text{lee}, p, \text{escribe}, \text{mueve})$. La máquina recorre la entrada una vez de izquierda a derecha y siempre se detiene en $q_2$ al llegar al blanco. Los 0 nunca cambian. El estado indica la paridad de los 1 leídos: en $q_0$ (cantidad par) un 1 se cambia por 0 y pasa a $q_1$; en $q_1$ (impar) un 1 se deja igual y vuelve a $q_0$. Por lo tanto **borra (cambia a 0) el primero, el tercero, el quinto… de los unos** y conserva los de posición par entre los unos.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2\}$, $\Sigma = \{0$, $1\}$, $\Gamma = \{0$, $1$, $\square\}$, $F = \{q2\}$.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 0, R) | (q2, □, R) |
| q1 | (q1, 0, R) | (q0, 1, R) | (q2, □, R) |
| *q2 | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `1` | acepta | 2 | `0` | Accept |
| `11` | acepta | 3 | `01` | Accept |
| `101` | acepta | 4 | `001` | Accept |
| `1101` | acepta | 5 | `0100` | Accept |
| `0111` | acepta | 5 | `0010` | Accept |
| `111111` | acepta | 7 | `010101` | Accept |
| `0` | acepta | 2 | `0` | Accept |

En las 2047 entradas de longitud ≤ 10, la cinta final es la esperada.

![Multiple Run de 404 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-404-multiple.png)

**Descripciones instantáneas de `11`** (con entrada válida, 3 pasos):

```text
q0 11 ⊢ 0 q1 1 ⊢ 01 q0 □ ⊢ 01□ q2 □
```

![JFLAP con 11 después de 3 pasos con Step: la máquina se detuvo en q2.](../../evidencias/practica8/jflap/lista7-404-paso-aceptada.png)

**¿Se detiene con toda entrada?** Sí. Recorre la entrada una sola vez de izquierda a derecha y se detiene en $q_2$ al llegar al blanco. En las 2047 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 405

**Enunciado.** Diseñe una máquina de Turing que sume dos enteros representados en notación unaria.

La entrada es $1^m + 1^n$ (los sumandos separados por $+$). **Idea.** Se cambia el $+$ por 1, con lo que hay $m + n + 1$ unos seguidos, y se borra el último 1. Si la entrada no tiene exactamente un $+$, la máquina se detiene en un estado no final (rechaza la entrada mal formada).

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $q3$, $qf\}$, $\Sigma = \{+$, $1\}$, $\Gamma = \{+$, $1$, $\square\}$, $F = \{qf\}$.

| δ | + | 1 | □ |
|---|---|---|---|
| →q0 | (q1, 1, R) | (q0, 1, R) | — |
| q1 | — | (q1, 1, R) | (q2, □, L) |
| q2 | — | (q3, □, L) | — |
| q3 | — | (q3, 1, L) | (qf, □, R) |
| *qf | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| `11+111` | acepta | 14 | `11111` | Accept |
| `+11` | acepta | 8 | `11` | Accept |
| `1+` | acepta | 6 | `1` | Accept |
| `+` | acepta | 4 | vacía | Accept |
| `1+1` | acepta | 8 | `11` | Accept |
| `11+` | acepta | 8 | `11` | Accept |
| `111` | rechaza | 3 | `111` | Reject |
| `1+1+1` | rechaza | 3 | `111+1` | Reject |

En las 1023 entradas de longitud ≤ 9, la cinta final es la esperada y las entradas mal formadas se rechazan.

![Multiple Run de 405 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-405-multiple.png)

**Descripciones instantáneas de `11+111`** (con entrada válida, 14 pasos):

```text
q0 11+111 ⊢ 1 q0 1+111 ⊢ 11 q0 +111 ⊢ 111 q1 111 ⊢ 1111 q1 11 ⊢ 11111 q1 1 ⊢ 111111 q1 □ ⊢
11111 q2 1 ⊢ 1111 q3 1 ⊢ 111 q3 11 ⊢ 11 q3 111 ⊢ 1 q3 1111 ⊢ q3 11111 ⊢ q3 □11111 ⊢ qf 11111
```

![JFLAP con 11+111 después de 14 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-405-paso-aceptada.png)

**Descripciones instantáneas de `111`** (rechazada, 3 pasos; se detiene en q0, que no es de aceptación):

```text
q0 111 ⊢ 1 q0 11 ⊢ 11 q0 1 ⊢ 111 q0 □
```

![JFLAP con 111 después de 3 pasos con Step: se detuvo en q0.](../../evidencias/practica8/jflap/lista7-405-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Recorre la entrada una vez hasta el blanco y retrocede una celda; con una entrada mal formada se detiene en un estado que no es de aceptación. En las 1023 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 406

**Enunciado.** Diseñe una máquina de Turing que permita comprobar si una cadena está conformada por paréntesis balanceados. Por ejemplo, $()((()))$ es válida, pero $(()$ o $())()$ no lo son. a) Escriba una breve explicación de cómo funciona la máquina. b) Escriba la tupla correspondiente.

**a)** $q_0$ avanza hasta el primer “)” sin tachar y lo tacha ($X$); $q_1$ retrocede hasta el “(” sin tachar más cercano y lo tacha: ésa es su pareja. Si $q_1$ llega al blanco, el “)” no tiene pareja y la máquina se detiene sin aceptar. Cuando $q_0$ llega al final, $q_2$ revisa hacia la izquierda que no quede ningún “(” sin tachar; si llega al blanco, acepta.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q2$, $qf\}$, $\Sigma = \{($, $)\}$, $\Gamma = \{($, $)$, $X$, $\square\}$, $F = \{qf\}$.

| δ | ( | ) | X | □ |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, □, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | — |
| q2 | — | — | (q2, X, L) | (qf, □, R) |
| *qf | — | — | — | — |

| Entrada | Software | Pasos | Cinta al final | JFLAP |
|---|---|---:|---|---|
| λ | acepta | 2 | vacía | Accept |
| `()` | acepta | 8 | `XX` | Accept |
| `()()()` | acepta | 20 | `XXXXXX` | Accept |
| `(()())()` | acepta | 34 | `XXXXXXXX` | Accept |
| `()()()()` | acepta | 26 | `XXXXXXXX` | Accept |
| `()((()))` | acepta | 38 | `XXXXXXXX` | Accept |
| `(` | rechaza | 2 | `(` | Reject |
| `(((()(` | rechaza | 9 | `(((XX(` | Reject |
| `(((()((` | rechaza | 10 | `(((XX((` | Reject |
| `)(((()(` | rechaza | 1 | `X(((()(` | Reject |
| `)))))))` | rechaza | 1 | `X))))))` | Reject |
| `(()` | rechaza | 8 | `(XX` | Reject |
| `())()` | rechaza | 7 | `XXX()` | Reject |
| `)(` | rechaza | 1 | `X(` | Reject |

La máquina coincide con la definición del lenguaje en las 8191 entradas de longitud ≤ 12.

![Multiple Run de 406 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-406-multiple.png)

**Descripciones instantáneas de `()`** (aceptada, 8 pasos):

```text
q0 () ⊢ ( q0 ) ⊢ q1 (X ⊢ X q0 X ⊢ XX q0 □ ⊢ X q2 X ⊢ q2 XX ⊢ q2 □XX ⊢ qf XX
```

![JFLAP con () después de 8 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-406-paso-aceptada.png)

**Descripciones instantáneas de `(((()(`** (rechazada, 9 pasos; se detiene en q2, que no es de aceptación):

```text
q0 (((()( ⊢ ( q0 ((()( ⊢ (( q0 (()( ⊢ ((( q0 ()( ⊢ (((( q0 )( ⊢ ((( q1 (X( ⊢ (((X q0 X( ⊢
(((XX q0 ( ⊢ (((XX( q0 □ ⊢ (((XX q2 (
```

![JFLAP con (((()( después de 9 pasos con Step: se detuvo en q2.](../../evidencias/practica8/jflap/lista7-406-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Cada vuelta tacha un «)» y su «(», o se detiene; la revisión final es un solo recorrido. En las 8191 entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje que reconoce no sólo es recursivamente enumerable: es **recursivo**.

## Ejercicio 407

**Enunciado.** Diseñe una máquina de Turing multicinta que permita multiplicar dos números naturales representados en notación unaria. Ilustre su funcionamiento con un ejemplo de entrada válida y otro de entrada mal formada, que la máquina debe rechazar.

**Formato.** La cinta 1 contiene $1^m * 1^n$; el resultado $1^{mn}$ queda en la cinta 2. **Idea.** Por cada 1 del primer factor (que se tacha con $X$ en $q_0$), $q_1$ cruza hasta el $*$ y $q_2$ recorre el segundo factor escribiendo un 1 en la cinta 2 por cada 1 que lee; $q_3$ regresa a la última $X$. Cuando $q_0$ encuentra el $*$, ya se procesó todo el primer factor; $q_5$ comprueba que el resto sólo tenga unos y acepta. Una entrada sin $*$ o con más de uno hace que la máquina se detenga en un estado no final.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $q5$, $q2$, $q3$, $qf\}$, $\Sigma = \{*$, $1\}$, $\Gamma = \{*$, $1$, $X$, $\square\}$, $F = \{qf\}$ y 2 cintas.

| Estado | Lee (cinta 1, cinta 2) | Destino | Escribe | Mueve |
|---|---|---|---|---|
| q0 | (1, □) | q1 | (X, □) | (R, S) |
| q0 | (*, □) | q5 | (*, □) | (R, S) |
| q1 | (1, □) | q1 | (1, □) | (R, S) |
| q1 | (*, □) | q2 | (*, □) | (R, S) |
| q2 | (1, □) | q2 | (1, 1) | (R, R) |
| q2 | (□, □) | q3 | (□, □) | (L, S) |
| q3 | (1, □) | q3 | (1, □) | (L, S) |
| q3 | (*, □) | q3 | (*, □) | (L, S) |
| q3 | (X, □) | q0 | (X, □) | (R, S) |
| q5 | (1, □) | q5 | (1, □) | (R, S) |
| q5 | (□, □) | qf | (□, □) | (S, S) |

Una celda que no aparece significa que la máquina se detiene.

Usa el movimiento S de JFLAP (la cabeza no se mueve) en las transiciones `q0, 1|B > q1, X|B, R|S`, `q0, *|B > q5, *|B, R|S`, `q1, 1|B > q1, 1|B, R|S`, `q1, *|B > q2, *|B, R|S`, `q2, B|B > q3, B|B, L|S`, `q3, 1|B > q3, 1|B, L|S`, `q3, *|B > q3, *|B, L|S`, `q3, X|B > q0, X|B, R|S`, `q5, 1|B > q5, 1|B, R|S`, `q5, B|B > qf, B|B, S|S`. En las máquinas de varias cintas, Hopcroft et al. (2007, §8.5.1) permiten que cada cabeza se mueva a la izquierda, a la derecha o se quede en su lugar, así que el movimiento S es parte del modelo. Donde una cabeza se mueve y otra se queda, no se puede sustituir con L y R transición por transición: en cada paso se mueven todas las cabezas, de modo que después de $k$ pasos el desplazamiento de cada una tiene la paridad de $k$, y esa transición produce desplazamientos de paridad distinta. Para eliminar S habría que cambiar la representación (por ejemplo, simular las cintas en una sola, Hopcroft et al., 2007, teorema 8.9).

| Entrada | Software | Pasos | Cinta 2 al final | JFLAP |
|---|---|---:|---|---|
| `11*111` | acepta | 29 | `111111` | — |
| `*11` | acepta | 4 | vacía | — |
| `111*1` | acepta | 30 | `111` | — |
| `1*1` | acepta | 10 | `1` | — |
| `111*11` | acepta | 37 | `111111` | — |
| `11` | rechaza | 2 | vacía | — |
| `1*1*1` | rechaza | 3 | `1` | — |
| `**` | rechaza | 1 | vacía | — |

En las 255 entradas de longitud ≤ 7, la cinta final es la esperada y las entradas mal formadas se rechazan.

Con esta máquina de dos cintas, *Multiple Run* de JFLAP no termina; las corridas se muestran con *Step*.

**Descripciones instantáneas de `11*111`** (con entrada válida, 29 pasos):

| Paso | Estado | Cinta 1 | Cinta 2 |
|---:|---|---|---|
| 0 | q0 | `11*111` | `□` |
| 1 | q1 | `X  1*111` | `□` |
| 2 | q1 | `X1  *111` | `□` |
| 3 | q2 | `X1*  111` | `□` |
| 4 | q2 | `X1*1  11` | `1  □` |
| 5 | q2 | `X1*11  1` | `11  □` |
| 6 | q2 | `X1*111  □` | `111  □` |
| 7 | q3 | `X1*11  1` | `111  □` |
| 8 | q3 | `X1*1  11` | `111  □` |
| 9 | q3 | `X1*  111` | `111  □` |
| 10 | q3 | `X1  *111` | `111  □` |
| 11 | q3 | `X  1*111` | `111  □` |
| 12 | q3 | `X1*111` | `111  □` |
| 13 | q0 | `X  1*111` | `111  □` |
| 14 | q1 | `XX  *111` | `111  □` |
| 15 | q2 | `XX*  111` | `111  □` |
| 16 | q2 | `XX*1  11` | `1111  □` |
| 17 | q2 | `XX*11  1` | `11111  □` |
| 18 | q2 | `XX*111  □` | `111111  □` |
| 19 | q3 | `XX*11  1` | `111111  □` |
| 20 | q3 | `XX*1  11` | `111111  □` |
| 21 | q3 | `XX*  111` | `111111  □` |
| 22 | q3 | `XX  *111` | `111111  □` |
| 23 | q3 | `X  X*111` | `111111  □` |
| 24 | q0 | `XX  *111` | `111111  □` |
| 25 | q5 | `XX*  111` | `111111  □` |
| 26 | q5 | `XX*1  11` | `111111  □` |
| 27 | q5 | `XX*11  1` | `111111  □` |
| 28 | q5 | `XX*111  □` | `111111  □` |
| 29 | qf | `XX*111  □` | `111111  □` |

(En cada cinta, la cabeza está sobre el primer símbolo después del espacio donde iba el estado.)

![JFLAP con 11*111 después de 29 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-407-paso-aceptada.png)

**Descripciones instantáneas de `1*1*1`** (rechazada, 3 pasos; se detiene en q2, que no es de aceptación):

| Paso | Estado | Cinta 1 | Cinta 2 |
|---:|---|---|---|
| 0 | q0 | `1*1*1` | `□` |
| 1 | q1 | `X  *1*1` | `□` |
| 2 | q2 | `X*  1*1` | `□` |
| 3 | q2 | `X*1  *1` | `1  □` |

(En cada cinta, la cabeza está sobre el primer símbolo después del espacio donde iba el estado.)

![JFLAP con 1*1*1 después de 3 pasos con Step: se detuvo en q2.](../../evidencias/practica8/jflap/lista7-407-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Por cada 1 del primer factor recorre una vez el segundo; con una entrada mal formada se detiene en un estado que no es de aceptación. En las 255 entradas probadas se detuvo siempre: calcula una función total.

## Ejercicio 408

**Enunciado.** Diseñe una máquina de Turing multicinta que acepte el lenguaje $\{a^iba^i \mid i \ge 0\}$. Describa su funcionamiento y represente el diseño mediante un diagrama de estados. Ilustre su funcionamiento con una cadena aceptada y otra rechazada.

**Idea.** En $q_0$ cada $a$ de la cinta 1 se copia en la cinta 2 (las dos cabezas avanzan). Al leer la $b$, la cabeza de la cinta 2 regresa una posición ($q_1$). En $q_1$, por cada $a$ de la cinta 1 la cabeza de la cinta 2 retrocede sobre una $a$ copiada. Se acepta si las dos cintas llegan al blanco al mismo tiempo: hubo tantas $a$ después de la $b$ como antes.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0$, $q1$, $qf\}$, $\Sigma = \{a$, $b\}$, $\Gamma = \{a$, $b$, $\square\}$, $F = \{qf\}$ y 2 cintas.

| Estado | Lee (cinta 1, cinta 2) | Destino | Escribe | Mueve |
|---|---|---|---|---|
| q0 | (a, □) | q0 | (a, a) | (R, R) |
| q0 | (b, □) | q1 | (b, □) | (R, L) |
| q1 | (a, a) | q1 | (a, a) | (R, L) |
| q1 | (□, □) | qf | (□, □) | (S, S) |

Una celda que no aparece significa que la máquina se detiene.

Usa el movimiento S de JFLAP (la cabeza no se mueve) en la transición `q1, B|B > qf, B|B, S|S`. En las máquinas de varias cintas, Hopcroft et al. (2007, §8.5.1) permiten que cada cabeza se mueva a la izquierda, a la derecha o se quede en su lugar, así que el movimiento S es parte del modelo. Aquí todas las cabezas se quedan en su lugar, así que con sólo L y R basta un estado auxiliar: la transición mueve todas las cabezas a la derecha y el estado auxiliar, con cualquier símbolo, las regresa a la izquierda sin cambiar las cintas.

| Entrada | Software | Pasos | Cinta 2 al final | JFLAP |
|---|---|---:|---|---|
| `b` | acepta | 2 | vacía | Accept |
| `aba` | acepta | 4 | `a` | Accept |
| `aabaa` | acepta | 6 | `aa` | Accept |
| `aaabaaa` | acepta | 8 | `aaa` | Accept |
| `aaaabaaaa` | acepta | 10 | `aaaa` | Accept |
| λ | rechaza | 0 | vacía | Reject |
| `a` | rechaza | 1 | `a` | Reject |
| `abbaaa` | rechaza | 2 | `a` | Reject |
| `ababbaa` | rechaza | 3 | `a` | Reject |
| `bbbbbbb` | rechaza | 1 | vacía | Reject |
| `abaa` | rechaza | 3 | `a` | Reject |
| `aabab` | rechaza | 4 | `aa` | Reject |

La máquina coincide con la definición del lenguaje en las 4095 entradas de longitud ≤ 11.

![Multiple Run de 408 en JFLAP con las mismas entradas.](../../evidencias/practica8/jflap/lista7-408-multiple.png)

**Descripciones instantáneas de `aba`** (aceptada, 4 pasos):

| Paso | Estado | Cinta 1 | Cinta 2 |
|---:|---|---|---|
| 0 | q0 | `aba` | `□` |
| 1 | q0 | `a  ba` | `a  □` |
| 2 | q1 | `ab  a` | `a` |
| 3 | q1 | `aba  □` | `□a` |
| 4 | qf | `aba  □` | `□a` |

(En cada cinta, la cabeza está sobre el primer símbolo después del espacio donde iba el estado.)

![JFLAP con aba después de 4 pasos con Step: la máquina se detuvo en qf.](../../evidencias/practica8/jflap/lista7-408-paso-aceptada.png)

**Descripciones instantáneas de `aabab`** (rechazada, 4 pasos; se detiene en q1, que no es de aceptación):

| Paso | Estado | Cinta 1 | Cinta 2 |
|---:|---|---|---|
| 0 | q0 | `aabab` | `□` |
| 1 | q0 | `a  abab` | `a  □` |
| 2 | q0 | `aa  bab` | `aa  □` |
| 3 | q1 | `aab  ab` | `a  a` |
| 4 | q1 | `aaba  b` | `aa` |

(En cada cinta, la cabeza está sobre el primer símbolo después del espacio donde iba el estado.)

![JFLAP con aabab después de 4 pasos con Step: se detuvo en q1.](../../evidencias/practica8/jflap/lista7-408-paso-rechazada.png)

**¿Se detiene con toda entrada?** Sí. Las dos cabezas avanzan en cada paso sobre la cinta 1, así que hace a lo más $|w| + 1$ pasos. En las 4095 entradas probadas se detuvo siempre. Como se detiene con toda entrada, el lenguaje que reconoce no sólo es recursivamente enumerable: es **recursivo**.

## Reproducir

```bash
python3 herramientas/p8_turing.py              # verifica y reescribe este documento
python3 herramientas/p8_turing.py --capturar   # además vuelve a correr JFLAP
```
