# Ejercicio 2 (ampliación). Las Listas 7 y 8 en la MTU corregida

Todas las máquinas de una cinta de la Lista 7 (393 a 406) y la de la Lista 8 (409) se codificaron con el esquema de codificación del Ejercicio 2 y se corrieron en la MTU corregida, con el software y con JFLAP 7.1. En cada corrida se compara la MTU con la máquina M corrida directamente: el veredicto y el contenido final de la cinta de M (la cinta 2 de la MTU, decodificada).

- **Decisores** (393, 394, 395, 405 y 406): tres entradas que M acepta y tres que no acepta.
- **Máquinas de cálculo** (396 a 401, 404 y 409): aceptan **todas** las entradas válidas. Se comprobó con todas las palabras de longitud ≤ 5: ninguna se rechaza, así que no existen tres rechazos. Se usan seis entradas aceptadas y, en cada una, se comprueba que la cinta final sea el resultado esperado, calculado a partir del enunciado y no de la máquina.
- **Generadores** (402 y 403): empiezan con la cinta vacía y nunca se detienen, así que no aceptan ni rechazan. Se compara la cinta de M con la de la MTU después de N pasos de M, en tres valores de N.
- **Multicinta** (407 y 408): la MTU sólo simula máquinas de una cinta. La sección final explica por qué quedan fuera y cómo se convertirían a una cinta.

Convenciones del esquema: $q_1$ es el estado inicial y $q_2$ el de aceptación (los estados finales de M se funden en $q_2$); los símbolos son $X_1, X_2, \ldots$ con el blanco $X_3$ = `000`; L = `0`, R = `00` y S = `000`. Las reglas que salen de un estado de aceptación no se codifican, porque M se detiene al entrar en él.

**Colores de cada regla.** $\color{blue}{\textsf{estado de origen}}$, $\color{red}{\textsf{símbolo leído}}$, $\color{teal}{\textsf{símbolo escrito}}$, $\color{purple}{\textsf{estado destino}}$, $\color{orange}{\textsf{movimiento}}$; en gris, los 1 que separan los campos.

## Resumen

| Lista | Máquina | Tipo | Estados | Reglas | Longitud de ⟨M⟩ | Corridas | MTU = M |
|---|------------|-----|---:|---:|----:|---:|----|
| 7 | 393. Mismo número de 0 y de 1 | decisor | 5 | 14 | 279 | 6 | 6 de 6 |
| 7 | 394. $n$ ceros y $n + 1$ unos | decisor | 6 | 16 | 332 | 6 | 6 de 6 |
| 7 | 395. $a^nb^nc^n$ | decisor | 6 | 17 | 420 | 6 | 6 de 6 |
| 7 | 396. Sumar 100 (4) a un número binario | cálculo | 6 | 15 | 281 | 6 | 6 de 6 |
| 7 | 397. Sumar 11 (3) a un número binario | cálculo | 7 | 17 | 338 | 6 | 6 de 6 |
| 7 | 398. $w$ seguida de $w$ al revés | cálculo | 7 | 28 | 680 | 6 | 6 de 6 |
| 7 | 399. De unario a binario | cálculo | 10 | 22 | 571 | 6 | 6 de 6 |
| 7 | 400. Invertir una cadena | cálculo | 7 | 28 | 683 | 6 | 6 de 6 |
| 7 | 401. Residuo de $n$ entre 3 | cálculo | 5 | 7 | 125 | 6 | 6 de 6 |
| 7 | 402. Generador de $a^{2i}$ | generador | 14 | 28 | 829 | 3 | 3 de 3 |
| 7 | 403. Generador de $\{0, 1\}^*$ en orden | generador | 13 | 39 | 1176 | 3 | 3 de 3 |
| 7 | 404. Quíntuplas del ejercicio 404 | cálculo | 3 | 6 | 93 | 6 | 6 de 6 |
| 7 | 405. Suma en unario | decisor | 5 | 7 | 121 | 6 | 6 de 6 |
| 7 | 406. Paréntesis balanceados | decisor | 4 | 8 | 144 | 6 | 6 de 6 |
| 8 | 409. Duplicar cada carácter | cálculo | 10 | 34 | 905 | 6 | 6 de 6 |

En las 84 corridas la MTU coincide con M. La MTU dio en total 1 339 227 pasos.


## Lista 7, ejercicio 393. Mismo número de 0 y de 1

