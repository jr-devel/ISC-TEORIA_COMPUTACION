# Ejercicio 1. Autómatas de pila en JFLAP

Se diseñaron los autómatas de pila de la sección *Autómatas con pila* de la Lista 5 (ejercicios 345 a 351 y 357 a 361). Convenciones, iguales en JFLAP y en el software:

- Una transición `a, X ; γ` (en JFLAP) o `a, X/γ` (en este documento) lee `a`, retira `X` del tope y apila `γ`, cuyo primer símbolo queda en el tope. λ en cualquiera de los tres campos significa que no se lee, no se retira o no se apila nada.
- La pila se escribe con el tope a la **izquierda**; empieza con el símbolo inicial `Z` (el de JFLAP).
- Criterios: por **estado final** se acepta si se consume la palabra y se termina en un estado de aceptación, con cualquier pila; por **pila vacía**, si se consume la palabra y la pila queda vacía (los autómatas de pila vacía no tienen estados finales). JFLAP pregunta el criterio al iniciar cada simulación; en cada captura se usó el que pide el ejercicio.
- Es no determinista: basta que un recorrido acepte.

Cada autómata se verificó con `herramientas/p6_pilas.py`, que lo simula con el software del Ejercicio 2 y lo compara con el lenguaje del ejercicio en **todas** las palabras hasta la longitud indicada. Después se ejecutó JFLAP 7.1 con cinco palabras del lenguaje y cinco que no lo son (*Input → Multiple Run*) y con una aceptada y una rechazada paso a paso (*Input → Step by State*, con el botón *Trace* para ver todas las configuraciones del recorrido). Los `.jff` están en `automatas/practica6/pda/`.