**Idea.** En cada pasada se tacha (con $X$) el primer símbolo sin tachar y, más a la derecha, un símbolo del otro tipo; después se regresa al inicio. Si al buscar la pareja se llega al blanco, sobran símbolos de un tipo y la máquina se detiene en $q_1$ o $q_2$ (no finales): rechaza. Si en $q_0$ ya no queda nada sin tachar, acepta. $q_1$ busca un 1 (se tachó un 0), $q_2$ busca un 0 y $q_3$ regresa al inicio.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, qf, q3\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, X, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-393.jff`.

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| →q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qf, □, S) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| *qf | — | — | — | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | | X | X4 | `0000` |
| q3 | q5 | `00000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q1, X, R) | δ(q1, X1) = (q3, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q2, X, R) | δ(q1, X2) = (q4, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, X) = (q0, X, R) | δ(q1, X4) = (q1, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q0, □) = (qf, □, S) | δ(q1, X3) = (q2, X3, S) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, 0) = (q1, 0, R) | δ(q3, X1) = (q3, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, X) = (q1, X, R) | δ(q3, X4) = (q3, X4, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q1, 1) = (q3, X, L) | δ(q3, X2) = (q5, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, 1) = (q2, 1, R) | δ(q4, X2) = (q4, X2, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q2, X) = (q2, X, R) | δ(q4, X4) = (q4, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q2, 0) = (q3, X, L) | δ(q4, X1) = (q5, X4, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q3, 0) = (q3, 0, L) | δ(q5, X1) = (q5, X1, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q3, 1) = (q3, 1, L) | δ(q5, X2) = (q5, X2, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q3, X) = (q3, X, L) | δ(q5, X4) = (q5, X4, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q3, □) = (q0, □, R) | δ(q5, X3) = (q1, X3, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 279 símbolos: las 14 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{010100001000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{01001000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0100001000010100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{01}}$ |
| $\color[HTML]{9467BD}{\texttt{00010001001000}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00010101000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00010000100001000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\texttt{01001000010000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000010010010000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00001000010000100}}$ |
| $\color[HTML]{6B8E23}{\texttt{00100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000101000010000010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{00000101010000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000001001}}$ |
| $\color[HTML]{455A64}{\texttt{0010000010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{00000100001000010000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000001000100010100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `01` | `1110100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 7 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 3 428 | `XX` |
| `1100` | `111001001010` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 19 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 10 753 | `XXXX` |
| `0110` | `111010010010` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 17 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 8 984 | `XXXX` |
| `0` | `1110` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 1 | $\color{red}{\textsf{no acepta}}$ en C6, 1 103 | `X` |
| `011` | `1110100100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 7 | $\color{red}{\textsf{no acepta}}$ en C6, 3 885 | `XXX` |
| `11010` | `111001001010010` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 21 | $\color{red}{\textsf{no acepta}}$ en C6, 13 056 | `XXXXX` |

![M (393) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-393-multiple.png)

![La MTU corregida con `01` (acepta): JFLAP después de 3 428 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`XX`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-393-mtu-aceptada.png)

![La MTU corregida con `0` (no acepta): JFLAP después de 1 103 pasos con Step; termina en C6. Cinta 2: la cinta de M (`X`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-393-mtu-rechazada.png)


## Lista 7, ejercicio 394. $n$ ceros y $n + 1$ unos

**Idea.** Se reduce a 393: el estado $q_a$ busca el primer 1 y lo tacha (si no hay ningún 1, se detiene en el blanco y rechaza); después regresa al inicio y la máquina de 393 comprueba que lo que queda tiene tantos 0 como 1.

$M = (Q, \Sigma, \Gamma, \delta, qa, \square, F)$ con $Q = \{qa, q3, q0, q1, q2, qf\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, X, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-394.jff`.

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| →qa | (qa, 0, R) | (q3, X, L) | — | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |
| q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qf, □, S) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| *qf | — | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| qa | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q3 | q3 | `000` | | □ | X3 | `000` |
| q0 | q4 | `0000` | | X | X4 | `0000` |
| q1 | q5 | `00000` | |  | |  |
| q2 | q6 | `000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(qa, 0) = (qa, 0, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(qa, 1) = (q3, X, L) | δ(q1, X2) = (q3, X4, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, 0) = (q1, X, R) | δ(q4, X1) = (q5, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q0, 1) = (q2, X, R) | δ(q4, X2) = (q6, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q0, X) = (q0, X, R) | δ(q4, X4) = (q4, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q0, □) = (qf, □, S) | δ(q4, X3) = (q2, X3, S) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q1, 0) = (q1, 0, R) | δ(q5, X1) = (q5, X1, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q1, X) = (q1, X, R) | δ(q5, X4) = (q5, X4, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q1, 1) = (q3, X, L) | δ(q5, X2) = (q3, X4, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q2, 1) = (q2, 1, R) | δ(q6, X2) = (q6, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q2, X) = (q2, X, R) | δ(q6, X4) = (q6, X4, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q2, 0) = (q3, X, L) | δ(q6, X1) = (q3, X4, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q3, 0) = (q3, 0, L) | δ(q3, X1) = (q3, X1, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q3, 1) = (q3, 1, L) | δ(q3, X2) = (q3, X2, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q3, X) = (q3, X, L) | δ(q3, X4) = (q3, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q3, □) = (q0, □, R) | δ(q3, X3) = (q4, X3, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 332 símbolos: las 16 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010000100010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00001010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00001}}$ |
| $\color[HTML]{9467BD}{\texttt{00100001000000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000100001000010000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{0000100010001}}$ |
| $\color[HTML]{8C564B}{\texttt{001000}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000001010100000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000001000010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\texttt{00010010000100010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000001001001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000001000010}}$ |
| $\color[HTML]{B8860B}{\texttt{0001000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0000001010000100010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0001010100010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00010}}$ |
| $\color[HTML]{D62728}{\texttt{0100100010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0001000010000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001000100010000100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `1` | `11100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 2 460 | `X` |
| `011` | `1110100100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 14 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 8 420 | `XXX` |
| `10101` | `111001010010100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 24 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 15 698 | `XXXXX` |
| `1101` | `1110010010100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 12 | $\color{red}{\textsf{no acepta}}$ en C6, 8 248 | `XXXX` |
| `01` | `1110100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 6 | $\color{red}{\textsf{no acepta}}$ en C6, 3 869 | `XX` |
| `0011` | `111010100100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 18 | $\color{red}{\textsf{no acepta}}$ en C6, 11 456 | `XXXX` |

![M (394) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-394-multiple.png)

![La MTU corregida con `1` (acepta): JFLAP después de 2 460 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`X`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-394-mtu-aceptada.png)

![La MTU corregida con `01` (no acepta): JFLAP después de 3 869 pasos con Step; termina en C6. Cinta 2: la cinta de M (`XX`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-394-mtu-rechazada.png)


## Lista 7, ejercicio 395. $a^nb^nc^n$

**Idea.** En cada pasada se tacha la primera $a$ ($X$), la primera $b$ ($Y$) y la primera $c$ ($Z$), y se regresa a la última $X$. Cuando en $q_0$ aparece una $Y$, ya no quedan $a$: $q_4$ comprueba que a la derecha sólo hay $Y$ y $Z$ (no sobran $b$ ni $c$). El orden $a\ldots b\ldots c$ se garantiza porque $q_1$ sólo cruza $a$ y $Y$, y $q_2$ sólo $b$ y $Z$. $\lambda$ se acepta ($n = 0$).

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q4, qf, q2, q3\}$, $\Sigma = \{a, b, c\}$, $\Gamma = \{X, Y, Z, a, b, c, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-395.jff`.

| δ | X | Y | Z | a | b | c | □ |
|---|---|---|---|---|---|---|---|
| →q0 | — | (q4, Y, R) | — | (q1, X, R) | — | — | (qf, □, S) |
| q1 | — | (q1, Y, R) | — | (q1, a, R) | (q2, Y, R) | — | — |
| q4 | — | (q4, Y, R) | (q4, Z, R) | — | — | — | (qf, □, S) |
| *qf | — | — | — | — | — | — | — |
| q2 | — | — | (q2, Z, R) | — | (q2, b, R) | (q3, Z, L) | — |
| q3 | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | (q3, a, L) | (q3, b, L) | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | a | X1 | `0` |
| qf | q2 | `00` | | b | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q4 | q4 | `0000` | | c | X4 | `0000` |
| q2 | q5 | `00000` | | X | X5 | `00000` |
| q3 | q6 | `000000` | | Y | X6 | `000000` |
|  | |  | | Z | X7 | `0000000` |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, a) = (q1, X, R) | δ(q1, X1) = (q3, X5, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, Y) = (q4, Y, R) | δ(q1, X6) = (q4, X6, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (qf, □, S) | δ(q1, X3) = (q2, X3, S) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, a) = (q1, a, R) | δ(q3, X1) = (q3, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, Y) = (q1, Y, R) | δ(q3, X6) = (q3, X6, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, b) = (q2, Y, R) | δ(q3, X2) = (q5, X6, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q2, b) = (q2, b, R) | δ(q5, X2) = (q5, X2, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, Z) = (q2, Z, R) | δ(q5, X7) = (q5, X7, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q2, c) = (q3, Z, L) | δ(q5, X4) = (q6, X7, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q3, a) = (q3, a, L) | δ(q6, X1) = (q6, X1, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q3, b) = (q3, b, L) | δ(q6, X2) = (q6, X2, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q3, Y) = (q3, Y, L) | δ(q6, X6) = (q6, X6, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q3, Z) = (q3, Z, L) | δ(q6, X7) = (q6, X7, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q3, X) = (q0, X, R) | δ(q6, X5) = (q1, X5, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q4, Y) = (q4, Y, R) | δ(q4, X6) = (q4, X6, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q4, Z) = (q4, Z, R) | δ(q4, X7) = (q4, X7, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(q4, □) = (qf, □, S) | δ(q4, X3) = (q2, X3, S) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |

⟨M⟩ tiene 420 símbolos: las 17 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101000001000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{01000000100000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0100010001001}}$ |
| $\color[HTML]{2CA02C}{\texttt{000}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00010101000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{000100000010000001000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000100100}}$ |
| $\color[HTML]{8C564B}{\texttt{0000100000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000100100100000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{0000010000000100000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{00100000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000001000010000000100000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{00000010101000}}$ |
| $\color[HTML]{1A237E}{\texttt{00010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000000100100100000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{00000010000001000000100000}}$ |
| $\color[HTML]{455A64}{\texttt{010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000001000000010000000100000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000000100000100000}}$ |
| $\color[HTML]{D62728}{\texttt{10100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00001000000100000010000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{000010000000100000001}}$ |
| $\color[HTML]{9467BD}{\texttt{0000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000100010001001000}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 1 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 034 | vacía |
| `abc` | `111010010000` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 8 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 6 570 | `XYZ` |
| `aabbcc` | `1110101001001000010000` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 23 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 18 878 | `XXYYZZ` |
| `aabbc` | `11101010010010000` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 13 | $\color{red}{\textsf{no acepta}}$ en C6, 8 959 | `XXYYZ` |
| `abcabc` | `1110100100001010010000` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 7 | $\color{red}{\textsf{no acepta}}$ en C6, 6 291 | `XYZabc` |
| `acb` | `111010000100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 1 | $\color{red}{\textsf{no acepta}}$ en C6, 1 617 | `Xcb` |

![M (395) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-395-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 1 034 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-395-mtu-aceptada.png)

![La MTU corregida con `acb` (no acepta): JFLAP después de 1 617 pasos con Step; termina en C6. Cinta 2: la cinta de M (`Xcb`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-395-mtu-rechazada.png)


## Lista 7, ejercicio 396. Sumar 100 (4) a un número binario

**Idea.** Sumar $100_2$ es sumar 1 a partir del tercer bit menos significativo. $q_0$ va al final de la entrada; $q_1$ y $q_2$ saltan los dos últimos bits (si el número tiene menos de tres bits, escriben 0 en los blancos); $q_3$ suma 1 con acarreo: cada 1 se vuelve 0 y sigue a la izquierda, el primer 0 (o blanco) se vuelve 1. $q_4$ regresa al inicio para dejar la cabeza sobre el resultado.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, q3, q4, qf\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-396.jff`.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, □, L) |
| q1 | (q2, 0, L) | (q2, 1, L) | (q2, 0, L) |
| q2 | (q3, 0, L) | (q3, 1, L) | (q3, 0, L) |
| q3 | (q4, 1, L) | (q3, 0, L) | (q4, 1, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (qf, □, R) |
| *qf | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | |  | |  |
| q3 | q5 | `00000` | |  | |  |
| q4 | q6 | `000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q0, 1, R) | δ(q1, X2) = (q1, X2, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (q1, □, L) | δ(q1, X3) = (q3, X3, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, 0) = (q2, 0, L) | δ(q3, X1) = (q4, X1, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, 1) = (q2, 1, L) | δ(q3, X2) = (q4, X2, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, □) = (q2, 0, L) | δ(q3, X3) = (q4, X1, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q2, 0) = (q3, 0, L) | δ(q4, X1) = (q5, X1, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, 1) = (q3, 1, L) | δ(q4, X2) = (q5, X2, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q2, □) = (q3, 0, L) | δ(q4, X3) = (q5, X1, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q3, 1) = (q3, 0, L) | δ(q5, X2) = (q5, X1, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q3, 0) = (q4, 1, L) | δ(q5, X1) = (q6, X2, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q3, □) = (q4, 1, L) | δ(q5, X3) = (q6, X2, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q4, 0) = (q4, 0, L) | δ(q6, X1) = (q6, X1, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q4, 1) = (q4, 1, L) | δ(q6, X2) = (q6, X2, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q4, □) = (qf, □, R) | δ(q6, X3) = (q2, X3, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 281 símbolos: las 15 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010010100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010001000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001010100001}}$ |
| $\color[HTML]{9467BD}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0001001001000010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{0001000101000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0000101010000010}}\color{gray}{\texttt{1}}$ |
| $\color{gray}{\texttt{1}}\color[HTML]{0E8C8C}{\texttt{000010010010000010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000010001010000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000001001010000}}$ |
| $\color[HTML]{1A237E}{\texttt{010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000010100100000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000001000100100000010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000001}}$ |
| $\color[HTML]{1F77B4}{\texttt{010100000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000000100100100000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0000001000100010010}}$ |
| $\color[HTML]{2CA02C}{\texttt{0}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `0` | `1110` | $\color{teal}{\textsf{acepta}}$ (`100`) | $\color{teal}{\textsf{acepta}}$, 6 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 3 032 | `100` |
| `1` | `11100` | $\color{teal}{\textsf{acepta}}$ (`101`) | $\color{teal}{\textsf{acepta}}$, 6 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 3 157 | `101` |
| `11` | `11100100` | $\color{teal}{\textsf{acepta}}$ (`111`) | $\color{teal}{\textsf{acepta}}$, 7 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 3 265 | `111` |
| `101` | `1110010100` | $\color{teal}{\textsf{acepta}}$ (`1001`) | $\color{teal}{\textsf{acepta}}$, 9 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 3 896 | `1001` |
| `111` | `11100100100` | $\color{teal}{\textsf{acepta}}$ (`1011`) | $\color{teal}{\textsf{acepta}}$, 9 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 4 042 | `1011` |
| `1011` | `1110010100100` | $\color{teal}{\textsf{acepta}}$ (`1111`) | $\color{teal}{\textsf{acepta}}$, 10 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 4 396 | `1111` |

![M (396) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-396-multiple.png)

![La MTU corregida con `0` (acepta): JFLAP después de 3 032 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`100`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-396-mtu-aceptada.png)

![La MTU corregida con `1` (acepta): JFLAP después de 3 157 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`101`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-396-mtu-aceptada2.png)


## Lista 7, ejercicio 397. Sumar 11 (3) a un número binario

**Idea.** $n + 3 = (n + 1) + 2$. Primero se suma 1 en el bit menos significativo ($q_1$, con acarreo); luego se regresa al final ($q_2$), se salta el último bit ($q_3$) y se suma 1 en el segundo bit ($q_4$), que equivale a sumar 2. $q_5$ regresa al inicio.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, q3, q4, q5, qf\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-397.jff`.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | (q1, □, L) |
| q1 | (q2, 1, R) | (q1, 0, L) | (q2, 1, R) |
| q2 | (q2, 0, R) | (q2, 1, R) | (q3, □, L) |
| q3 | (q4, 0, L) | (q4, 1, L) | — |
| q4 | (q5, 1, L) | (q4, 0, L) | (q5, 1, L) |
| q5 | (q5, 0, L) | (q5, 1, L) | (qf, □, R) |
| *qf | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | |  | |  |
| q3 | q5 | `00000` | |  | |  |
| q4 | q6 | `000000` | |  | |  |
| q5 | q7 | `0000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q0, 1, R) | δ(q1, X2) = (q1, X2, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (q1, □, L) | δ(q1, X3) = (q3, X3, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, 1) = (q1, 0, L) | δ(q3, X2) = (q3, X1, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, 0) = (q2, 1, R) | δ(q3, X1) = (q4, X2, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, □) = (q2, 1, R) | δ(q3, X3) = (q4, X2, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q2, 0) = (q2, 0, R) | δ(q4, X1) = (q4, X1, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, 1) = (q2, 1, R) | δ(q4, X2) = (q4, X2, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q2, □) = (q3, □, L) | δ(q4, X3) = (q5, X3, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q3, 0) = (q4, 0, L) | δ(q5, X1) = (q6, X1, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q3, 1) = (q4, 1, L) | δ(q5, X2) = (q6, X2, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q4, 1) = (q4, 0, L) | δ(q6, X2) = (q6, X1, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q4, 0) = (q5, 1, L) | δ(q6, X1) = (q7, X2, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q4, □) = (q5, 1, L) | δ(q6, X3) = (q7, X2, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q5, 0) = (q5, 0, L) | δ(q7, X1) = (q7, X1, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q5, 1) = (q5, 1, L) | δ(q7, X2) = (q7, X2, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(q5, □) = (qf, □, R) | δ(q7, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 338 símbolos: las 17 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010010100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010001000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001001010001}}$ |
| $\color[HTML]{9467BD}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0001010010000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000100010010000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000010101000010}}$ |
| $\color[HTML]{C2188B}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000010010010000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00001000100010000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{00000101010}}$ |
| $\color[HTML]{1A237E}{\texttt{0000010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{00000100100100000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{00000010010100000010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{000}}$ |
| $\color[HTML]{1F77B4}{\texttt{000101001000000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00000010001001000000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00000001010}}$ |
| $\color[HTML]{2CA02C}{\texttt{1000000010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000001001001000000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000000100010001001}}$ |
| $\color[HTML]{E67E00}{\texttt{00}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `0` | `1110` | $\color{teal}{\textsf{acepta}}$ (`11`) | $\color{teal}{\textsf{acepta}}$, 7 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 4 087 | `11` |
| `1` | `11100` | $\color{teal}{\textsf{acepta}}$ (`100`) | $\color{teal}{\textsf{acepta}}$, 10 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 5 431 | `100` |
| `10` | `1110010` | $\color{teal}{\textsf{acepta}}$ (`101`) | $\color{teal}{\textsf{acepta}}$, 9 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 4 961 | `101` |
| `101` | `1110010100` | $\color{teal}{\textsf{acepta}}$ (`1000`) | $\color{teal}{\textsf{acepta}}$, 13 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 6 419 | `1000` |
| `111` | `11100100100` | $\color{teal}{\textsf{acepta}}$ (`1010`) | $\color{teal}{\textsf{acepta}}$, 17 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 8 231 | `1010` |
| `1011` | `1110010100100` | $\color{teal}{\textsf{acepta}}$ (`1110`) | $\color{teal}{\textsf{acepta}}$, 16 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 7 829 | `1110` |

![M (397) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-397-multiple.png)

![La MTU corregida con `0` (acepta): JFLAP después de 4 087 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`11`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-397-mtu-aceptada.png)

![La MTU corregida con `10` (acepta): JFLAP después de 4 961 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`101`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-397-mtu-aceptada2.png)


## Lista 7, ejercicio 398. $w$ seguida de $w$ al revés

**Idea.** Se copian los símbolos de $w$ de derecha a izquierda al final de la cinta: en cada vuelta, $q_1$ busca hacia la izquierda el último símbolo sin marcar de $w$, lo marca ($0 \to A$, $1 \to C$) y $q_2$ o $q_3$ lo escriben al final con una marca distinta ($x$ por 0, $y$ por 1). Como se toman de derecha a izquierda, lo copiado es $w'$. Cuando $q_1$ llega al blanco izquierdo ya no quedan símbolos sin marcar y $q_5$ cambia las marcas por los dígitos originales.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, q3, q5, q6, qf\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, A, C, x, y, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-398.jff`.

| δ | 0 | 1 | A | C | x | y | □ |
|---|---|---|---|---|---|---|---|
| →q0 | (q0, 0, R) | (q0, 1, R) | — | — | — | — | (q1, □, L) |
| q1 | (q2, A, R) | (q3, C, R) | (q1, A, L) | (q1, C, L) | (q1, x, L) | (q1, y, L) | (q5, □, R) |
| q2 | — | — | (q2, A, R) | (q2, C, R) | (q2, x, R) | (q2, y, R) | (q1, x, L) |
| q3 | — | — | (q3, A, R) | (q3, C, R) | (q3, x, R) | (q3, y, R) | (q1, y, L) |
| q5 | — | — | (q5, 0, R) | (q5, 1, R) | (q5, 0, R) | (q5, 1, R) | (q6, □, L) |
| q6 | (q6, 0, L) | (q6, 1, L) | — | — | — | — | (qf, □, R) |
| *qf | — | — | — | — | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | | A | X4 | `0000` |
| q3 | q5 | `00000` | | C | X5 | `00000` |
| q5 | q6 | `000000` | | x | X6 | `000000` |
| q6 | q7 | `0000000` | | y | X7 | `0000000` |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q0, 1, R) | δ(q1, X2) = (q1, X2, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (q1, □, L) | δ(q1, X3) = (q3, X3, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, A) = (q1, A, L) | δ(q3, X4) = (q3, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, C) = (q1, C, L) | δ(q3, X5) = (q3, X5, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, x) = (q1, x, L) | δ(q3, X6) = (q3, X6, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q1, y) = (q1, y, L) | δ(q3, X7) = (q3, X7, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q1, 0) = (q2, A, R) | δ(q3, X1) = (q4, X4, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q1, 1) = (q3, C, R) | δ(q3, X2) = (q5, X5, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q1, □) = (q5, □, R) | δ(q3, X3) = (q6, X3, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q2, A) = (q2, A, R) | δ(q4, X4) = (q4, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q2, C) = (q2, C, R) | δ(q4, X5) = (q4, X5, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q2, x) = (q2, x, R) | δ(q4, X6) = (q4, X6, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q2, y) = (q2, y, R) | δ(q4, X7) = (q4, X7, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q2, □) = (q1, x, L) | δ(q4, X3) = (q3, X6, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q3, A) = (q3, A, R) | δ(q5, X4) = (q5, X4, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(q3, C) = (q3, C, R) | δ(q5, X5) = (q5, X5, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(q3, x) = (q3, x, R) | δ(q5, X6) = (q5, X6, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(q3, y) = (q3, y, R) | δ(q5, X7) = (q5, X7, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(q3, □) = (q1, y, L) | δ(q5, X3) = (q3, X7, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(q5, A) = (q5, 0, R) | δ(q6, X4) = (q6, X1, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(q5, C) = (q5, 1, R) | δ(q6, X5) = (q6, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{23}}$ | δ(q5, x) = (q5, 0, R) | δ(q6, X6) = (q6, X1, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{24}}$ | δ(q5, y) = (q5, 1, R) | δ(q6, X7) = (q6, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{25}}$ | δ(q5, □) = (q6, □, L) | δ(q6, X3) = (q7, X3, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{26}}$ | δ(q6, 0) = (q6, 0, L) | δ(q7, X1) = (q7, X1, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{27}}$ | δ(q6, 1) = (q6, 1, L) | δ(q7, X2) = (q7, X2, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{28}}$ | δ(q6, □) = (qf, □, R) | δ(q7, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 680 símbolos: las 28 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010010100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010001000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001000010000}}$ |
| $\color[HTML]{9467BD}{\texttt{100010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{000100000100000100010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00010000001000000100010}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{C2188B}{\texttt{0001000000010000000100010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000101000010000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000100100}}$ |
| $\color[HTML]{6B8E23}{\texttt{000100000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000100010001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000100001000010000}}$ |
| $\color[HTML]{B8860B}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000010000010000010000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000100000010000001000010}}$ |
| $\color[HTML]{1F77B4}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0000100000001000000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000010001000000100010}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{9467BD}{\texttt{000001000010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00000100000100000100000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\texttt{00010000001000000100000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0000010000000100000001000001}}$ |
| $\color[HTML]{C2188B}{\texttt{00}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{00000100010000000100010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00000010000101000000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\texttt{00001000001001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000001000000101000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0000}}$ |
| $\color[HTML]{455A64}{\texttt{00100000001001000000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{000000100010001000000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00000}}$ |
| $\color[HTML]{D62728}{\texttt{0010101000000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00000001001001000000010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0000000100010}}$ |
| $\color[HTML]{9467BD}{\texttt{00100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ (vacía) | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 5 645 | vacía |
| `0` | `1110` | $\color{teal}{\textsf{acepta}}$ (`00`) | $\color{teal}{\textsf{acepta}}$, 12 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 13 843 | `00` |
| `01` | `1110100` | $\color{teal}{\textsf{acepta}}$ (`0110`) | $\color{teal}{\textsf{acepta}}$, 24 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 26 145 | `0110` |
| `011` | `1110100100` | $\color{teal}{\textsf{acepta}}$ (`011110`) | $\color{teal}{\textsf{acepta}}$, 40 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 43 021 | `011110` |
| `10` | `1110010` | $\color{teal}{\textsf{acepta}}$ (`1001`) | $\color{teal}{\textsf{acepta}}$, 24 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 26 529 | `1001` |
| `110` | `1110010010` | $\color{teal}{\textsf{acepta}}$ (`110011`) | $\color{teal}{\textsf{acepta}}$, 40 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 43 773 | `110011` |

![M (398) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-398-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 5 645 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-398-mtu-aceptada.png)

![La MTU corregida con `0` (acepta): JFLAP después de 13 843 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`00`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-398-mtu-aceptada2.png)


## Lista 7, ejercicio 399. De unario a binario

**Idea.** A la izquierda de la entrada se coloca un contador binario en 0 separado por $\#$ ($s_1$, $s_2$). En cada vuelta, $s_3$ busca el primer 1 de la entrada y lo tacha ($X$), $s_4$ regresa al $\#$ y $s_5$ suma 1 al contador (acarreo hacia la izquierda); $s_6$ vuelve al $\#$. Cuando ya no quedan unos, $s_7$ borra las $X$ y el $\#$, y $s_8$ regresa al inicio del contador, que contiene $n$ en binario. Con la entrada vacía escribe 0.

$M = (Q, \Sigma, \Gamma, \delta, s0, \square, F)$ con $Q = \{s0, qf, s1, s2, s3, s4, s7, s5, s6, s8\}$, $\Sigma = \{1\}$, $\Gamma = \{\#, 0, 1, X, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-399.jff`.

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

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| s0 | q1 | `0` | | 1 | X1 | `0` |
| qf | q2 | `00` | | 0 | X2 | `00` |
| s1 | q3 | `000` | | □ | X3 | `000` |
| s2 | q4 | `0000` | | # | X4 | `0000` |
| s3 | q5 | `00000` | | X | X5 | `00000` |
| s4 | q6 | `000000` | |  | |  |
| s7 | q7 | `0000000` | |  | |  |
| s5 | q8 | `00000000` | |  | |  |
| s6 | q9 | `000000000` | |  | |  |
| s8 | q10 | `0000000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(s0, □) = (qf, 0, S) | δ(q1, X3) = (q2, X2, S) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(s0, 1) = (s1, 1, L) | δ(q1, X1) = (q3, X1, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(s1, □) = (s2, #, L) | δ(q3, X3) = (q4, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(s2, □) = (s3, 0, R) | δ(q4, X3) = (q5, X2, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(s3, 0) = (s3, 0, R) | δ(q5, X2) = (q5, X2, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(s3, 1) = (s4, X, L) | δ(q5, X1) = (q6, X5, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(s3, X) = (s3, X, R) | δ(q5, X5) = (q5, X5, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(s3, #) = (s3, #, R) | δ(q5, X4) = (q5, X4, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(s3, □) = (s7, □, L) | δ(q5, X3) = (q7, X3, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(s4, X) = (s4, X, L) | δ(q6, X5) = (q6, X5, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(s4, #) = (s5, #, L) | δ(q6, X4) = (q8, X4, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(s5, 1) = (s5, 0, L) | δ(q8, X1) = (q8, X2, L) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(s5, 0) = (s6, 1, R) | δ(q8, X2) = (q9, X1, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(s5, □) = (s6, 1, R) | δ(q8, X3) = (q9, X1, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(s6, 0) = (s6, 0, R) | δ(q9, X2) = (q9, X2, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(s6, 1) = (s6, 1, R) | δ(q9, X1) = (q9, X1, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(s6, #) = (s3, #, R) | δ(q9, X4) = (q5, X4, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(s7, X) = (s7, □, L) | δ(q7, X5) = (q7, X3, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(s7, #) = (s8, □, L) | δ(q7, X4) = (q10, X3, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(s8, 0) = (s8, 0, L) | δ(q10, X2) = (q10, X2, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(s8, 1) = (s8, 1, L) | δ(q10, X1) = (q10, X1, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(s8, □) = (qf, □, R) | δ(q10, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 571 símbolos: las 22 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{010001001001000}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{01010100010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0001000100001000010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00001}}$ |
| $\color[HTML]{9467BD}{\texttt{000100100000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00000100100100000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000101000001000}}$ |
| $\color[HTML]{8C564B}{\texttt{00010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000100000100000100000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000001000010000100000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00000100010001000000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{00000010000010000010000001}}$ |
| $\color[HTML]{1A237E}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000000100001000010000000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000000001010010000000010}}$ |
| $\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{00000000100101000000000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00000000100010100000000010}}$ |
| $\color[HTML]{D62728}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0000000001001001000000000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000000010101000000000}}$ |
| $\color[HTML]{9467BD}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000000001000010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000000010000010001000}}$ |
| $\color[HTML]{8C564B}{\texttt{000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000001000010001000000000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{00000000001001001}}$ |
| $\color[HTML]{0E8C8C}{\texttt{000000000010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000000000010101000000000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000000000100}}$ |
| $\color[HTML]{1A237E}{\texttt{01000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ (`0`) | $\color{teal}{\textsf{acepta}}$, 1 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 222 | `0` |
| `1` | `1110` | $\color{teal}{\textsf{acepta}}$ (`1`) | $\color{teal}{\textsf{acepta}}$, 14 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 12 483 | `1` |
| `11` | `111010` | $\color{teal}{\textsf{acepta}}$ (`10`) | $\color{teal}{\textsf{acepta}}$, 25 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 22 796 | `10` |
| `111` | `11101010` | $\color{teal}{\textsf{acepta}}$ (`11`) | $\color{teal}{\textsf{acepta}}$, 35 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 31 238 | `11` |
| `1111` | `1110101010` | $\color{teal}{\textsf{acepta}}$ (`100`) | $\color{teal}{\textsf{acepta}}$, 52 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 47 374 | `100` |
| `11111` | `111010101010` | $\color{teal}{\textsf{acepta}}$ (`101`) | $\color{teal}{\textsf{acepta}}$, 66 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 59 758 | `101` |

![M (399) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-399-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 1 222 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`0`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-399-mtu-aceptada.png)

![La MTU corregida con `1` (acepta): JFLAP después de 12 483 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`1`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-399-mtu-aceptada2.png)


## Lista 7, ejercicio 400. Invertir una cadena

**a) Idea.** Igual que en 398: se copia $w$ al revés a la derecha de la entrada, marcando cada símbolo de $w$ ($a \to A$, $b \to C$) y escribiendo la copia con marcas $x$ ($a$) y $y$ ($b$). Al terminar, $q_5$ borra los símbolos originales (los vuelve blancos) y cambia $x, y$ por $a, b$. Lo que queda en la cinta es exactamente $w^R$, y $q_6$ lleva la cabeza a su primer símbolo.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, q3, q5, q6, qf\}$, $\Sigma = \{a, b\}$, $\Gamma = \{A, C, a, b, x, y, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-400.jff`.

| δ | A | C | a | b | x | y | □ |
|---|---|---|---|---|---|---|---|
| →q0 | — | — | (q0, a, R) | (q0, b, R) | — | — | (q1, □, L) |
| q1 | (q1, A, L) | (q1, C, L) | (q2, A, R) | (q3, C, R) | (q1, x, L) | (q1, y, L) | (q5, □, R) |
| q2 | (q2, A, R) | (q2, C, R) | — | — | (q2, x, R) | (q2, y, R) | (q1, x, L) |
| q3 | (q3, A, R) | (q3, C, R) | — | — | (q3, x, R) | (q3, y, R) | (q1, y, L) |
| q5 | (q5, □, R) | (q5, □, R) | — | — | (q5, a, R) | (q5, b, R) | (q6, □, L) |
| q6 | — | — | (q6, a, L) | (q6, b, L) | — | — | (qf, □, R) |
| *qf | — | — | — | — | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | a | X1 | `0` |
| qf | q2 | `00` | | b | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | | A | X4 | `0000` |
| q3 | q5 | `00000` | | C | X5 | `00000` |
| q5 | q6 | `000000` | | x | X6 | `000000` |
| q6 | q7 | `0000000` | | y | X7 | `0000000` |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, a) = (q0, a, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, b) = (q0, b, R) | δ(q1, X2) = (q1, X2, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (q1, □, L) | δ(q1, X3) = (q3, X3, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, A) = (q1, A, L) | δ(q3, X4) = (q3, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, C) = (q1, C, L) | δ(q3, X5) = (q3, X5, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, x) = (q1, x, L) | δ(q3, X6) = (q3, X6, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q1, y) = (q1, y, L) | δ(q3, X7) = (q3, X7, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q1, a) = (q2, A, R) | δ(q3, X1) = (q4, X4, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q1, b) = (q3, C, R) | δ(q3, X2) = (q5, X5, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q1, □) = (q5, □, R) | δ(q3, X3) = (q6, X3, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q2, A) = (q2, A, R) | δ(q4, X4) = (q4, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q2, C) = (q2, C, R) | δ(q4, X5) = (q4, X5, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q2, x) = (q2, x, R) | δ(q4, X6) = (q4, X6, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q2, y) = (q2, y, R) | δ(q4, X7) = (q4, X7, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q2, □) = (q1, x, L) | δ(q4, X3) = (q3, X6, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q3, A) = (q3, A, R) | δ(q5, X4) = (q5, X4, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(q3, C) = (q3, C, R) | δ(q5, X5) = (q5, X5, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(q3, x) = (q3, x, R) | δ(q5, X6) = (q5, X6, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(q3, y) = (q3, y, R) | δ(q5, X7) = (q5, X7, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(q3, □) = (q1, y, L) | δ(q5, X3) = (q3, X7, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(q5, A) = (q5, □, R) | δ(q6, X4) = (q6, X3, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(q5, C) = (q5, □, R) | δ(q6, X5) = (q6, X3, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{23}}$ | δ(q5, x) = (q5, a, R) | δ(q6, X6) = (q6, X1, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{24}}$ | δ(q5, y) = (q5, b, R) | δ(q6, X7) = (q6, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{25}}$ | δ(q5, □) = (q6, □, L) | δ(q6, X3) = (q7, X3, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{26}}$ | δ(q6, a) = (q6, a, L) | δ(q7, X1) = (q7, X1, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{27}}$ | δ(q6, b) = (q6, b, L) | δ(q7, X2) = (q7, X2, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{28}}$ | δ(q6, □) = (qf, □, R) | δ(q7, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 683 símbolos: las 28 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010010100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010001000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001000010000}}$ |
| $\color[HTML]{9467BD}{\texttt{100010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{000100000100000100010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00010000001000000100010}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{C2188B}{\texttt{0001000000010000000100010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000101000010000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000100100}}$ |
| $\color[HTML]{6B8E23}{\texttt{000100000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000100010001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000100001000010000}}$ |
| $\color[HTML]{B8860B}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000010000010000010000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000100000010000001000010}}$ |
| $\color[HTML]{1F77B4}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0000100000001000000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000010001000000100010}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{9467BD}{\texttt{000001000010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00000100000100000100000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\texttt{00010000001000000100000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0000010000000100000001000001}}$ |
| $\color[HTML]{C2188B}{\texttt{00}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{00000100010000000100010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{0000001000010001000000100}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{1A237E}{\texttt{00000010000010001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000001000000101000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\texttt{00000100000001001000000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{000000100010001000000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\texttt{0000010101000000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00000001001001000000010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0000000100}}$ |
| $\color[HTML]{9467BD}{\texttt{01000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ (vacía) | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 5 663 | vacía |
| `a` | `1110` | $\color{teal}{\textsf{acepta}}$ (`a`) | $\color{teal}{\textsf{acepta}}$, 11 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 12 198 | `a` |
| `ab` | `1110100` | $\color{teal}{\textsf{acepta}}$ (`ba`) | $\color{teal}{\textsf{acepta}}$, 22 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 22 744 | `ba` |
| `abb` | `1110100100` | $\color{teal}{\textsf{acepta}}$ (`bba`) | $\color{teal}{\textsf{acepta}}$, 37 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 37 840 | `bba` |
| `ba` | `1110010` | $\color{teal}{\textsf{acepta}}$ (`ab`) | $\color{teal}{\textsf{acepta}}$, 22 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 23 120 | `ab` |
| `aab` | `111010100` | $\color{teal}{\textsf{acepta}}$ (`baa`) | $\color{teal}{\textsf{acepta}}$, 37 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 35 792 | `baa` |

![M (400) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-400-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 5 663 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-400-mtu-aceptada.png)

![La MTU corregida con `a` (acepta): JFLAP después de 12 198 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`a`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-400-mtu-aceptada2.png)


## Lista 7, ejercicio 401. Residuo de $n$ entre 3

**Idea.** Los estados $r_0$, $r_1$, $r_2$ recuerdan cuántos unos se han leído módulo 3; cada 1 se borra al leerlo. Al llegar al blanco se escribe el residuo en binario ($0$, $1$ o $10$) y la cabeza queda sobre su primer dígito.

$M = (Q, \Sigma, \Gamma, \delta, r0, \square, F)$ con $Q = \{r0, r1, r2, qf, t\}$, $\Sigma = \{1\}$, $\Gamma = \{0, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-401.jff`.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →r0 | — | (r1, □, R) | (qf, 0, S) |
| r1 | — | (r2, □, R) | (qf, 1, S) |
| r2 | — | (r0, □, R) | (t, 1, R) |
| *qf | — | — | — |
| t | — | — | (qf, 0, L) |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| r0 | q1 | `0` | | 1 | X1 | `0` |
| qf | q2 | `00` | | 0 | X2 | `00` |
| r1 | q3 | `000` | | □ | X3 | `000` |
| r2 | q4 | `0000` | |  | |  |
| t | q5 | `00000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(r0, 1) = (r1, □, R) | δ(q1, X1) = (q3, X3, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(r1, 1) = (r2, □, R) | δ(q3, X1) = (q4, X3, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(r2, 1) = (r0, □, R) | δ(q4, X1) = (q1, X3, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(r0, □) = (qf, 0, S) | δ(q1, X3) = (q2, X2, S) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(r1, □) = (qf, 1, S) | δ(q3, X3) = (q2, X1, S) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(r2, □) = (t, 1, R) | δ(q4, X3) = (q5, X1, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(t, □) = (qf, 0, L) | δ(q5, X3) = (q2, X2, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |

⟨M⟩ tiene 125 símbolos: las 7 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{01010001000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00010100010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000010100010100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0100}}$ |
| $\color[HTML]{9467BD}{\texttt{01001001000}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0001000101001000}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{0000100010100000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0000}}$ |
| $\color[HTML]{C2188B}{\texttt{0100010010010}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `1` | `1110` | $\color{teal}{\textsf{acepta}}$ (`1`) | $\color{teal}{\textsf{acepta}}$, 2 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 615 | `1` |
| `11` | `111010` | $\color{teal}{\textsf{acepta}}$ (`10`) | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 305 | `10` |
| `111` | `11101010` | $\color{teal}{\textsf{acepta}}$ (`0`) | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 988 | `0` |
| `1111` | `1110101010` | $\color{teal}{\textsf{acepta}}$ (`1`) | $\color{teal}{\textsf{acepta}}$, 5 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 238 | `1` |
| `11111` | `111010101010` | $\color{teal}{\textsf{acepta}}$ (`10`) | $\color{teal}{\textsf{acepta}}$, 7 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 2 096 | `10` |
| `111111` | `11101010101010` | $\color{teal}{\textsf{acepta}}$ (`0`) | $\color{teal}{\textsf{acepta}}$, 7 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 803 | `0` |

![M (401) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-401-multiple.png)

![La MTU corregida con `1` (acepta): JFLAP después de 615 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`1`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-401-mtu-aceptada.png)

![La MTU corregida con `111` (acepta): JFLAP después de 988 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`0`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-401-mtu-aceptada2.png)


## Lista 7, ejercicio 402. Generador de $a^{2i}$

**Idea.** La máquina escribe en la cinta las palabras de $L$ en orden, separadas por $\#$: $aa\#aaaa\#\cdots$. Empieza con la cinta vacía y escribe $aa\#$ ($s_0$–$s_2$). En cada vuelta copia el último bloque al final de la cinta: $s_4$ marca la siguiente $a$ del bloque con $b$, $s_5$ escribe una $a$ al final y $s_6$ regresa a la marca. Cuando el bloque está copiado, $s_7$–$s_9$ agregan $aa\#$ (así el bloque nuevo tiene dos $a$ más), $s_{11}$ restaura las $b$ a $a$ y $s_{12}$, $s_{13}$ y $s_3$ se colocan al inicio del último bloque. Como genera un lenguaje infinito, no tiene estados finales y nunca se detiene; es un enumerador.

$M = (Q, \Sigma, \Gamma, \delta, s0, \square, F)$ con $Q = \{s0, s1, s2, s3, s4, s5, s7, s6, s8, s9, s10, s11, s12, s13\}$, $\Sigma = \{a\}$, $\Gamma = \{\#, a, b, \square\}$, $F = \{\}$. El archivo es `automatas/practica8/lista7-402.jff`.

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

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| s0 | q1 | `0` | | a | X1 | `0` |
| s1 | q3 | `000` | | # | X2 | `00` |
| s2 | q4 | `0000` | | □ | X3 | `000` |
| s3 | q5 | `00000` | | b | X4 | `0000` |
| s4 | q6 | `000000` | |  | |  |
| s5 | q7 | `0000000` | |  | |  |
| s7 | q8 | `00000000` | |  | |  |
| s6 | q9 | `000000000` | |  | |  |
| s8 | q10 | `0000000000` | |  | |  |
| s9 | q11 | `00000000000` | |  | |  |
| s10 | q12 | `000000000000` | |  | |  |
| s11 | q13 | `0000000000000` | |  | |  |
| s12 | q14 | `00000000000000` | |  | |  |
| s13 | q15 | `000000000000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(s0, □) = (s1, a, R) | δ(q1, X3) = (q3, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(s1, □) = (s2, a, R) | δ(q3, X3) = (q4, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(s2, □) = (s3, #, L) | δ(q4, X3) = (q5, X2, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(s3, a) = (s3, a, L) | δ(q5, X1) = (q5, X1, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(s3, #) = (s4, #, R) | δ(q5, X2) = (q6, X2, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(s3, □) = (s4, □, R) | δ(q5, X3) = (q6, X3, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(s4, a) = (s5, b, R) | δ(q6, X1) = (q7, X4, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(s4, #) = (s7, #, R) | δ(q6, X2) = (q8, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(s5, a) = (s5, a, R) | δ(q7, X1) = (q7, X1, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(s5, b) = (s5, b, R) | δ(q7, X4) = (q7, X4, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(s5, #) = (s5, #, R) | δ(q7, X2) = (q7, X2, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(s5, □) = (s6, a, L) | δ(q7, X3) = (q9, X1, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(s6, a) = (s6, a, L) | δ(q9, X1) = (q9, X1, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(s6, #) = (s6, #, L) | δ(q9, X2) = (q9, X2, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(s6, b) = (s4, b, R) | δ(q9, X4) = (q6, X4, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(s7, a) = (s7, a, R) | δ(q8, X1) = (q8, X1, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(s7, □) = (s8, a, R) | δ(q8, X3) = (q10, X1, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(s8, □) = (s9, a, R) | δ(q10, X3) = (q11, X1, R) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(s9, □) = (s10, #, L) | δ(q11, X3) = (q12, X2, L) | $\color{blue}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(s10, a) = (s10, a, L) | δ(q12, X1) = (q12, X1, L) | $\color{blue}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(s10, #) = (s11, #, L) | δ(q12, X2) = (q13, X2, L) | $\color{blue}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(s11, b) = (s11, a, L) | δ(q13, X4) = (q13, X1, L) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{23}}$ | δ(s11, #) = (s12, #, R) | δ(q13, X2) = (q14, X2, R) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{24}}$ | δ(s11, □) = (s12, □, R) | δ(q13, X3) = (q14, X3, R) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{25}}$ | δ(s12, a) = (s12, a, R) | δ(q14, X1) = (q14, X1, R) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{26}}$ | δ(s12, #) = (s12, #, R) | δ(q14, X2) = (q14, X2, R) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{27}}$ | δ(s12, □) = (s13, □, L) | δ(q14, X3) = (q15, X3, L) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{28}}$ | δ(s13, #) = (s3, #, L) | δ(q15, X2) = (q5, X2, L) | $\color{blue}{\texttt{000000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |

⟨M⟩ tiene 829 símbolos: las 28 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{01000101000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00010001010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0000100010010000010}}\color{gray}{\texttt{11}}$ |
| $\color[HTML]{9467BD}{\texttt{00000101010000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{000001001001000000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000100010001}}$ |
| $\color[HTML]{8C564B}{\texttt{000000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000000101000010000000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{0000001001001000000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{00100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{0000000101010000000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000000100001000010000000}}$ |
| $\color[HTML]{1A237E}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000000010010010000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0000000100010100000000010}}$ |
| $\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000000001010100000000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000000000100100100000000010}}$ |
| $\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00000000010000100001000000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000000101010000000010}}$ |
| $\color[HTML]{9467BD}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000000010001010000000000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000000001000101000000}}$ |
| $\color[HTML]{8C564B}{\texttt{00000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000000000001000100100000000000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{00000000000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{01010100000000000010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{0000000000001001001000000000000010}}$ |
| $\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000000000000010000101000000000000010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{0000000000000100}}$ |
| $\color[HTML]{B8860B}{\texttt{100100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000000000000010001000100000000000}}$ |
| $\color[HTML]{455A64}{\texttt{000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{000000000000001010100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0000000000}}$ |
| $\color[HTML]{D62728}{\texttt{0000100100100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00000000000000100010001000}}$ |
| $\color[HTML]{2CA02C}{\texttt{00000000000010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000000000000010010010000010}}$ |

**Corridas.** M empieza con la cinta vacía, así que ⟨M, λ⟩ = ⟨M⟩`111`. Se corrió M hasta que su cinta quedó como indica la tabla y la MTU hasta que M completó ese mismo número de pasos (cada paso de M termina cuando la MTU pasa de M6 a C7).

| Cinta de M | Pasos de M | Pasos de la MTU | Cinta 2 de la MTU, decodificada | Igual |
|------------|----:|-----:|------------|----|
| `aa#` | 3 | 2 076 | `aa#` | sí |
| `aa#aaaa#` | 33 | 33 592 | `aa#aaaa#` | sí |
| `aa#aaaa#aaaaaa#` | 112 | 129 339 | `aa#aaaa#aaaaaa#` | sí |

![M (402) en JFLAP después de 33 pasos con Step: la cinta es aa#aaaa#.](../../evidencias/practica9/jflap/listas-402-m.png)

![La MTU corregida con ⟨M⟩111 después de 33 592 pasos con Step: M lleva 33 pasos; la cinta 2 tiene, codificada, la cinta aa#aaaa#.](../../evidencias/practica9/jflap/listas-402-mtu.png)


## Lista 7, ejercicio 403. Generador de $\{0, 1\}^*$ en orden

**Idea.** La cinta guarda las cadenas generadas, cada una precedida por $\#$: $\#\,\#0\#1\#00\#01\#\cdots$ (la primera es $\lambda$). Para obtener la siguiente se copia la última al final ($i_2$–$i_6$, marcando con $x$ y $y$ como en 398) y se le suma 1 en “orden de longitud”: desde la derecha, cada 1 se vuelve 0 ($i_7$); el primer 0 se vuelve 1 y termina; si todos eran 1, se llega al $\#$ y se agrega un 0 al final ($i_9$), de modo que $1\cdots1$ pasa a $0\cdots00$, la primera cadena de la longitud siguiente. $i_{10}$ restaura las marcas y $i_{11}$ abre el siguiente bloque. Nunca se detiene.

$M = (Q, \Sigma, \Gamma, \delta, s, \square, F)$ con $Q = \{s, s2, i1, i2, i3, i4, i5, i6, i7, i8, i9, i10, i11\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{\#, 0, 1, x, y, \square\}$, $F = \{\}$. El archivo es `automatas/practica8/lista7-403.jff`.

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

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| s | q1 | `0` | | 0 | X1 | `0` |
| s2 | q3 | `000` | | 1 | X2 | `00` |
| i1 | q4 | `0000` | | □ | X3 | `000` |
| i2 | q5 | `00000` | | # | X4 | `0000` |
| i3 | q6 | `000000` | | x | X5 | `00000` |
| i4 | q7 | `0000000` | | y | X6 | `000000` |
| i5 | q8 | `00000000` | |  | |  |
| i6 | q9 | `000000000` | |  | |  |
| i7 | q10 | `0000000000` | |  | |  |
| i8 | q11 | `00000000000` | |  | |  |
| i9 | q12 | `000000000000` | |  | |  |
| i10 | q13 | `0000000000000` | |  | |  |
| i11 | q14 | `00000000000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(s, □) = (s2, #, R) | δ(q1, X3) = (q3, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(s2, □) = (i1, #, L) | δ(q3, X3) = (q4, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(i1, 0) = (i1, 0, L) | δ(q4, X1) = (q4, X1, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(i1, 1) = (i1, 1, L) | δ(q4, X2) = (q4, X2, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(i1, #) = (i2, #, R) | δ(q4, X4) = (q5, X4, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(i2, 0) = (i3, x, R) | δ(q5, X1) = (q6, X5, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(i2, 1) = (i4, y, R) | δ(q5, X2) = (q7, X6, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(i2, #) = (i5, #, R) | δ(q5, X4) = (q8, X4, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(i3, 0) = (i3, 0, R) | δ(q6, X1) = (q6, X1, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(i3, 1) = (i3, 1, R) | δ(q6, X2) = (q6, X2, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(i3, #) = (i3, #, R) | δ(q6, X4) = (q6, X4, R) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(i3, □) = (i6, 0, L) | δ(q6, X3) = (q9, X1, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(i4, 0) = (i4, 0, R) | δ(q7, X1) = (q7, X1, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(i4, 1) = (i4, 1, R) | δ(q7, X2) = (q7, X2, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(i4, #) = (i4, #, R) | δ(q7, X4) = (q7, X4, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(i4, □) = (i6, 1, L) | δ(q7, X3) = (q9, X2, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(i6, 0) = (i6, 0, L) | δ(q9, X1) = (q9, X1, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(i6, 1) = (i6, 1, L) | δ(q9, X2) = (q9, X2, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(i6, #) = (i6, #, L) | δ(q9, X4) = (q9, X4, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(i6, x) = (i2, x, R) | δ(q9, X5) = (q5, X5, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(i6, y) = (i2, y, R) | δ(q9, X6) = (q5, X6, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(i5, 0) = (i5, 0, R) | δ(q8, X1) = (q8, X1, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{23}}$ | δ(i5, 1) = (i5, 1, R) | δ(q8, X2) = (q8, X2, R) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{24}}$ | δ(i5, □) = (i7, □, L) | δ(q8, X3) = (q10, X3, L) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{25}}$ | δ(i7, 1) = (i7, 0, L) | δ(q10, X2) = (q10, X1, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{26}}$ | δ(i7, 0) = (i8, 1, L) | δ(q10, X1) = (q11, X2, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{2CA02C}{\textbf{27}}$ | δ(i7, #) = (i9, #, R) | δ(q10, X4) = (q12, X4, R) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{28}}$ | δ(i9, 0) = (i9, 0, R) | δ(q12, X1) = (q12, X1, R) | $\color{blue}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{29}}$ | δ(i9, □) = (i8, 0, L) | δ(q12, X3) = (q11, X1, L) | $\color{blue}{\texttt{000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{30}}$ | δ(i8, 0) = (i8, 0, L) | δ(q11, X1) = (q11, X1, L) | $\color{blue}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{31}}$ | δ(i8, 1) = (i8, 1, L) | δ(q11, X2) = (q11, X2, L) | $\color{blue}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{32}}$ | δ(i8, #) = (i10, #, L) | δ(q11, X4) = (q13, X4, L) | $\color{blue}{\texttt{00000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{33}}$ | δ(i10, x) = (i10, 0, L) | δ(q13, X5) = (q13, X1, L) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{34}}$ | δ(i10, y) = (i10, 1, L) | δ(q13, X6) = (q13, X2, L) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{B8860B}{\textbf{35}}$ | δ(i10, #) = (i11, #, R) | δ(q13, X4) = (q14, X4, R) | $\color{blue}{\texttt{0000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{36}}$ | δ(i11, 0) = (i11, 0, R) | δ(q14, X1) = (q14, X1, R) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{37}}$ | δ(i11, 1) = (i11, 1, R) | δ(q14, X2) = (q14, X2, R) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{38}}$ | δ(i11, #) = (i11, #, R) | δ(q14, X4) = (q14, X4, R) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{39}}$ | δ(i11, □) = (i1, #, L) | δ(q14, X3) = (q4, X4, L) | $\color{blue}{\texttt{00000000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |

⟨M⟩ tiene 1176 símbolos: las 39 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{01000100001000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0001000100001000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000010101000010}}\color{gray}{\texttt{1}}$ |
| $\color{gray}{\texttt{1}}\color[HTML]{9467BD}{\texttt{00001001001000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00001000010000100000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000101000}}$ |
| $\color[HTML]{8C564B}{\texttt{001000000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000100100000010000000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{00000100001000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{0100000000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00000010101000000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000001001001000000}}$ |
| $\color[HTML]{1A237E}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{00000010000100001000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{00000010001010000000001}}$ |
| $\color[HTML]{455A64}{\texttt{0}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000000101010000000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000000010010010000000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000}}$ |
| $\color[HTML]{2CA02C}{\texttt{0000100001000010000000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000001000100100000000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\texttt{000000001010100000000010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000000000100100100000000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\texttt{000000001000010000100000000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000000000100000100000100}}$ |
| $\color[HTML]{0E8C8C}{\texttt{000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00000000010000001000000100000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{00000000101010}}$ |
| $\color[HTML]{1A237E}{\texttt{0000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{00000000100100100000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0000000010001000}}$ |
| $\color[HTML]{455A64}{\texttt{1000000000010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{0000000000100101000000000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00000000001}}$ |
| $\color[HTML]{D62728}{\texttt{010010000000000010}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000000000010000100001000000000000100}}$ |
| $\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000000000010101000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00000000000010001010}}$ |
| $\color[HTML]{E67E00}{\texttt{000000000010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000000000101010000000000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000000000}}$ |
| $\color[HTML]{C2188B}{\texttt{10010010000000000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{0000000000010000100001000000000000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{0000000000000100000101000000000000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000000000000}}$ |
| $\color[HTML]{1A237E}{\texttt{010000001001000000000000010}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000000000000010000100001000}}$ |
| $\color[HTML]{B8860B}{\texttt{00000000000100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{000000000000001010100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\texttt{000000000000100100100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{000000000000001000}}$ |
| $\color[HTML]{D62728}{\texttt{010000100000000000000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000000000000001000100001000010}}$ |

**Corridas.** M empieza con la cinta vacía, así que ⟨M, λ⟩ = ⟨M⟩`111`. Se corrió M hasta que su cinta quedó como indica la tabla y la MTU hasta que M completó ese mismo número de pasos (cada paso de M termina cuando la MTU pasa de M6 a C7).

| Cinta de M | Pasos de M | Pasos de la MTU | Cinta 2 de la MTU, decodificada | Igual |
|------------|----:|-----:|------------|----|
| `##0#` | 12 | 24 116 | `##0#` | sí |
| `##0#1#` | 30 | 56 631 | `##0#1#` | sí |
| `##0#1#00#` | 53 | 103 060 | `##0#1#00#` | sí |

![M (403) en JFLAP después de 30 pasos con Step: la cinta es ##0#1#.](../../evidencias/practica9/jflap/listas-403-m.png)

![La MTU corregida con ⟨M⟩111 después de 56 631 pasos con Step: M lleva 30 pasos; la cinta 2 tiene, codificada, la cinta ##0#1#.](../../evidencias/practica9/jflap/listas-403-mtu.png)


## Lista 7, ejercicio 404. Quíntuplas del ejercicio 404

**Idea.** Cada quíntupla es $(q, \text{lee}, p, \text{escribe}, \text{mueve})$. La máquina recorre la entrada una vez de izquierda a derecha y siempre se detiene en $q_2$ al llegar al blanco. Los 0 nunca cambian. El estado indica la paridad de los 1 leídos: en $q_0$ (cantidad par) un 1 se cambia por 0 y pasa a $q_1$; en $q_1$ (impar) un 1 se deja igual y vuelve a $q_0$. Por lo tanto **borra (cambia a 0) el primero, el tercero, el quinto… de los unos** y conserva los de posición par entre los unos.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, \square\}$, $F = \{q2\}$. El archivo es `automatas/practica8/lista7-404.jff`.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 0, R) | (q2, □, R) |
| q1 | (q1, 0, R) | (q0, 1, R) | (q2, □, R) |
| *q2 | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| q2 | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q1, 0, R) | δ(q1, X2) = (q3, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, □) = (q2, □, R) | δ(q1, X3) = (q2, X3, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, 0) = (q1, 0, R) | δ(q3, X1) = (q3, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, 1) = (q0, 1, R) | δ(q3, X2) = (q1, X2, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, □) = (q2, □, R) | δ(q3, X3) = (q2, X3, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 93 símbolos: las 6 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0100101000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010001000100100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{000101010001}}$ |
| $\color[HTML]{9467BD}{\texttt{00}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{00010010010100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00010001000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `1` | `11100` | $\color{teal}{\textsf{acepta}}$ (`0`) | $\color{teal}{\textsf{acepta}}$, 2 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 622 | `0` |
| `11` | `11100100` | $\color{teal}{\textsf{acepta}}$ (`01`) | $\color{teal}{\textsf{acepta}}$, 3 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 757 | `01` |
| `101` | `1110010100` | $\color{teal}{\textsf{acepta}}$ (`001`) | $\color{teal}{\textsf{acepta}}$, 4 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 003 | `001` |
| `1101` | `1110010010100` | $\color{teal}{\textsf{acepta}}$ (`0100`) | $\color{teal}{\textsf{acepta}}$, 5 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 207 | `0100` |
| `0110` | `111010010010` | $\color{teal}{\textsf{acepta}}$ (`0010`) | $\color{teal}{\textsf{acepta}}$, 5 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 995 | `0010` |
| `1011` | `1110010100100` | $\color{teal}{\textsf{acepta}}$ (`0010`) | $\color{teal}{\textsf{acepta}}$, 5 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 345 | `0010` |

![M (404) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-404-multiple.png)

![La MTU corregida con `1` (acepta): JFLAP después de 622 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`0`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-404-mtu-aceptada.png)

![La MTU corregida con `11` (acepta): JFLAP después de 757 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`01`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-404-mtu-aceptada2.png)


## Lista 7, ejercicio 405. Suma en unario

**Idea.** La entrada es $1^m + 1^n$ (los sumandos separados por $+$). **Idea.** Se cambia el $+$ por 1, con lo que hay $m + n + 1$ unos seguidos, y se borra el último 1. Si la entrada no tiene exactamente un $+$, la máquina se detiene en un estado no final (rechaza la entrada mal formada).

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, q3, qf\}$, $\Sigma = \{+, 1\}$, $\Gamma = \{+, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-405.jff`.

| δ | + | 1 | □ |
|---|---|---|---|
| →q0 | (q1, 1, R) | (q0, 1, R) | — |
| q1 | — | (q1, 1, R) | (q2, □, L) |
| q2 | — | (q3, □, L) | — |
| q3 | — | (q3, 1, L) | (qf, □, R) |
| *qf | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 1 | X1 | `0` |
| qf | q2 | `00` | | + | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | |  | |  |
| q3 | q5 | `00000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 1) = (q0, 1, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, +) = (q1, 1, R) | δ(q1, X2) = (q3, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q1, 1) = (q1, 1, R) | δ(q3, X1) = (q3, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q1, □) = (q2, □, L) | δ(q3, X3) = (q4, X3, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q2, 1) = (q3, □, L) | δ(q4, X1) = (q5, X3, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q3, 1) = (q3, 1, L) | δ(q5, X1) = (q5, X1, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q3, □) = (qf, □, R) | δ(q5, X3) = (q2, X3, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 121 símbolos: las 7 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0100101000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00010101000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0001000100010}}$ |
| $\color[HTML]{9467BD}{\texttt{00010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{000010100010000010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00000101010000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0000010001}}$ |
| $\color[HTML]{C2188B}{\texttt{000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| `11+111` | `111010100101010` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 14 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 4 160 | `11111` |
| `+11` | `111001010` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 8 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 2 378 | `11` |
| `1+` | `1110100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 6 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 1 714 | `1` |
| λ | `111` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 0 | $\color{red}{\textsf{no acepta}}$ en C6, 439 | vacía |
| `111` | `11101010` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 3 | $\color{red}{\textsf{no acepta}}$ en C6, 654 | `111` |
| `1+1+1` | `11101001010010` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 3 | $\color{red}{\textsf{no acepta}}$ en C6, 894 | `111+1` |

![M (405) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-405-multiple.png)

![La MTU corregida con `1+` (acepta): JFLAP después de 1 714 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`1`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-405-mtu-aceptada.png)

![La MTU corregida con λ (no acepta): JFLAP después de 439 pasos con Step; termina en C6. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-405-mtu-rechazada.png)


## Lista 7, ejercicio 406. Paréntesis balanceados

**a)** $q_0$ avanza hasta el primer “)” sin tachar y lo tacha ($X$); $q_1$ retrocede hasta el “(” sin tachar más cercano y lo tacha: ésa es su pareja. Si $q_1$ llega al blanco, el “)” no tiene pareja y la máquina se detiene sin aceptar. Cuando $q_0$ llega al final, $q_2$ revisa hacia la izquierda que no quede ningún “(” sin tachar; si llega al blanco, acepta.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q2, qf\}$, $\Sigma = \{\texttt{(}, \texttt{)}\}$, $\Gamma = \{\texttt{(}, \texttt{)}, X, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica8/lista7-406.jff`.

| δ | ( | ) | X | □ |
|---|---|---|---|---|
| →q0 | (q0, (, R) | (q1, X, L) | (q0, X, R) | (q2, □, L) |
| q1 | (q0, X, R) | — | (q1, X, L) | — |
| q2 | — | — | (q2, X, L) | (qf, □, R) |
| *qf | — | — | — | — |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | ( | X1 | `0` |
| qf | q2 | `00` | | ) | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q2 | q4 | `0000` | | X | X4 | `0000` |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, () = (q0, (, R) | δ(q1, X1) = (q1, X1, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, X) = (q0, X, R) | δ(q1, X4) = (q1, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, )) = (q1, X, L) | δ(q1, X2) = (q3, X4, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q0, □) = (q2, □, L) | δ(q1, X3) = (q4, X3, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q1, X) = (q1, X, L) | δ(q3, X4) = (q3, X4, L) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q1, () = (q0, X, R) | δ(q3, X1) = (q1, X4, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q2, X) = (q2, X, L) | δ(q4, X4) = (q4, X4, L) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, □) = (qf, □, R) | δ(q4, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 144 símbolos: las 8 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{0101010100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{0100001000010100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{010010000100010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{010001000}}$ |
| $\color[HTML]{9467BD}{\texttt{1000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0001000010000100010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000101000010100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000010000}}$ |
| $\color[HTML]{C2188B}{\texttt{100001000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000010001000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 2 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 959 | vacía |
| `()` | `1110100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 8 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 2 604 | `XX` |
| `(())` | `111010100100` | $\color{teal}{\textsf{acepta}}$ | $\color{teal}{\textsf{acepta}}$, 18 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 5 731 | `XXXX` |
| `(()` | `111010100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 8 | $\color{red}{\textsf{no acepta}}$ en C6, 2 501 | `(XX` |
| `())()` | `111010010010100` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 7 | $\color{red}{\textsf{no acepta}}$ en C6, 2 296 | `XXX()` |
| `)(` | `1110010` | $\color{red}{\textsf{no acepta}}$ | $\color{red}{\textsf{no acepta}}$, 1 | $\color{red}{\textsf{no acepta}}$ en C6, 716 | `X(` |

![M (406) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-406-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 959 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-406-mtu-aceptada.png)

![La MTU corregida con `)(` (no acepta): JFLAP después de 716 pasos con Step; termina en C6. Cinta 2: la cinta de M (`X(`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-406-mtu-rechazada.png)


## Lista 8, ejercicio 409. Duplicar cada carácter

**Idea.** Se recorre la entrada de izquierda a derecha. Cada símbolo se marca ($0 \to A$, $1 \to C$) y se escribe dos veces al final de la cinta con marcas de copia ($x$ por 0, $y$ por 1). Cuando ya no quedan símbolos sin marcar, se borran los originales, las copias $x$, $y$ se convierten en $0$, $1$ y la cabeza queda al inicio del resultado. Por ejemplo, $0100$ deja $00110000$.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q2, q3, q5, qf, q8, q4, q9, q6, q7\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, A, C, x, y, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica9/maquinas/lista8-409.jff`.

| δ | 0 | 1 | A | C | x | y | □ |
|---|---|---|---|---|---|---|---|
| →q0 | (q2, A, R) | (q3, C, R) | — | — | (q5, x, L) | (q5, y, L) | (qf, □, S) |
| q2 | (q2, 0, R) | (q2, 1, R) | — | — | (q2, x, R) | (q2, y, R) | (q8, x, R) |
| q3 | (q3, 0, R) | (q3, 1, R) | — | — | (q3, x, R) | (q3, y, R) | (q9, y, R) |
| q5 | — | — | (q5, A, L) | (q5, C, L) | — | — | (q6, □, R) |
| *qf | — | — | — | — | — | — | — |
| q8 | — | — | — | — | — | — | (q4, x, L) |
| q4 | (q4, 0, L) | (q4, 1, L) | (q0, A, R) | (q0, C, R) | (q4, x, L) | (q4, y, L) | — |
| q9 | — | — | — | — | — | — | (q4, y, L) |
| q6 | — | — | (q6, □, R) | (q6, □, R) | (q6, 0, R) | (q6, 1, R) | (q7, □, L) |
| q7 | (q7, 0, L) | (q7, 1, L) | — | — | — | — | (qf, □, R) |

**Codificación.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|------|-----|-----------|-|-----|-----|-----------|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q2 | q3 | `000` | | □ | X3 | `000` |
| q3 | q4 | `0000` | | A | X4 | `0000` |
| q5 | q5 | `00000` | | C | X5 | `00000` |
| q8 | q6 | `000000` | | x | X6 | `000000` |
| q4 | q7 | `0000000` | | y | X7 | `0000000` |
| q9 | q8 | `00000000` | |  | |  |
| q6 | q9 | `000000000` | |  | |  |
| q7 | q10 | `0000000000` | |  | |  |

| # | Regla de M | Con los números del código | Código |
|--|-----------|-----------|----------------------------|
| $\color[HTML]{1F77B4}{\textbf{1}}$ | δ(q0, 0) = (q2, A, R) | δ(q1, X1) = (q3, X4, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{2}}$ | δ(q0, 1) = (q3, C, R) | δ(q1, X2) = (q4, X5, R) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{3}}$ | δ(q0, x) = (q5, x, L) | δ(q1, X6) = (q5, X6, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{9467BD}{\textbf{4}}$ | δ(q0, y) = (q5, y, L) | δ(q1, X7) = (q5, X7, L) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{E67E00}{\textbf{5}}$ | δ(q0, □) = (qf, □, S) | δ(q1, X3) = (q2, X3, S) | $\color{blue}{\texttt{0}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{000}}$ |
| $\color[HTML]{8C564B}{\textbf{6}}$ | δ(q2, 0) = (q2, 0, R) | δ(q3, X1) = (q3, X1, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{7}}$ | δ(q2, 1) = (q2, 1, R) | δ(q3, X2) = (q3, X2, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{0E8C8C}{\textbf{8}}$ | δ(q2, x) = (q2, x, R) | δ(q3, X6) = (q3, X6, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{6B8E23}{\textbf{9}}$ | δ(q2, y) = (q2, y, R) | δ(q3, X7) = (q3, X7, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1A237E}{\textbf{10}}$ | δ(q2, □) = (q8, x, R) | δ(q3, X3) = (q6, X6, R) | $\color{blue}{\texttt{000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{11}}$ | δ(q8, □) = (q4, x, L) | δ(q6, X3) = (q7, X6, L) | $\color{blue}{\texttt{000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{455A64}{\textbf{12}}$ | δ(q3, 0) = (q3, 0, R) | δ(q4, X1) = (q4, X1, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{1F77B4}{\textbf{13}}$ | δ(q3, 1) = (q3, 1, R) | δ(q4, X2) = (q4, X2, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{D62728}{\textbf{14}}$ | δ(q3, x) = (q3, x, R) | δ(q4, X6) = (q4, X6, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{15}}$ | δ(q3, y) = (q3, y, R) | δ(q4, X7) = (q4, X7, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{16}}$ | δ(q3, □) = (q9, y, R) | δ(q4, X3) = (q8, X7, R) | $\color{blue}{\texttt{0000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{17}}$ | δ(q9, □) = (q4, y, L) | δ(q8, X3) = (q7, X7, L) | $\color{blue}{\texttt{00000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{8C564B}{\textbf{18}}$ | δ(q4, 0) = (q4, 0, L) | δ(q7, X1) = (q7, X1, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{C2188B}{\textbf{19}}$ | δ(q4, 1) = (q4, 1, L) | δ(q7, X2) = (q7, X2, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{20}}$ | δ(q4, x) = (q4, x, L) | δ(q7, X6) = (q7, X6, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{21}}$ | δ(q4, y) = (q4, y, L) | δ(q7, X7) = (q7, X7, L) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{22}}$ | δ(q4, A) = (q0, A, R) | δ(q7, X4) = (q1, X4, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{B8860B}{\textbf{23}}$ | δ(q4, C) = (q0, C, R) | δ(q7, X5) = (q1, X5, R) | $\color{blue}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{455A64}{\textbf{24}}$ | δ(q5, A) = (q5, A, L) | δ(q5, X4) = (q5, X4, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1F77B4}{\textbf{25}}$ | δ(q5, C) = (q5, C, L) | δ(q5, X5) = (q5, X5, L) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{D62728}{\textbf{26}}$ | δ(q5, □) = (q6, □, R) | δ(q5, X3) = (q9, X3, R) | $\color{blue}{\texttt{00000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{2CA02C}{\textbf{27}}$ | δ(q6, A) = (q6, □, R) | δ(q9, X4) = (q9, X3, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{9467BD}{\textbf{28}}$ | δ(q6, C) = (q6, □, R) | δ(q9, X5) = (q9, X3, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{E67E00}{\textbf{29}}$ | δ(q6, x) = (q6, 0, R) | δ(q9, X6) = (q9, X1, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{8C564B}{\textbf{30}}$ | δ(q6, y) = (q6, 1, R) | δ(q9, X7) = (q9, X2, R) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0000000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |
| $\color[HTML]{C2188B}{\textbf{31}}$ | δ(q6, □) = (q7, □, L) | δ(q9, X3) = (q10, X3, L) | $\color{blue}{\texttt{000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{0E8C8C}{\textbf{32}}$ | δ(q7, 0) = (q7, 0, L) | δ(q10, X1) = (q10, X1, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{0}}\color{gray}{\texttt{1}}\color{teal}{\texttt{0}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\textbf{33}}$ | δ(q7, 1) = (q7, 1, L) | δ(q10, X2) = (q10, X2, L) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{00}}\color{gray}{\texttt{1}}\color{teal}{\texttt{00}}\color{gray}{\texttt{1}}\color{purple}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{orange}{\texttt{0}}$ |
| $\color[HTML]{1A237E}{\textbf{34}}$ | δ(q7, □) = (qf, □, R) | δ(q10, X3) = (q2, X3, R) | $\color{blue}{\texttt{0000000000}}\color{gray}{\texttt{1}}\color{red}{\texttt{000}}\color{gray}{\texttt{1}}\color{teal}{\texttt{000}}\color{gray}{\texttt{1}}\color{purple}{\texttt{00}}\color{gray}{\texttt{1}}\color{orange}{\texttt{00}}$ |

⟨M⟩ tiene 905 símbolos: las 34 reglas en este orden, cada una en el color de su número y separadas por `11` (en gris):

| ⟨M⟩ |
|---|
| $\color[HTML]{1F77B4}{\texttt{010100001000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{010010000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{0100000010000001000}}$ |
| $\color[HTML]{2CA02C}{\texttt{0010}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0100000001000000010000010}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0100010001001000}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{00010}}$ |
| $\color[HTML]{8C564B}{\texttt{101000100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{0001001001000100}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{000100000010000001000100}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{0}}$ |
| $\color[HTML]{6B8E23}{\texttt{0010000000100000001000100}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000100010000001000000100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000}}$ |
| $\color[HTML]{B8860B}{\texttt{000100010000001000000010}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{0000101010000100}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{000010010010}}$ |
| $\color[HTML]{1F77B4}{\texttt{000100}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00001000000100000010000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{00001000000010000000}}$ |
| $\color[HTML]{2CA02C}{\texttt{10000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{0000100010000000100000000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000000010001000}}$ |
| $\color[HTML]{E67E00}{\texttt{00001000000010}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000000010101000000010}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{00000001001001000}}$ |
| $\color[HTML]{C2188B}{\texttt{000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{0000000100000010000001000000010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{000000010000000}}$ |
| $\color[HTML]{6B8E23}{\texttt{100000001000000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{0000000100001000010100}}\color{gray}{\texttt{11}}\color[HTML]{B8860B}{\texttt{000000010000}}$ |
| $\color[HTML]{B8860B}{\texttt{010000010100}}\color{gray}{\texttt{11}}\color[HTML]{455A64}{\texttt{00000100001000010000010}}\color{gray}{\texttt{11}}\color[HTML]{1F77B4}{\texttt{00000100000100000}}$ |
| $\color[HTML]{1F77B4}{\texttt{10000010}}\color{gray}{\texttt{11}}\color[HTML]{D62728}{\texttt{00000100010001000000000100}}\color{gray}{\texttt{11}}\color[HTML]{2CA02C}{\texttt{000000000100001000}}$ |
| $\color[HTML]{2CA02C}{\texttt{1000000000100}}\color{gray}{\texttt{11}}\color[HTML]{9467BD}{\texttt{00000000010000010001000000000100}}\color{gray}{\texttt{11}}\color[HTML]{E67E00}{\texttt{0000000}}$ |
| $\color[HTML]{E67E00}{\texttt{001000000101000000000100}}\color{gray}{\texttt{11}}\color[HTML]{8C564B}{\texttt{000000000100000001001000000000}}$ |
| $\color[HTML]{8C564B}{\texttt{100}}\color{gray}{\texttt{11}}\color[HTML]{C2188B}{\texttt{000000000100010001000000000010}}\color{gray}{\texttt{11}}\color[HTML]{0E8C8C}{\texttt{0000000000101010000}}$ |
| $\color[HTML]{0E8C8C}{\texttt{00000010}}\color{gray}{\texttt{11}}\color[HTML]{6B8E23}{\texttt{00000000001001001000000000010}}\color{gray}{\texttt{11}}\color[HTML]{1A237E}{\texttt{000000000010001}}$ |
| $\color[HTML]{1A237E}{\texttt{000100100}}$ |

**Seis entradas.** «Esperado» sale del enunciado, no de la máquina. Es una máquina de cálculo: todas aceptan y se comprueba el resultado, entre paréntesis. M y la MTU se corrieron en JFLAP 7.1 y con el software: los dos dieron el mismo veredicto, el mismo número de pasos y la misma cinta final.

| w | Después de ⟨M⟩ | Esperado | M | MTU corregida | Cinta de M al final |
|----|-------|--------|------|---------|------|
| λ | `111` | $\color{teal}{\textsf{acepta}}$ (vacía) | $\color{teal}{\textsf{acepta}}$, 1 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 2 121 | vacía |
| `0` | `1110` | $\color{teal}{\textsf{acepta}}$ (`00`) | $\color{teal}{\textsf{acepta}}$, 15 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 25 373 | `00` |
| `1` | `11100` | $\color{teal}{\textsf{acepta}}$ (`11`) | $\color{teal}{\textsf{acepta}}$, 15 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 27 193 | `11` |
| `01` | `1110100` | $\color{teal}{\textsf{acepta}}$ (`0011`) | $\color{teal}{\textsf{acepta}}$, 32 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 52 178 | `0011` |
| `10` | `1110010` | $\color{teal}{\textsf{acepta}}$ (`1100`) | $\color{teal}{\textsf{acepta}}$, 32 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 52 182 | `1100` |
| `0100` | `11101001010` | $\color{teal}{\textsf{acepta}}$ (`00110000`) | $\color{teal}{\textsf{acepta}}$, 84 | $\color{teal}{\textsf{acepta}}$ en ACEPTA, 127 707 | `00110000` |

![M (409) en JFLAP con las seis entradas (Multiple Run).](../../evidencias/practica9/jflap/listas-409-multiple.png)

![La MTU corregida con λ (acepta): JFLAP después de 2 121 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (vacía); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-409-mtu-aceptada.png)

![La MTU corregida con `0` (acepta): JFLAP después de 25 373 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`00`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/listas-409-mtu-aceptada2.png)

## Lista 7, ejercicios 407 y 408: por qué quedan fuera y cómo se convertirían a una cinta

**Por qué quedan fuera.** 407 (multiplicación en unario) y 408 ($a^iba^i$) usan dos cintas. Cada transición lee dos símbolos, escribe dos y da dos movimientos, por ejemplo `q1, a|a > q1, a|a, R|L`. El esquema de la MTU tiene exactamente cinco campos por regla (origen, leído, escrito, destino, movimiento) y la MTU guarda **una** cinta de M en su cinta 2. Una regla de dos cintas no se puede escribir en ese esquema, y la MTU no tendría dónde guardar la segunda cinta. Hay dos salidas: ampliar el esquema y la MTU (una regla con $2 + 2 + 2$ campos de símbolos y movimientos, y otra cinta o pista para la segunda cinta de M), o convertir antes M a una máquina equivalente de una cinta, que sí se puede codificar. La segunda es la que da la teoría: toda máquina multicinta tiene una equivalente de una cinta (Hopcroft et al., 2007, teorema 8.9; Sipser, 2012, teorema 3.13).

**Cómo se convierte.** La máquina de una cinta $M'$ guarda las dos cintas una tras otra, separadas por `#`, y marca con corchetes el símbolo que está bajo cada cabeza: $\#\,w_1\,\#\,w_2\,\#$. Cada paso de M se simula así:

1. **Leer.** $M'$ recorre su cinta del primer `#` al último y recuerda en su estado los dos símbolos marcados. Sus estados son pares (estado de M, símbolos leídos hasta ahora).
2. **Aplicar la regla.** Con el estado de M y los dos símbolos, $M'$ sabe qué transición de M toca. Hace un segundo recorrido: escribe cada símbolo nuevo en la celda marcada y pasa la marca a la celda vecina, a la izquierda o a la derecha según el movimiento.
3. **Hacer espacio.** Si una marca cae sobre un `#` (la cabeza de M salió de la parte escrita de su cinta), $M'$ recorre una celda a la derecha todo lo que sigue y escribe ahí un blanco marcado.
4. **Detenerse.** $M'$ acepta cuando M entra en su estado de aceptación, y se detiene sin aceptar cuando M no tiene transición.

**Ejemplo: 408 con `aba`.** Las configuraciones de M (dos cintas) y la cinta de $M'$ después de cada paso de M:

| Paso | Regla de M | Cinta 1 de M | Cinta 2 de M | Cinta de $M'$ |
|---:|---|---|---|---|
| 0 | inicial, $q_0$ | `[a]ba` | `[□]` | `#[a]ba#[□]#` |
| 1 | `q0, a|B > q0, a|a, R|R` | `a[b]a` | `a[□]` | `#a[b]a#a[□]#` |
| 2 | `q0, b|B > q1, b|B, R|L` | `ab[a]` | `[a]` | `#ab[a]#[a]#` |
| 3 | `q1, a|a > q1, a|a, R|L` | `aba[□]` | `[□]a` | `#aba[□]#[□]a#` |
| 4 | `q1, B|B > qf, B|B, S|S` | `aba[□]` | `[□]a` | igual; $M'$ entra en su estado de aceptación |

En el paso 3 las dos marcas caen sobre un `#`: la de la cinta 1 porque la cabeza pasó del último símbolo, y la de la cinta 2 porque se movió a la izquierda del primero. En los dos casos $M'$ recorre el resto de la cinta para abrir una celda y escribe ahí el blanco marcado `[□]`.

**Qué cuesta.** El alfabeto de $M'$ tiene $\Gamma$, una copia marcada de cada símbolo y `#`: para 408, $\{a, b, \square, [a], [b], [\square], \#\}$, siete símbolos en lugar de tres. Cada paso de M obliga a recorrer toda la parte escrita dos veces, así que $t$ pasos de M se vuelven $O(t^2)$ pasos de $M'$ (Hopcroft et al., 2007, teorema 8.10). En la MTU eso se multiplica otra vez: en la Lista 7, cada paso de una máquina de una cinta costó en promedio unos 670 pasos de la MTU. $M'$ sería otra máquina (equivalente, pero no la que se diseñó en la Lista 7), y por eso 407 y 408 no se codificaron.

## Reproducir

```bash
python3 herramientas/p9_listas.py              # corridas con el software y este documento
python3 herramientas/p9_listas.py --capturar   # además corre todo en JFLAP 7.1 (TC_CAPTURAS)
```