| Ejercicio | Criterio | Tipo | Estados | Transiciones | Comprobado hasta longitud | JFLAP coincide |
|---|---|---|---:|---:|---:|---|
| [345](#ejercicio-345) | estado final | APND | 3 | 6 | 12 | sí |
| [346](#ejercicio-346) | estado final | APND | 8 | 17 | 8 | sí |
| [347](#ejercicio-347) | estado final | APND | 3 | 9 | 12 | sí |
| [348](#ejercicio-348) | estado final | APD | 1 | 3 | 12 | sí |
| [349](#ejercicio-349) | estado final | APND | 4 | 10 | 9 | sí |
| [350b](#ejercicio-350b) | estado final | APND | 4 | 18 | 10 | sí |
| [351](#ejercicio-351) | estado final | APD | 7 | 10 | 19 | sí |
| [357](#ejercicio-357) | pila vacía | APD | 3 | 7 | 11 | sí |
| [358](#ejercicio-358) | pila vacía | APD | 2 | 5 | 15 | sí |
| [359](#ejercicio-359) | pila vacía | APND | 4 | 7 | 9 | sí |
| [360](#ejercicio-360) | estado final | APD | 4 | 7 | 11 | sí |
| [361b](#ejercicio-361b) | pila vacía | APND | 3 | 8 | 11 | sí |
| [361c](#ejercicio-361c) | estado final | APND | 3 | 6 | 11 | sí |

## Ejercicio 345

**Lenguaje:** $L = \{0^n1^n : n \ge 0\}$.

**Diseño.** Se apila una $X$ por cada 0; cada 1 retira una $X$. Si al terminar se ve otra vez el fondo $Z$, hubo tantos 1 como 0 y una transición λ lleva al estado final $q_2$. La transición λ directa de $q_0$ a $q_2$ acepta λ ($n = 0$).

$$\begin{aligned}&Q = \{q0, q1, q2\},\quad \Sigma = \{0, 1\},\quad \Gamma = \{X, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q2\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | 0 | Z | q0 | XZ |
| 2 | q0 | 0 | X | q0 | XX |
| 3 | q0 | 1 | X | q1 | λ |
| 4 | q1 | 1 | X | q1 | λ |
| 5 | q1 | λ | Z | q2 | Z |
| 6 | q0 | λ | Z | q2 | Z |

![Multiple Run de 345 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-345-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| λ | Accept | Accept |
| `01` | Accept | Accept |
| `0011` | Accept | Accept |
| `000111` | Accept | Accept |
| `00001111` | Accept | Accept |
| `0` | Reject | Reject |
| `011000` | Reject | Reject |
| `0101100` | Reject | Reject |
| `1111111` | Reject | Reject |
| `0000111` | Reject | Reject |

**Paso a paso de `000111` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `000111` | `Z` | configuración inicial |
| 1 | q0 | `00111` | `XZ` | 1: 0, Z/XZ |
| 2 | q0 | `0111` | `XXZ` | 2: 0, X/XX |
| 3 | q0 | `111` | `XXXZ` | 2: 0, X/XX |
| 4 | q1 | `11` | `XXZ` | 3: 1, X/λ |
| 5 | q1 | `1` | `XZ` | 4: 1, X/λ |
| 6 | q1 | λ | `Z` | 4: 1, X/λ |
| 7 | q2 | λ | `Z` | 5: λ, Z/Z |

![JFLAP con 000111: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-345-aceptada-paso.png)

**Paso a paso de `0000111` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, 0000111, Z) |
| 1 | (q0, 000111, XZ), (q2, 0000111, Z) |
| 2 | (q0, 00111, XXZ) |
| 3 | (q0, 0111, XXXZ) |
| 4 | (q0, 111, XXXXZ) |
| 5 | (q1, 11, XXXZ) |
| 6 | (q1, 1, XXZ) |
| 7 | (q1, λ, XZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `0000111` | `Z` | configuración inicial |
| 1 | q0 | `000111` | `XZ` | 1: 0, Z/XZ |
| 2 | q0 | `00111` | `XXZ` | 2: 0, X/XX |
| 3 | q0 | `0111` | `XXXZ` | 2: 0, X/XX |
| 4 | q0 | `111` | `XXXXZ` | 2: 0, X/XX |
| 5 | q1 | `11` | `XXXZ` | 3: 1, X/λ |
| 6 | q1 | `1` | `XXZ` | 4: 1, X/λ |
| 7 | q1 | λ | `XZ` | 4: 1, X/λ |

Se detiene en (q1, λ, XZ): se consumió la palabra, pero q1 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con 0000111: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-345-rechazada-paso.png)

## Ejercicio 346

**Lenguaje:** $L = \{a^ib^jc^k : i = j \text{ o } j = k\}$.

**Diseño.** El autómata adivina con una transición λ cuál igualdad va a comprobar. **Rama $i = j$** ($q_1$–$q_3$): apila una $A$ por cada $a$ y retira una por cada $b$; al ver $Z$ pasa a $q_3$, que lee las $c$ sin tocar la pila. **Rama $j = k$** ($q_4$–$q_7$): lee las $a$ sin apilar, apila una $B$ por cada $b$ y retira una por cada $c$; al ver $Z$ pasa a $q_7$. Ningún autómata determinista reconoce este lenguaje: hay que elegir la rama antes de leer.

$$\begin{aligned}&Q = \{q0, q1, q2, q3, q4, q5, q6, q7\},\quad \Sigma = \{a, b, c\},\quad \Gamma = \{A, B, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q3, q7\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | λ | Z | q1 | Z |
| 2 | q1 | a | Z | q1 | AZ |
| 3 | q1 | a | A | q1 | AA |
| 4 | q1 | b | A | q2 | λ |
| 5 | q2 | b | A | q2 | λ |
| 6 | q2 | λ | Z | q3 | Z |
| 7 | q1 | λ | Z | q3 | Z |
| 8 | q3 | c | Z | q3 | Z |
| 9 | q0 | λ | Z | q4 | Z |
| 10 | q4 | a | Z | q4 | Z |
| 11 | q4 | λ | Z | q5 | Z |
| 12 | q5 | b | Z | q5 | BZ |
| 13 | q5 | b | B | q5 | BB |
| 14 | q5 | c | B | q6 | λ |
| 15 | q6 | c | B | q6 | λ |
| 16 | q6 | λ | Z | q7 | Z |
| 17 | q5 | λ | Z | q7 | Z |

![Multiple Run de 346 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-346-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| λ | Accept | Accept |
| `aabc` | Accept | Accept |
| `aaaabc` | Accept | Accept |
| `abbbccc` | Accept | Accept |
| `cccccccc` | Accept | Accept |
| `b` | Reject | Reject |
| `aaaacaa` | Reject | Reject |
| `bbbbcca` | Reject | Reject |
| `ccccccb` | Reject | Reject |
| `bbbbccc` | Reject | Reject |

**Paso a paso de `aaaabc` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaaabc` | `Z` | configuración inicial |
| 1 | q4 | `aaaabc` | `Z` | 9: λ, Z/Z |
| 2 | q4 | `aaabc` | `Z` | 10: a, Z/Z |
| 3 | q4 | `aabc` | `Z` | 10: a, Z/Z |
| 4 | q4 | `abc` | `Z` | 10: a, Z/Z |
| 5 | q4 | `bc` | `Z` | 10: a, Z/Z |
| 6 | q5 | `bc` | `Z` | 11: λ, Z/Z |
| 7 | q5 | `c` | `BZ` | 12: b, Z/BZ |
| 8 | q6 | λ | `Z` | 14: c, B/λ |
| 9 | q7 | λ | `Z` | 16: λ, Z/Z |

![JFLAP con aaaabc: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-346-aceptada-paso.png)

**Paso a paso de `bbbbccc` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, bbbbccc, Z) |
| 1 | (q1, bbbbccc, Z), (q4, bbbbccc, Z) |
| 2 | (q3, bbbbccc, Z), (q5, bbbbccc, Z) |
| 3 | (q5, bbbccc, BZ), (q7, bbbbccc, Z) |
| 4 | (q5, bbccc, BBZ) |
| 5 | (q5, bccc, BBBZ) |
| 6 | (q5, ccc, BBBBZ) |
| 7 | (q6, cc, BBBZ) |
| 8 | (q6, c, BBZ) |
| 9 | (q6, λ, BZ) |
| 10 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `bbbbccc` | `Z` | configuración inicial |
| 1 | q4 | `bbbbccc` | `Z` | 9: λ, Z/Z |
| 2 | q5 | `bbbbccc` | `Z` | 11: λ, Z/Z |
| 3 | q5 | `bbbccc` | `BZ` | 12: b, Z/BZ |
| 4 | q5 | `bbccc` | `BBZ` | 13: b, B/BB |
| 5 | q5 | `bccc` | `BBBZ` | 13: b, B/BB |
| 6 | q5 | `ccc` | `BBBBZ` | 13: b, B/BB |
| 7 | q6 | `cc` | `BBBZ` | 14: c, B/λ |
| 8 | q6 | `c` | `BBZ` | 15: c, B/λ |
| 9 | q6 | λ | `BZ` | 15: c, B/λ |

Se detiene en (q6, λ, BZ): se consumió la palabra, pero q6 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con bbbbccc: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-346-rechazada-paso.png)

## Ejercicio 347

**Lenguaje:** cadenas sobre $\{0,1\}$ con el doble de ceros que de unos.

**Diseño.** Sea $d = |w|_0 - 2|w|_1$ en el prefijo leído; la palabra está en $L$ si $d = 0$ al final. La pila guarda $|d|$ con el signo en el símbolo: $P$ si sobran ceros y $N$ si faltan. Un 0 suma 1 (apila $P$ o retira $N$). Un 1 resta 2: con $N$ o $Z$ en la cima apila dos $N$; con $P$ retira una y el estado auxiliar $q_1$ resta la segunda unidad (retira otra $P$, o apila una $N$ si ya no quedaban). Con $Z$ al final ($d = 0$) se acepta en $q_2$.

$$\begin{aligned}&Q = \{q0, q1, q2\},\quad \Sigma = \{0, 1\},\quad \Gamma = \{N, P, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q2\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | 0 | Z | q0 | PZ |
| 2 | q0 | 0 | P | q0 | PP |
| 3 | q0 | 0 | N | q0 | λ |
| 4 | q0 | 1 | Z | q0 | NNZ |
| 5 | q0 | 1 | N | q0 | NNN |
| 6 | q0 | 1 | P | q1 | λ |
| 7 | q1 | λ | P | q0 | λ |
| 8 | q1 | λ | Z | q0 | NZ |
| 9 | q0 | λ | Z | q2 | Z |

![Multiple Run de 347 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-347-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| λ | Accept | Accept |
| `000011` | Accept | Accept |
| `001100` | Accept | Accept |
| `100001` | Accept | Accept |
| `110000` | Accept | Accept |
| `0` | Reject | Reject |
| `011101` | Reject | Reject |
| `0110001` | Reject | Reject |
| `1111111` | Reject | Reject |
| `0100111` | Reject | Reject |

**Paso a paso de `000011` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `000011` | `Z` | configuración inicial |
| 1 | q0 | `00011` | `PZ` | 1: 0, Z/PZ |
| 2 | q0 | `0011` | `PPZ` | 2: 0, P/PP |
| 3 | q0 | `011` | `PPPZ` | 2: 0, P/PP |
| 4 | q0 | `11` | `PPPPZ` | 2: 0, P/PP |
| 5 | q1 | `1` | `PPPZ` | 6: 1, P/λ |
| 6 | q0 | `1` | `PPZ` | 7: λ, P/λ |
| 7 | q1 | λ | `PZ` | 6: 1, P/λ |
| 8 | q0 | λ | `Z` | 7: λ, P/λ |
| 9 | q2 | λ | `Z` | 9: λ, Z/Z |

![JFLAP con 000011: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-347-aceptada-paso.png)

**Paso a paso de `0100111` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, 0100111, Z) |
| 1 | (q0, 100111, PZ), (q2, 0100111, Z) |
| 2 | (q1, 00111, Z) |
| 3 | (q0, 00111, NZ) |
| 4 | (q0, 0111, Z) |
| 5 | (q0, 111, PZ), (q2, 0111, Z) |
| 6 | (q1, 11, Z) |
| 7 | (q0, 11, NZ) |
| 8 | (q0, 1, NNNZ) |
| 9 | (q0, λ, NNNNNZ) |
| 10 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `0100111` | `Z` | configuración inicial |
| 1 | q0 | `100111` | `PZ` | 1: 0, Z/PZ |
| 2 | q1 | `00111` | `Z` | 6: 1, P/λ |
| 3 | q0 | `00111` | `NZ` | 8: λ, Z/NZ |
| 4 | q0 | `0111` | `Z` | 3: 0, N/λ |
| 5 | q0 | `111` | `PZ` | 1: 0, Z/PZ |
| 6 | q1 | `11` | `Z` | 6: 1, P/λ |
| 7 | q0 | `11` | `NZ` | 8: λ, Z/NZ |
| 8 | q0 | `1` | `NNNZ` | 5: 1, N/NNN |
| 9 | q0 | λ | `NNNNNZ` | 5: 1, N/NNN |

Se detiene en (q0, λ, NNNNNZ): se consumió la palabra, pero q0 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con 0100111: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-347-rechazada-paso.png)

## Ejercicio 348

**Lenguaje:** $L = \{w : \text{todo prefijo de } w \text{ tiene al menos tantos 0 como 1}\}$.

**Diseño.** La pila cuenta cuántos ceros sobran: cada 0 apila $X$ y cada 1 retira una. Si llega un 1 con $Z$ en la cima, ese prefijo tiene más unos que ceros y no hay transición: el autómata se bloquea. Como la condición es sobre todos los prefijos, el único estado es final: se acepta toda palabra que se pueda leer completa.

$$\begin{aligned}&Q = \{q0\},\quad \Sigma = \{0, 1\},\quad \Gamma = \{X, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q0\}\end{aligned}$$

Aceptación por **estado final**. Es determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | 0 | Z | q0 | XZ |
| 2 | q0 | 0 | X | q0 | XX |
| 3 | q0 | 1 | X | q0 | λ |

![Multiple Run de 348 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-348-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| λ | Accept | Accept |
| `010000` | Accept | Accept |
| `0100110` | Accept | Accept |
| `00100010` | Accept | Accept |
| `01010101` | Accept | Accept |
| `1` | Reject | Reject |
| `100110` | Reject | Reject |
| `1000101` | Reject | Reject |
| `1111111` | Reject | Reject |
| `0101011` | Reject | Reject |

**Paso a paso de `000001` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `000001` | `Z` | configuración inicial |
| 1 | q0 | `00001` | `XZ` | 1: 0, Z/XZ |
| 2 | q0 | `0001` | `XXZ` | 2: 0, X/XX |
| 3 | q0 | `001` | `XXXZ` | 2: 0, X/XX |
| 4 | q0 | `01` | `XXXXZ` | 2: 0, X/XX |
| 5 | q0 | `1` | `XXXXXZ` | 2: 0, X/XX |
| 6 | q0 | λ | `XXXXZ` | 3: 1, X/λ |

![JFLAP con 000001: a la izquierda, Step by State después de 6 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-348-aceptada-paso.png)

**Paso a paso de `0101011` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, 0101011, Z) |
| 1 | (q0, 101011, XZ) |
| 2 | (q0, 01011, Z) |
| 3 | (q0, 1011, XZ) |
| 4 | (q0, 011, Z) |
| 5 | (q0, 11, XZ) |
| 6 | (q0, 1, Z) |
| 7 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `0101011` | `Z` | configuración inicial |
| 1 | q0 | `101011` | `XZ` | 1: 0, Z/XZ |
| 2 | q0 | `01011` | `Z` | 3: 1, X/λ |
| 3 | q0 | `1011` | `XZ` | 1: 0, Z/XZ |
| 4 | q0 | `011` | `Z` | 3: 1, X/λ |
| 5 | q0 | `11` | `XZ` | 1: 0, Z/XZ |
| 6 | q0 | `1` | `Z` | 3: 1, X/λ |

Se detiene en (q0, 1, Z): no hay ninguna transición desde q0 que lea `1` (o λ) con `Z` en el tope, así que la palabra no se consume completa.

![JFLAP con 0101011: a la izquierda, Step by State después de 6 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-348-rechazada-paso.png)

## Ejercicio 349

**Lenguaje:** $L = \{a^nb^mc^{n+m} : n, m \ge 0\}$.

**Diseño.** Se apila una $X$ por cada $a$ ($q_0$) y por cada $b$ ($q_1$); cada $c$ retira una ($q_2$). Las transiciones λ pasan de una zona a la siguiente sin tocar la pila. Al ver $Z$ se acepta en $q_3$.

$$\begin{aligned}&Q = \{q0, q1, q2, q3\},\quad \Sigma = \{a, b, c\},\quad \Gamma = \{X, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q3\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | XZ |
| 2 | q0 | a | X | q0 | XX |
| 3 | q0 | λ | Z | q1 | Z |
| 4 | q0 | λ | X | q1 | X |
| 5 | q1 | b | Z | q1 | XZ |
| 6 | q1 | b | X | q1 | XX |
| 7 | q1 | λ | Z | q2 | Z |
| 8 | q1 | λ | X | q2 | X |
| 9 | q2 | c | X | q2 | λ |
| 10 | q2 | λ | Z | q3 | Z |

![Multiple Run de 349 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-349-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| λ | Accept | Accept |
| `abcc` | Accept | Accept |
| `aabccc` | Accept | Accept |
| `aaaacccc` | Accept | Accept |
| `bbbbcccc` | Accept | Accept |
| `a` | Reject | Reject |
| `aaaaaca` | Reject | Reject |
| `bbbbbcb` | Reject | Reject |
| `ccccccc` | Reject | Reject |
| `bbbbccc` | Reject | Reject |

**Paso a paso de `aabccc` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aabccc` | `Z` | configuración inicial |
| 1 | q0 | `abccc` | `XZ` | 1: a, Z/XZ |
| 2 | q0 | `bccc` | `XXZ` | 2: a, X/XX |
| 3 | q1 | `bccc` | `XXZ` | 4: λ, X/X |
| 4 | q1 | `ccc` | `XXXZ` | 6: b, X/XX |
| 5 | q2 | `ccc` | `XXXZ` | 8: λ, X/X |
| 6 | q2 | `cc` | `XXZ` | 9: c, X/λ |
| 7 | q2 | `c` | `XZ` | 9: c, X/λ |
| 8 | q2 | λ | `Z` | 9: c, X/λ |
| 9 | q3 | λ | `Z` | 10: λ, Z/Z |

![JFLAP con aabccc: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-349-aceptada-paso.png)

**Paso a paso de `bbbbccc` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, bbbbccc, Z) |
| 1 | (q1, bbbbccc, Z) |
| 2 | (q1, bbbccc, XZ), (q2, bbbbccc, Z) |
| 3 | (q1, bbccc, XXZ), (q2, bbbccc, XZ), (q3, bbbbccc, Z) |
| 4 | (q1, bccc, XXXZ), (q2, bbccc, XXZ) |
| 5 | (q1, ccc, XXXXZ), (q2, bccc, XXXZ) |
| 6 | (q2, ccc, XXXXZ) |
| 7 | (q2, cc, XXXZ) |
| 8 | (q2, c, XXZ) |
| 9 | (q2, λ, XZ) |
| 10 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `bbbbccc` | `Z` | configuración inicial |
| 1 | q1 | `bbbbccc` | `Z` | 3: λ, Z/Z |
| 2 | q1 | `bbbccc` | `XZ` | 5: b, Z/XZ |
| 3 | q1 | `bbccc` | `XXZ` | 6: b, X/XX |
| 4 | q1 | `bccc` | `XXXZ` | 6: b, X/XX |
| 5 | q1 | `ccc` | `XXXXZ` | 6: b, X/XX |
| 6 | q2 | `ccc` | `XXXXZ` | 8: λ, X/X |
| 7 | q2 | `cc` | `XXXZ` | 9: c, X/λ |
| 8 | q2 | `c` | `XXZ` | 9: c, X/λ |
| 9 | q2 | λ | `XZ` | 9: c, X/λ |

Se detiene en (q2, λ, XZ): se consumió la palabra, pero q2 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con bbbbccc: a la izquierda, Step by State después de 9 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-349-rechazada-paso.png)

## Ejercicio 350b

**Lenguaje:** $L = \{\omega_1\omega_2 : |\omega_1| = |\omega_2|,\ \omega_1 \ne \omega_2^R\}$.

**Diseño.** Con mitades de la misma longitud, $\omega_1 = \omega_2^R$ equivale a que $w$ sea un palíndromo de longitud par; $L$ son las palabras de longitud par que no son palíndromos. El autómata apila la primera mitad ($p_0$), adivina la mitad con una transición λ a $p_1$ y compara cada símbolo con la cima; al primer desacuerdo pasa a $p_2$, donde sólo retira un símbolo por cada símbolo leído. Acepta en $p_3$ si llegó al fondo después de un desacuerdo. (Con la lectura literal del enunciado, sin igualdad de longitudes, $L = \Sigma^+$; ver la Tarea 5.)

$$\begin{aligned}&Q = \{p0, p1, p2, p3\},\quad \Sigma = \{0, 1\},\quad \Gamma = \{0, 1, Z\},\\ &q_0 = p0,\quad Z_0 = Z,\quad F = \{p3\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | p0 | 0 | Z | p0 | 0Z |
| 2 | p0 | 0 | 0 | p0 | 00 |
| 3 | p0 | 0 | 1 | p0 | 01 |
| 4 | p0 | 1 | Z | p0 | 1Z |
| 5 | p0 | 1 | 0 | p0 | 10 |
| 6 | p0 | 1 | 1 | p0 | 11 |
| 7 | p0 | λ | Z | p1 | Z |
| 8 | p0 | λ | 0 | p1 | 0 |
| 9 | p0 | λ | 1 | p1 | 1 |
| 10 | p1 | 0 | 0 | p1 | λ |
| 11 | p1 | 1 | 1 | p1 | λ |
| 12 | p1 | 0 | 1 | p2 | λ |
| 13 | p1 | 1 | 0 | p2 | λ |
| 14 | p2 | 0 | 0 | p2 | λ |
| 15 | p2 | 0 | 1 | p2 | λ |
| 16 | p2 | 1 | 0 | p2 | λ |
| 17 | p2 | 1 | 1 | p2 | λ |
| 18 | p2 | λ | Z | p3 | Z |

![Multiple Run de 350b en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-350b-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `01` | Accept | Accept |
| `00001000` | Accept | Accept |
| `01011001` | Accept | Accept |
| `10101101` | Accept | Accept |
| `11111110` | Accept | Accept |
| `0` | Reject | Reject |
| `0000101` | Reject | Reject |
| `1000001` | Reject | Reject |
| `1111110` | Reject | Reject |
| `1111111` | Reject | Reject |

**Paso a paso de `000001` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | p0 | `000001` | `Z` | configuración inicial |
| 1 | p0 | `00001` | `0Z` | 1: 0, Z/0Z |
| 2 | p0 | `0001` | `00Z` | 2: 0, 0/00 |
| 3 | p0 | `001` | `000Z` | 2: 0, 0/00 |
| 4 | p1 | `001` | `000Z` | 8: λ, 0/0 |
| 5 | p1 | `01` | `00Z` | 10: 0, 0/λ |
| 6 | p1 | `1` | `0Z` | 10: 0, 0/λ |
| 7 | p2 | λ | `Z` | 13: 1, 0/λ |
| 8 | p3 | λ | `Z` | 18: λ, Z/Z |

![JFLAP con 000001: a la izquierda, Step by State después de 8 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-350b-aceptada-paso.png)

**Paso a paso de `1111111` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (p0, 1111111, Z) |
| 1 | (p0, 111111, 1Z), (p1, 1111111, Z) |
| 2 | (p0, 11111, 11Z), (p1, 111111, 1Z) |
| 3 | (p0, 1111, 111Z), (p1, 11111, 11Z), (p1, 11111, Z) |
| 4 | (p0, 111, 1111Z), (p1, 1111, 111Z), (p1, 1111, 1Z) |
| 5 | (p0, 11, 11111Z), (p1, 111, 1111Z), (p1, 111, 11Z), (p1, 111, Z) |
| 6 | (p0, 1, 111111Z), (p1, 11, 11111Z), (p1, 11, 111Z), (p1, 11, 1Z) |
| 7 | (p0, λ, 1111111Z), (p1, 1, 111111Z), (p1, 1, 1111Z), (p1, 1, 11Z), (p1, 1, Z) |
| 8 | (p1, λ, 1111111Z), (p1, λ, 11111Z), (p1, λ, 111Z), (p1, λ, 1Z) |
| 9 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | p0 | `1111111` | `Z` | configuración inicial |
| 1 | p0 | `111111` | `1Z` | 4: 1, Z/1Z |
| 2 | p0 | `11111` | `11Z` | 6: 1, 1/11 |
| 3 | p0 | `1111` | `111Z` | 6: 1, 1/11 |
| 4 | p0 | `111` | `1111Z` | 6: 1, 1/11 |
| 5 | p0 | `11` | `11111Z` | 6: 1, 1/11 |
| 6 | p0 | `1` | `111111Z` | 6: 1, 1/11 |
| 7 | p0 | λ | `1111111Z` | 6: 1, 1/11 |

Se detiene en (p0, λ, 1111111Z): se consumió la palabra, pero p0 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con 1111111: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-350b-rechazada-paso.png)

## Ejercicio 351

**Lenguaje:** $L = \{ab(ab)^nb(ba)^n : n \ge 0\}$.

**Diseño.** Se lee el prefijo $ab$ ($q_0 \to q_1 \to q_2$). Cada bloque $ab$ apila una $X$ ($q_2 \to q_3 \to q_2$). La $b$ central lleva a $q_4$. Cada bloque $ba$ retira una $X$ ($q_4 \to q_5 \to q_4$). Al ver $Z$ en $q_4$ los bloques coinciden y se acepta en $q_6$.

$$\begin{aligned}&Q = \{q0, q1, q2, q3, q4, q5, q6\},\quad \Sigma = \{a, b\},\quad \Gamma = \{X, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q6\}\end{aligned}$$

Aceptación por **estado final**. Es determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q1 | Z |
| 2 | q1 | b | Z | q2 | Z |
| 3 | q2 | a | Z | q3 | XZ |
| 4 | q2 | a | X | q3 | XX |
| 5 | q3 | b | X | q2 | X |
| 6 | q2 | b | Z | q4 | Z |
| 7 | q2 | b | X | q4 | X |
| 8 | q4 | b | X | q5 | X |
| 9 | q5 | a | X | q4 | λ |
| 10 | q4 | λ | Z | q6 | Z |

![Multiple Run de 351 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-351-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `abb` | Accept | Accept |
| `ababbba` | Accept | Accept |
| `abababbbaba` | Accept | Accept |
| `ababababbbababa` | Accept | Accept |
| `abababababbbabababa` | Accept | Accept |
| `a` | Reject | Reject |
| `ababba` | Reject | Reject |
| `abababa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `abababb` | Reject | Reject |

**Paso a paso de `ababbba` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `ababbba` | `Z` | configuración inicial |
| 1 | q1 | `babbba` | `Z` | 1: a, Z/Z |
| 2 | q2 | `abbba` | `Z` | 2: b, Z/Z |
| 3 | q3 | `bbba` | `XZ` | 3: a, Z/XZ |
| 4 | q2 | `bba` | `XZ` | 5: b, X/X |
| 5 | q4 | `ba` | `XZ` | 7: b, X/X |
| 6 | q5 | `a` | `XZ` | 8: b, X/X |
| 7 | q4 | λ | `Z` | 9: a, X/λ |
| 8 | q6 | λ | `Z` | 10: λ, Z/Z |

![JFLAP con ababbba: a la izquierda, Step by State después de 8 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-351-aceptada-paso.png)

**Paso a paso de `abababb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, abababb, Z) |
| 1 | (q1, bababb, Z) |
| 2 | (q2, ababb, Z) |
| 3 | (q3, babb, XZ) |
| 4 | (q2, abb, XZ) |
| 5 | (q3, bb, XXZ) |
| 6 | (q2, b, XXZ) |
| 7 | (q4, λ, XXZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `abababb` | `Z` | configuración inicial |
| 1 | q1 | `bababb` | `Z` | 1: a, Z/Z |
| 2 | q2 | `ababb` | `Z` | 2: b, Z/Z |
| 3 | q3 | `babb` | `XZ` | 3: a, Z/XZ |
| 4 | q2 | `abb` | `XZ` | 5: b, X/X |
| 5 | q3 | `bb` | `XXZ` | 4: a, X/XX |
| 6 | q2 | `b` | `XXZ` | 5: b, X/X |
| 7 | q4 | λ | `XXZ` | 7: b, X/X |

Se detiene en (q4, λ, XXZ): se consumió la palabra, pero q4 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con abababb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-351-rechazada-paso.png)

## Ejercicio 357

**Lenguaje:** $L = \{a^nb^ma^n : m, n \ge 1\}$, por pila vacía.

**Diseño.** Se apila una $A$ por cada $a$ inicial; las $b$ no cambian la pila pero exigen una $A$ en la cima (así $n \ge 1$); cada $a$ final retira una $A$. Cuando queda $Z$, la transición $\lambda, Z/\lambda$ vacía la pila.

$$\begin{aligned}&Q = \{q0, q1, q2\},\quad \Sigma = \{a, b\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \varnothing\end{aligned}$$

Aceptación por **pila vacía**. Es determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AZ |
| 2 | q0 | a | A | q0 | AA |
| 3 | q0 | b | A | q1 | A |
| 4 | q1 | b | A | q1 | A |
| 5 | q1 | a | A | q2 | λ |
| 6 | q2 | a | A | q2 | λ |
| 7 | q2 | λ | Z | q2 | λ |

![Multiple Run de 357 en JFLAP (aceptación por pila vacía).](../../evidencias/practica6/jflap/lista5-357-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `aba` | Accept | Accept |
| `abbba` | Accept | Accept |
| `aaabaaa` | Accept | Accept |
| `abbbbba` | Accept | Accept |
| `abbbbbba` | Accept | Accept |
| `a` | Reject | Reject |
| `abbaaa` | Reject | Reject |
| `ababbaa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `abbbbbb` | Reject | Reject |

**Paso a paso de `aabbaa` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aabbaa` | `Z` | configuración inicial |
| 1 | q0 | `abbaa` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `bbaa` | `AAZ` | 2: a, A/AA |
| 3 | q1 | `baa` | `AAZ` | 3: b, A/A |
| 4 | q1 | `aa` | `AAZ` | 4: b, A/A |
| 5 | q2 | `a` | `AZ` | 5: a, A/λ |
| 6 | q2 | λ | `Z` | 6: a, A/λ |
| 7 | q2 | λ | λ | 7: λ, Z/λ |

![JFLAP con aabbaa: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-357-aceptada-paso.png)

**Paso a paso de `abbbbbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, abbbbbb, Z) |
| 1 | (q0, bbbbbb, AZ) |
| 2 | (q1, bbbbb, AZ) |
| 3 | (q1, bbbb, AZ) |
| 4 | (q1, bbb, AZ) |
| 5 | (q1, bb, AZ) |
| 6 | (q1, b, AZ) |
| 7 | (q1, λ, AZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `abbbbbb` | `Z` | configuración inicial |
| 1 | q0 | `bbbbbb` | `AZ` | 1: a, Z/AZ |
| 2 | q1 | `bbbbb` | `AZ` | 3: b, A/A |
| 3 | q1 | `bbbb` | `AZ` | 4: b, A/A |
| 4 | q1 | `bbb` | `AZ` | 4: b, A/A |
| 5 | q1 | `bb` | `AZ` | 4: b, A/A |
| 6 | q1 | `b` | `AZ` | 4: b, A/A |
| 7 | q1 | λ | `AZ` | 4: b, A/A |

Se detiene en (q1, λ, AZ): se consumió la palabra, pero la pila no quedó vacía (`AZ`) y no queda ninguna transición λ aplicable.

![JFLAP con abbbbbb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-357-rechazada-paso.png)

## Ejercicio 358

**Lenguaje:** $L = \{a^nb^{2n} : n \ge 1\}$, por pila vacía.

**Diseño.** Cada $a$ apila dos $A$ y cada $b$ retira una. Al ver $Z$ después de las $b$ se vacía la pila.

$$\begin{aligned}&Q = \{q0, q1\},\quad \Sigma = \{a, b\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \varnothing\end{aligned}$$

Aceptación por **pila vacía**. Es determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AAZ |
| 2 | q0 | a | A | q0 | AAA |
| 3 | q0 | b | A | q1 | λ |
| 4 | q1 | b | A | q1 | λ |
| 5 | q1 | λ | Z | q1 | λ |

![Multiple Run de 358 en JFLAP (aceptación por pila vacía).](../../evidencias/practica6/jflap/lista5-358-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `abb` | Accept | Accept |
| `aabbbb` | Accept | Accept |
| `aaabbbbbb` | Accept | Accept |
| `aaaabbbbbbbb` | Accept | Accept |
| `aaaaabbbbbbbbbb` | Accept | Accept |
| `a` | Reject | Reject |
| `ababbb` | Reject | Reject |
| `ababbaa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `aaabbbb` | Reject | Reject |

**Paso a paso de `aabbbb` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aabbbb` | `Z` | configuración inicial |
| 1 | q0 | `abbbb` | `AAZ` | 1: a, Z/AAZ |
| 2 | q0 | `bbbb` | `AAAAZ` | 2: a, A/AAA |
| 3 | q1 | `bbb` | `AAAZ` | 3: b, A/λ |
| 4 | q1 | `bb` | `AAZ` | 4: b, A/λ |
| 5 | q1 | `b` | `AZ` | 4: b, A/λ |
| 6 | q1 | λ | `Z` | 4: b, A/λ |
| 7 | q1 | λ | λ | 5: λ, Z/λ |

![JFLAP con aabbbb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-358-aceptada-paso.png)

**Paso a paso de `aaabbbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, aaabbbb, Z) |
| 1 | (q0, aabbbb, AAZ) |
| 2 | (q0, abbbb, AAAAZ) |
| 3 | (q0, bbbb, AAAAAAZ) |
| 4 | (q1, bbb, AAAAAZ) |
| 5 | (q1, bb, AAAAZ) |
| 6 | (q1, b, AAAZ) |
| 7 | (q1, λ, AAZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaabbbb` | `Z` | configuración inicial |
| 1 | q0 | `aabbbb` | `AAZ` | 1: a, Z/AAZ |
| 2 | q0 | `abbbb` | `AAAAZ` | 2: a, A/AAA |
| 3 | q0 | `bbbb` | `AAAAAAZ` | 2: a, A/AAA |
| 4 | q1 | `bbb` | `AAAAAZ` | 3: b, A/λ |
| 5 | q1 | `bb` | `AAAAZ` | 4: b, A/λ |
| 6 | q1 | `b` | `AAAZ` | 4: b, A/λ |
| 7 | q1 | λ | `AAZ` | 4: b, A/λ |

Se detiene en (q1, λ, AAZ): se consumió la palabra, pero la pila no quedó vacía (`AAZ`) y no queda ninguna transición λ aplicable.

![JFLAP con aaabbbb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-358-rechazada-paso.png)

## Ejercicio 359

**Lenguaje:** $L = \{a^mb^mc^n : m, n \ge 1\}$, por pila vacía.

**Diseño.** Se comparan las $a$ con las $b$ como en $a^mb^m$; luego se leen las $c$ (al menos una) sin tocar la pila y al final $\lambda, Z/\lambda$ la vacía.

$$\begin{aligned}&Q = \{q0, q1, q2, q3\},\quad \Sigma = \{a, b, c\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \varnothing\end{aligned}$$

Aceptación por **pila vacía**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AZ |
| 2 | q0 | a | A | q0 | AA |
| 3 | q0 | b | A | q1 | λ |
| 4 | q1 | b | A | q1 | λ |
| 5 | q1 | c | Z | q2 | Z |
| 6 | q2 | c | Z | q2 | Z |
| 7 | q2 | λ | Z | q3 | λ |

![Multiple Run de 359 en JFLAP (aceptación por pila vacía).](../../evidencias/practica6/jflap/lista5-359-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `abc` | Accept | Accept |
| `abccc` | Accept | Accept |
| `aaabbbc` | Accept | Accept |
| `abccccc` | Accept | Accept |
| `abcccccc` | Accept | Accept |
| `a` | Reject | Reject |
| `aaaaaba` | Reject | Reject |
| `bbbbbcc` | Reject | Reject |
| `ccccccc` | Reject | Reject |
| `aaaabbb` | Reject | Reject |

**Paso a paso de `aabbcc` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aabbcc` | `Z` | configuración inicial |
| 1 | q0 | `abbcc` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `bbcc` | `AAZ` | 2: a, A/AA |
| 3 | q1 | `bcc` | `AZ` | 3: b, A/λ |
| 4 | q1 | `cc` | `Z` | 4: b, A/λ |
| 5 | q2 | `c` | `Z` | 5: c, Z/Z |
| 6 | q2 | λ | `Z` | 6: c, Z/Z |
| 7 | q3 | λ | λ | 7: λ, Z/λ |

![JFLAP con aabbcc: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-359-aceptada-paso.png)

**Paso a paso de `aaaabbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, aaaabbb, Z) |
| 1 | (q0, aaabbb, AZ) |
| 2 | (q0, aabbb, AAZ) |
| 3 | (q0, abbb, AAAZ) |
| 4 | (q0, bbb, AAAAZ) |
| 5 | (q1, bb, AAAZ) |
| 6 | (q1, b, AAZ) |
| 7 | (q1, λ, AZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaaabbb` | `Z` | configuración inicial |
| 1 | q0 | `aaabbb` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `aabbb` | `AAZ` | 2: a, A/AA |
| 3 | q0 | `abbb` | `AAAZ` | 2: a, A/AA |
| 4 | q0 | `bbb` | `AAAAZ` | 2: a, A/AA |
| 5 | q1 | `bb` | `AAAZ` | 3: b, A/λ |
| 6 | q1 | `b` | `AAZ` | 4: b, A/λ |
| 7 | q1 | λ | `AZ` | 4: b, A/λ |

Se detiene en (q1, λ, AZ): se consumió la palabra, pero la pila no quedó vacía (`AZ`) y no queda ninguna transición λ aplicable.

![JFLAP con aaaabbb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-359-rechazada-paso.png)

## Ejercicio 360

**Lenguaje:** $L = \{a^nb^ma^n : m, n \ge 1\}$, por estado final.

**Diseño.** El mismo autómata de 357, pero al ver $Z$ en $q_2$ pasa al estado final $q_3$ sin vaciar la pila.

$$\begin{aligned}&Q = \{q0, q1, q2, q3\},\quad \Sigma = \{a, b\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q3\}\end{aligned}$$

Aceptación por **estado final**. Es determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AZ |
| 2 | q0 | a | A | q0 | AA |
| 3 | q0 | b | A | q1 | A |
| 4 | q1 | b | A | q1 | A |
| 5 | q1 | a | A | q2 | λ |
| 6 | q2 | a | A | q2 | λ |
| 7 | q2 | λ | Z | q3 | Z |

![Multiple Run de 360 en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-360-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `aba` | Accept | Accept |
| `abbba` | Accept | Accept |
| `aaabaaa` | Accept | Accept |
| `abbbbba` | Accept | Accept |
| `abbbbbba` | Accept | Accept |
| `a` | Reject | Reject |
| `abbaaa` | Reject | Reject |
| `ababbaa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `abbbbbb` | Reject | Reject |

**Paso a paso de `aabbaa` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aabbaa` | `Z` | configuración inicial |
| 1 | q0 | `abbaa` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `bbaa` | `AAZ` | 2: a, A/AA |
| 3 | q1 | `baa` | `AAZ` | 3: b, A/A |
| 4 | q1 | `aa` | `AAZ` | 4: b, A/A |
| 5 | q2 | `a` | `AZ` | 5: a, A/λ |
| 6 | q2 | λ | `Z` | 6: a, A/λ |
| 7 | q3 | λ | `Z` | 7: λ, Z/Z |

![JFLAP con aabbaa: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-360-aceptada-paso.png)

**Paso a paso de `abbbbbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, abbbbbb, Z) |
| 1 | (q0, bbbbbb, AZ) |
| 2 | (q1, bbbbb, AZ) |
| 3 | (q1, bbbb, AZ) |
| 4 | (q1, bbb, AZ) |
| 5 | (q1, bb, AZ) |
| 6 | (q1, b, AZ) |
| 7 | (q1, λ, AZ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `abbbbbb` | `Z` | configuración inicial |
| 1 | q0 | `bbbbbb` | `AZ` | 1: a, Z/AZ |
| 2 | q1 | `bbbbb` | `AZ` | 3: b, A/A |
| 3 | q1 | `bbbb` | `AZ` | 4: b, A/A |
| 4 | q1 | `bbb` | `AZ` | 4: b, A/A |
| 5 | q1 | `bb` | `AZ` | 4: b, A/A |
| 6 | q1 | `b` | `AZ` | 4: b, A/A |
| 7 | q1 | λ | `AZ` | 4: b, A/A |

Se detiene en (q1, λ, AZ): se consumió la palabra, pero q1 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con abbbbbb: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-360-rechazada-paso.png)

## Ejercicio 361b

**Lenguaje:** $L = \{a^mb^n : n < m\}$, por pila vacía.

**Diseño.** Se apila una $A$ por cada $a$ y cada $b$ retira una. Al terminar debe quedar al menos una $A$: la transición $\lambda, A/\lambda$ a $q_2$ exige ver una $A$ en la cima, y en $q_2$ se vacía el resto de la pila.

$$\begin{aligned}&Q = \{q0, q1, q2\},\quad \Sigma = \{a, b\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \varnothing\end{aligned}$$

Aceptación por **pila vacía**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AZ |
| 2 | q0 | a | A | q0 | AA |
| 3 | q0 | b | A | q1 | λ |
| 4 | q1 | b | A | q1 | λ |
| 5 | q0 | λ | A | q2 | λ |
| 6 | q1 | λ | A | q2 | λ |
| 7 | q2 | λ | A | q2 | λ |
| 8 | q2 | λ | Z | q2 | λ |

![Multiple Run de 361b en JFLAP (aceptación por pila vacía).](../../evidencias/practica6/jflap/lista5-361b-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `a` | Accept | Accept |
| `aaab` | Accept | Accept |
| `aaaaab` | Accept | Accept |
| `aaaaabb` | Accept | Accept |
| `aaaaabbb` | Accept | Accept |
| `b` | Reject | Reject |
| `abbbba` | Reject | Reject |
| `abbaaaa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `aaabbb` | Reject | Reject |

**Paso a paso de `aaaaab` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaaaab` | `Z` | configuración inicial |
| 1 | q0 | `aaaab` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `aaab` | `AAZ` | 2: a, A/AA |
| 3 | q0 | `aab` | `AAAZ` | 2: a, A/AA |
| 4 | q0 | `ab` | `AAAAZ` | 2: a, A/AA |
| 5 | q0 | `b` | `AAAAAZ` | 2: a, A/AA |
| 6 | q1 | λ | `AAAAZ` | 3: b, A/λ |
| 7 | q2 | λ | `AAAZ` | 6: λ, A/λ |
| 8 | q2 | λ | `AAZ` | 7: λ, A/λ |
| 9 | q2 | λ | `AZ` | 7: λ, A/λ |
| 10 | q2 | λ | `Z` | 7: λ, A/λ |
| 11 | q2 | λ | λ | 8: λ, Z/λ |

![JFLAP con aaaaab: a la izquierda, Step by State después de 11 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-361b-aceptada-paso.png)

**Paso a paso de `aaabbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, aaabbb, Z) |
| 1 | (q0, aabbb, AZ) |
| 2 | (q0, abbb, AAZ), (q2, aabbb, Z) |
| 3 | (q0, bbb, AAAZ), (q2, abbb, AZ), (q2, aabbb, λ) |
| 4 | (q1, bb, AAZ), (q2, bbb, AAZ), (q2, abbb, Z) |
| 5 | (q1, b, AZ), (q2, bb, AZ), (q2, bbb, AZ), (q2, abbb, λ) |
| 6 | (q1, λ, Z), (q2, b, Z), (q2, bb, Z), (q2, bbb, Z) |
| 7 | (q2, b, λ), (q2, bb, λ), (q2, bbb, λ) |
| 8 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaabbb` | `Z` | configuración inicial |
| 1 | q0 | `aabbb` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `abbb` | `AAZ` | 2: a, A/AA |
| 3 | q0 | `bbb` | `AAAZ` | 2: a, A/AA |
| 4 | q1 | `bb` | `AAZ` | 3: b, A/λ |
| 5 | q1 | `b` | `AZ` | 4: b, A/λ |
| 6 | q1 | λ | `Z` | 4: b, A/λ |

Se detiene en (q1, λ, Z): se consumió la palabra, pero la pila no quedó vacía (`Z`) y no queda ninguna transición λ aplicable.

![JFLAP con aaabbb: a la izquierda, Step by State después de 6 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-361b-rechazada-paso.png)

## Ejercicio 361c

**Lenguaje:** $L = \{a^mb^n : n < m\}$, por estado final.

**Diseño.** Igual que 361b, pero con $\lambda, A/A$ al estado final $q_2$ cuando todavía queda una $A$.

$$\begin{aligned}&Q = \{q0, q1, q2\},\quad \Sigma = \{a, b\},\quad \Gamma = \{A, Z\},\\ &q_0 = q0,\quad Z_0 = Z,\quad F = \{q2\}\end{aligned}$$

Aceptación por **estado final**. Es no determinista.

| # | Origen | Lee | Retira | Destino | Apila |
|---:|---|---|---|---|---|
| 1 | q0 | a | Z | q0 | AZ |
| 2 | q0 | a | A | q0 | AA |
| 3 | q0 | b | A | q1 | λ |
| 4 | q1 | b | A | q1 | λ |
| 5 | q0 | λ | A | q2 | A |
| 6 | q1 | λ | A | q2 | A |

![Multiple Run de 361c en JFLAP (aceptación por estado final).](../../evidencias/practica6/jflap/lista5-361c-multiple.png)

| Cadena | Software | JFLAP |
|---|---|---|
| `a` | Accept | Accept |
| `aaab` | Accept | Accept |
| `aaaaab` | Accept | Accept |
| `aaaaabb` | Accept | Accept |
| `aaaaabbb` | Accept | Accept |
| `b` | Reject | Reject |
| `abbbba` | Reject | Reject |
| `abbaaaa` | Reject | Reject |
| `bbbbbbb` | Reject | Reject |
| `aaabbb` | Reject | Reject |

**Paso a paso de `aaaaab` (aceptada).** Recorrido que acepta, calculado por el software:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaaaab` | `Z` | configuración inicial |
| 1 | q0 | `aaaab` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `aaab` | `AAZ` | 2: a, A/AA |
| 3 | q0 | `aab` | `AAAZ` | 2: a, A/AA |
| 4 | q0 | `ab` | `AAAAZ` | 2: a, A/AA |
| 5 | q0 | `b` | `AAAAAZ` | 2: a, A/AA |
| 6 | q1 | λ | `AAAAZ` | 3: b, A/λ |
| 7 | q2 | λ | `AAAAZ` | 6: λ, A/A |

![JFLAP con aaaaab: a la izquierda, Step by State después de 7 pasos; a la derecha, Trace de la configuración que acepta.](../../evidencias/practica6/jflap/lista5-361c-aceptada-paso.png)

**Paso a paso de `aaabbb` (rechazada).** Todas las ramas, paso por paso (cada configuración aparece una sola vez):

| Paso | Configuraciones activas (estado, pendiente, pila) |
|---:|---|
| 0 | (q0, aaabbb, Z) |
| 1 | (q0, aabbb, AZ) |
| 2 | (q0, abbb, AAZ), (q2, aabbb, AZ) |
| 3 | (q0, bbb, AAAZ), (q2, abbb, AAZ) |
| 4 | (q1, bb, AAZ), (q2, bbb, AAAZ) |
| 5 | (q1, b, AZ), (q2, bb, AAZ) |
| 6 | (q1, λ, Z), (q2, b, AZ) |
| 7 | ninguna |

El recorrido que más avanza en la entrada:

| Paso | Estado | Entrada pendiente | Pila (tope a la izquierda) | Transición |
|---:|---|---|---|---|
| 0 | q0 | `aaabbb` | `Z` | configuración inicial |
| 1 | q0 | `aabbb` | `AZ` | 1: a, Z/AZ |
| 2 | q0 | `abbb` | `AAZ` | 2: a, A/AA |
| 3 | q0 | `bbb` | `AAAZ` | 2: a, A/AA |
| 4 | q1 | `bb` | `AAZ` | 3: b, A/λ |
| 5 | q1 | `b` | `AZ` | 4: b, A/λ |
| 6 | q1 | λ | `Z` | 4: b, A/λ |

Se detiene en (q1, λ, Z): se consumió la palabra, pero q1 no es estado final y no queda ninguna transición λ aplicable.

![JFLAP con aaabbb: a la izquierda, Step by State después de 6 pasos; a la derecha, Trace del recorrido que más avanza.](../../evidencias/practica6/jflap/lista5-361c-rechazada-paso.png)

## Reproducir

```bash
python3 herramientas/p6_pilas.py              # verifica los autómatas y reescribe este documento
python3 herramientas/p6_pilas.py --capturar   # además, vuelve a tomar las capturas de JFLAP
```

Las respuestas de JFLAP quedan en `tests/datos/jflap_p6.json`; `tests/test_pila_jflap.py` comprueba que el software da lo mismo.
