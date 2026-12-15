# Ejercicio 2. Máquina de Turing universal en JFLAP

Una máquina de Turing universal (MTU) es una sola máquina U que recibe en su cinta la descripción ⟨M⟩ de otra máquina y una entrada w, y se comporta como M sobre w: acepta si M acepta, se detiene sin aceptar si M se detiene sin aceptar y no se detiene si M no se detiene (Hopcroft et al., 2007, §9.2.3; Sipser, 2012, §4.2).

## 2.1. Las dos MTU de JFLAP y la que se eligió

Se probaron en JFLAP 7.1 las dos máquinas del enunciado. Las corridas se hicieron con el simulador de JFLAP (`TMSimulator`), sin abrir la ventana, con `herramientas/capturas-jflap/CorrerTM.java`. Las capturas son de la ventana de JFLAP (*Input → Step*).

| | lyhng/universal-tm (CS 154, 2018) | rcopstein/universal-turing-machine (Copstein y Melo, 2016) |
|---|---|---|
| Cintas | Una, con bloques de construcción (10 bloques en el primer nivel) | Cuatro, sin bloques |
| Formato | w primero; reglas «D origen 0 lee 0 destino 0 escribe 0 movimiento» en unos; F y los estados de aceptación (láminas 198–202) | ⟨M⟩, 111 y w; reglas en ceros con 1 entre campos y 11 entre reglas (lámina 196) |
| ¿Abre en JFLAP 7.1? | Sí. Con w = ab escribe A después de 4654 pasos, como en la lámina 208 | **No**: JFLAP 7.1 lanza `ClassCastException` al leer sus estados guardados como bloques |
| Resultado | U escribe A o R bajo la cabeza; sus estados accept y reject son los dos finales | Se detiene en M5 (final) o en C6 |
| Movimiento S | No | No (000 se interpreta como R) |
| Blanco | Sí (código 1) | No tiene código |
| ¿Coincide con M? | Sí en las 18 simulaciones de este ejercicio (sección 2.5) | No: falla en 878 de 2000 corridas al azar (documento de correcciones) |

**Elección: la MTU de Copstein y Melo, corregida.** Es la que indicó el profesor como punto de partida; el archivo es `automatas/practica9/mtu/mtu-corregida.jff`. El documento [Correcciones a la MTU de Copstein y Melo](03-correcciones-mtu.md) explica sus siete errores de comportamiento, cómo se corrigió cada uno y por qué. Después de las correcciones, coincide con la máquina ordinaria en 893 corridas de doce máquinas de la Lista 7 y en 2000 corridas de máquinas al azar.

Las razones para quedarse con ella:

- Con cuatro cintas, cada parte de la simulación tiene su lugar: la cinta 1 es el programa, la 2 la cinta de M, la 3 el estado de M y la 4 un espacio de trabajo. En una sola cinta, como en la de lyhng, todo eso se intercala con marcas.
- La codificación es la de Hopcroft (y la de la lámina 27), salvo el orden de dos campos.
- Admite el movimiento S.
- Es la misma MTU que importa el software en el Ejercicio 3.

En contra, hay que considerar que la de lyhng funciona sin modificaciones en JFLAP 7.1 y que su formato lleva la lista de estados de aceptación. La de Copstein y Melo, en cambio, obliga a numerar el estado de aceptación como q₂.

## 2.2. Esquema de codificación

| Elemento | Código |
|---|---|
| Estados | $q_1$ es el inicial y $q_2$ el de aceptación (si M tiene varios, se funden en $q_2$); los demás, $q_3, q_4, \ldots$, en el orden en que aparecen. $q_i \mapsto 0^i$. |
| Símbolos de cinta | $X_3$ = □ (como en Hopcroft). Los de Σ (primero 0 y 1, si están) y después el resto de Γ ocupan $X_1, X_2, X_4, X_5, \ldots$ $X_j \mapsto 0^j$. |
| Movimientos | L = 0, R = 00, S = 000. |
| Una regla | $\delta(q_i, X_j) = (q_k, X_l, D)$ se escribe $0^i\,1\,0^j\,1\,0^l\,1\,0^k\,1\,0^d$: origen, leído, escrito, destino, movimiento. |
| Entre reglas | 11. |
| Entre la máquina y la entrada | 111. |
| La entrada | Cada símbolo con su código y un 1 entre símbolos; si w = λ, no se escribe nada después de 111. |
| Reglas que no se escriben | Las que salen de $q_2$ (M se detiene al entrar a $q_2$). Si el estado inicial es de aceptación, se escribe $\delta(q_1, X) = (q_2, X, S)$ para cada $X$. |

El esquema es consistente porque cada campo tiene al menos un 0: dentro de una regla no hay dos 1 seguidos, entre reglas hay exactamente dos y el primer 111 sólo puede ser la separación entre la máquina y la entrada. Es reproducible porque la numeración depende sólo de M: el orden de sus estados y el de sus símbolos. `codificar()` (`src/nucleo/universal.py`) lo aplica y `decodificar()` lo invierte y rechaza las cadenas mal formadas. El archivo `automatas/practica9/codificaciones.txt` tiene las 18 codificaciones ⟨M, w⟩ de la sección 2.4.

## 2.3. Cómo la MTU lee ⟨M⟩, localiza la regla y simula un paso

La figura muestra las fases; los estados son los de `mtu-corregida.jff`.

![Fases de la MTU corregida. En verde, lo que se agregó a la de Copstein y Melo.](../../evidencias/practica9/diagramas/fases-mtu.png)

![La MTU corregida en el editor de JFLAP 7.1: 50 estados y 115 transiciones de cuatro cintas, con la disposición del original y los estados nuevos en los huecos.](../../evidencias/practica9/jflap/mtu-corregida-diagrama.png)

1. **Preparación (A1–A9, B1).** U recorre la cinta 1 hasta encontrar 111 y copia lo que sigue, w codificada, a la cinta 2; si w = λ, escribe 000 (un blanco). Regresa las cabezas al principio y escribe 0 ($q_1$) en la cinta 3. Desde ese momento, la cinta 2 es la cinta de M, codificada, y la cabeza de la cinta 2 marca la posición de la cabeza de M: está al principio del código del símbolo que M lee.
2. **¿Acepta? (C7–C9, K1–K3).** Antes de buscar una regla, U revisa si la cinta 3 dice exactamente 00. Si es así, M entró a su estado de aceptación y U pasa a ACEPTA.
3. **Localizar la regla (C1–C5, D1, D3).** U lee las reglas de la cinta 1 una por una. Primero compara el estado de origen con la cinta 3, cero por cero (C1): si los dos terminan a la vez, el estado coincide. Si coincide, compara el símbolo leído de la regla con el código bajo la cabeza de la cinta 2 (D1). Si algo no coincide, salta al 11 siguiente (C2, C4, C5) y prueba la regla siguiente. Si llega a 111, no hay regla para el estado y el símbolo actuales: M se detiene en un estado que no es de aceptación y U se detiene en C6.
4. **Escribir (F1–F9).** Con la regla encontrada, U marca con *x* los extremos del símbolo actual en la cinta 2. Copia la cinta 2 a la cinta 4 cambiando ese código por el del campo «escrito» y la regresa a la cinta 2. Así funciona aunque el símbolo nuevo tenga otra longitud.
5. **Cambiar de estado (G0–G2).** U borra la cinta 3 y copia ahí el campo «destino».
6. **Mover la cabeza (M1–M7, R1–R4, L1–L3, S1).** Con 0, U lleva la cabeza de la cinta 2 al principio del código anterior; con 00, al siguiente; con 000, no la mueve. Si no hay código en esa dirección, escribe 000 (un blanco) y un 1, y así la cinta de M crece hacia los dos lados. M6 regresa la cabeza de la cinta 1 al principio y U vuelve al punto 2.

Un ejemplo con la máquina de $0^*1^*$ de la sección 2.4 y w = 01. La cadena de U tiene 89 símbolos. M necesita tres pasos y U 647. Las filas muestran las cintas 2 y 3 al entrar a algunos estados, con la cabeza entre corchetes. La primera regla de ⟨M⟩, $\delta(q_1, 0) = (q_1, 0, R)$, es la que se aplica primero.

| Paso de U | Estado de U | Cinta 2 (cinta de M) | Cinta 3 (estado) | Qué acaba de pasar |
|---:|---|---|---|---|
| 185 | B1 | `[0]100` | vacía | w = 01 (0 = 0, 1 = 00) ya está en la cinta 2. |
| 188 | D1 | `[0]100` | `0` | La primera regla sale de $q_1$: coincide con la cinta 3. Ahora se compara el símbolo leído. |
| 190 | F1 | `[0]x00` | `0` | El símbolo coincide (0). La *x* marca el final del símbolo actual. |
| 225 | M1 | `[0]100` | `0` | Escribió 0 (el mismo) y el destino $q_1$. Ahora lee el movimiento, 00. |
| 244 | C9 | `01[00]` | `0` | La cabeza de M pasó al segundo símbolo: M está en $q_1$ leyendo 1. Empieza la búsqueda de nuevo. |
| 315 | M1 | `01[00]` | `000` | La regla aplicada fue $\delta(q_1, 1) = (q_3, 1, R)$: el estado es ahora $q_3$. |
| 359 | C9 | `01001[000]` | `000` | M se movió a la derecha y no había nada: U escribió 1 000, un blanco. |
| 555 | M1 | `01001[000]` | `00` | Con $\delta(q_3, \square) = (q_2, \square, S)$ el estado es $q_2$. |
| 647 | ACEPTA | `01001[000]` | `00` | K1 y K2 leyeron 00 en la cinta 3: M aceptó y U acepta. |

## 2.4. Las tres máquinas y las 18 simulaciones

| Máquina | Tipo | Estados | Reglas en ⟨M⟩ | Longitud de ⟨M⟩ | Aceptadas / no aceptadas (MTU = M) |
|---|---|---:|---:|---:|---|
| Palíndromos sobre {a, b} | formato | 7 | 16 | 325 | 6 de 6 coinciden |
| El lenguaje regular 0*1* | regular | 3 | 5 | 82 | 6 de 6 coinciden |
| Suma en binario x+y | aritmética | 10 | 25 | 615 | 6 de 6 coinciden |


### Palíndromos sobre {a, b}

**(a) Descripción.** Borra el primer símbolo y recuerda cuál era (q1 para a, q4 para b); va al final, comprueba que el último símbolo sea el mismo y lo borra (q2 o q5); regresa al principio (q3) y repite. Acepta cuando ya no queda nada o queda un solo símbolo; si el último no coincide, se detiene en q2 o q5 sin aceptar.

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, q4, qf, q2, q3, q5\}$, $\Sigma = \{a, b\}$, $\Gamma = \{a, b, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica9/maquinas/palindromos.jff`.

| δ | a | b | □ |
|---|---|---|---|
| →q0 | (q1, □, R) | (q4, □, R) | (qf, □, S) |
| q1 | (q1, a, R) | (q1, b, R) | (q2, □, L) |
| q4 | (q4, a, R) | (q4, b, R) | (q5, □, L) |
| *qf | — | — | — |
| q2 | (q3, □, L) | — | (qf, □, S) |
| q3 | (q3, a, L) | (q3, b, L) | (q0, □, R) |
| q5 | — | (q3, □, L) | (qf, □, S) |

**(b) Codificación ⟨M⟩.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|---|---|---|---|---|---|---|
| q0 | q1 | `0` | | a | X1 | `0` |
| qf | q2 | `00` | | b | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |
| q4 | q4 | `0000` | |  | |  |
| q2 | q5 | `00000` | |  | |  |
| q3 | q6 | `000000` | |  | |  |
| q5 | q7 | `0000000` | |  | |  |

| Regla de M | Con los números del código | Código |
|---|---|---|
| δ(q0, a) = (q1, □, R) | δ(q1, X1) = (q3, X3, R) | `01010001000100` |
| δ(q0, b) = (q4, □, R) | δ(q1, X2) = (q4, X3, R) | `0100100010000100` |
| δ(q0, □) = (qf, □, S) | δ(q1, X3) = (q2, X3, S) | `0100010001001000` |
| δ(q1, a) = (q1, a, R) | δ(q3, X1) = (q3, X1, R) | `00010101000100` |
| δ(q1, b) = (q1, b, R) | δ(q3, X2) = (q3, X2, R) | `0001001001000100` |
| δ(q1, □) = (q2, □, L) | δ(q3, X3) = (q5, X3, L) | `0001000100010000010` |
| δ(q2, a) = (q3, □, L) | δ(q5, X1) = (q6, X3, L) | `00000101000100000010` |
| δ(q2, □) = (qf, □, S) | δ(q5, X3) = (q2, X3, S) | `00000100010001001000` |
| δ(q3, a) = (q3, a, L) | δ(q6, X1) = (q6, X1, L) | `0000001010100000010` |
| δ(q3, b) = (q3, b, L) | δ(q6, X2) = (q6, X2, L) | `000000100100100000010` |
| δ(q3, □) = (q0, □, R) | δ(q6, X3) = (q1, X3, R) | `0000001000100010100` |
| δ(q4, a) = (q4, a, R) | δ(q4, X1) = (q4, X1, R) | `0000101010000100` |
| δ(q4, b) = (q4, b, R) | δ(q4, X2) = (q4, X2, R) | `000010010010000100` |
| δ(q4, □) = (q5, □, L) | δ(q4, X3) = (q7, X3, L) | `0000100010001000000010` |
| δ(q5, b) = (q3, □, L) | δ(q7, X2) = (q6, X3, L) | `00000001001000100000010` |
| δ(q5, □) = (qf, □, S) | δ(q7, X3) = (q2, X3, S) | `0000000100010001001000` |

⟨M⟩ tiene 325 símbolos (las reglas en este orden, separadas por 11):

```text
010100010001001101001000100001001101000100010010001100010101
000100110001001001000100110001000100010000010110000010100010
000001011000001000100010010001100000010101000000101100000010
010010000001011000000100010001010011000010101000010011000010
010010000100110000100010001000000010110000000100100010000001
0110000000100010001001000
```

**(c) Las seis entradas.** «Esperado» sale de la definición del lenguaje o de la suma, no de la máquina. Las columnas de JFLAP son las corridas de la MTU corregida y de M en JFLAP 7.1; la de la MTU del software es la misma MTU corrida con el simulador de la Práctica 8.

| w | ⟨M, w⟩ (después de ⟨M⟩111) | Esperado | M en JFLAP | MTU en JFLAP | MTU en el software | Cinta de M al final |
|---|---|---|---|---|---|---|
| λ | `111` | acepta | acepta, 1 paso | acepta en ACEPTA, 827 pasos | acepta, 827 pasos | vacía |
| `aba` | `111010010` | acepta | acepta, 10 pasos | acepta en ACEPTA, 5402 pasos | acepta, 5402 pasos | vacía |
| `abba` | `111010010010` | acepta | acepta, 15 pasos | acepta en ACEPTA, 8168 pasos | acepta, 8168 pasos | vacía |
| `ab` | `1110100` | rechaza | rechaza, 3 pasos | rechaza en C6, 1952 pasos | rechaza, 1952 pasos | `b` |
| `aab` | `111010100` | rechaza | rechaza, 4 pasos | rechaza en C6, 2226 pasos | rechaza, 2226 pasos | `ab` |
| `abbb` | `1110100100100` | rechaza | rechaza, 5 pasos | rechaza en C6, 2684 pasos | rechaza, 2684 pasos | `bbb` |

**(d) Capturas de JFLAP.** M sola, con las seis entradas en *Multiple Run*:

![Palíndromos sobre {a, b} en JFLAP con las seis entradas.](../../evidencias/practica9/jflap/palindromos-multiple.png)

![La MTU corregida con `aba` (acepta): JFLAP después de 5402 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (λ); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-palindromos-aceptada.png)

![La MTU corregida con `ab` (no acepta): JFLAP después de 1952 pasos con Step; termina en C6. Cinta 2: la cinta de M (`b`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-palindromos-rechazada.png)


### El lenguaje regular 0*1*

**(a) Descripción.** Es un AFD escrito como máquina de Turing: q0 lee ceros, q1 lee unos, y un 0 después de un 1 no tiene regla. Al llegar al blanco pasa a qf sin mover la cabeza (movimiento S).

$M = (Q, \Sigma, \Gamma, \delta, q0, \square, F)$ con $Q = \{q0, q1, qf\}$, $\Sigma = \{0, 1\}$, $\Gamma = \{0, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica9/maquinas/ceros-unos.jff`.

| δ | 0 | 1 | □ |
|---|---|---|---|
| →q0 | (q0, 0, R) | (q1, 1, R) | (qf, □, S) |
| q1 | — | (q1, 1, R) | (qf, □, S) |
| *qf | — | — | — |

**(b) Codificación ⟨M⟩.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|---|---|---|---|---|---|---|
| q0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| q1 | q3 | `000` | | □ | X3 | `000` |

| Regla de M | Con los números del código | Código |
|---|---|---|
| δ(q0, 0) = (q0, 0, R) | δ(q1, X1) = (q1, X1, R) | `0101010100` |
| δ(q0, 1) = (q1, 1, R) | δ(q1, X2) = (q3, X2, R) | `01001001000100` |
| δ(q0, □) = (qf, □, S) | δ(q1, X3) = (q2, X3, S) | `0100010001001000` |
| δ(q1, 1) = (q1, 1, R) | δ(q3, X2) = (q3, X2, R) | `0001001001000100` |
| δ(q1, □) = (qf, □, S) | δ(q3, X3) = (q2, X3, S) | `000100010001001000` |

⟨M⟩ tiene 82 símbolos (las reglas en este orden, separadas por 11):

```text
010101010011010010010001001101000100010010001100010010010001
0011000100010001001000
```

**(c) Las seis entradas.** «Esperado» sale de la definición del lenguaje o de la suma, no de la máquina. Las columnas de JFLAP son las corridas de la MTU corregida y de M en JFLAP 7.1; la de la MTU del software es la misma MTU corrida con el simulador de la Práctica 8.

| w | ⟨M, w⟩ (después de ⟨M⟩111) | Esperado | M en JFLAP | MTU en JFLAP | MTU en el software | Cinta de M al final |
|---|---|---|---|---|---|---|
| λ | `111` | acepta | acepta, 1 paso | acepta en ACEPTA, 329 pasos | acepta, 329 pasos | vacía |
| `0011` | `111010100100` | acepta | acepta, 5 pasos | acepta en ACEPTA, 1056 pasos | acepta, 1056 pasos | `0011` |
| `111` | `11100100100` | acepta | acepta, 4 pasos | acepta en ACEPTA, 1101 pasos | acepta, 1101 pasos | `111` |
| `10` | `1110010` | rechaza | rechaza, 1 paso | rechaza en C6, 436 pasos | rechaza, 436 pasos | `10` |
| `0101` | `111010010100` | rechaza | rechaza, 2 pasos | rechaza en C6, 551 pasos | rechaza, 551 pasos | `0101` |
| `110` | `1110010010` | rechaza | rechaza, 2 pasos | rechaza en C6, 681 pasos | rechaza, 681 pasos | `110` |

**(d) Capturas de JFLAP.** M sola, con las seis entradas en *Multiple Run*:

![El lenguaje regular 0*1* en JFLAP con las seis entradas.](../../evidencias/practica9/jflap/ceros-unos-multiple.png)

![La MTU corregida con `0011` (acepta): JFLAP después de 1056 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`0011`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-ceros-unos-aceptada.png)

![La MTU corregida con `10` (no acepta): JFLAP después de 436 pasos con Step; termina en C6. Cinta 2: la cinta de M (`10`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-ceros-unos-rechazada.png)


### Suma en binario x+y

**(a) Descripción.** v0–v3 revisan el formato: al menos un bit, un solo +, al menos un bit y el final; una entrada mal formada se detiene sin aceptar. Después repite: resta 1 a y (d0, con préstamo hacia la izquierda), regresa al + (i0), suma 1 a x (i1, con acarreo) y vuelve al final (r0). Cuando y ya era 0, d0 llega al + con todos los bits de y en 1: z0 los borra junto con el + y acepta. En la cinta queda x + y.

$M = (Q, \Sigma, \Gamma, \delta, v0, \square, F)$ con $Q = \{v0, v1, v2, v3, d0, i0, z0, i1, r0, qf\}$, $\Sigma = \{+, 0, 1\}$, $\Gamma = \{+, 0, 1, \square\}$, $F = \{qf\}$. El archivo es `automatas/practica9/maquinas/suma-binaria.jff`.

| δ | + | 0 | 1 | □ |
|---|---|---|---|---|
| →v0 | — | (v1, 0, R) | (v1, 1, R) | — |
| v1 | (v2, +, R) | (v1, 0, R) | (v1, 1, R) | — |
| v2 | — | (v3, 0, R) | (v3, 1, R) | — |
| v3 | — | (v3, 0, R) | (v3, 1, R) | (d0, □, L) |
| d0 | (z0, □, R) | (d0, 1, L) | (i0, 0, L) | — |
| i0 | (i1, +, L) | (i0, 0, L) | (i0, 1, L) | — |
| z0 | — | — | (z0, □, R) | (qf, □, S) |
| i1 | — | (r0, 1, R) | (i1, 0, L) | (r0, 1, R) |
| r0 | (r0, +, R) | (r0, 0, R) | (r0, 1, R) | (d0, □, L) |
| *qf | — | — | — | — |

**(b) Codificación ⟨M⟩.** Números de los estados y de los símbolos:

| Estado de M | Número | Código | | Símbolo | Número | Código |
|---|---|---|---|---|---|---|
| v0 | q1 | `0` | | 0 | X1 | `0` |
| qf | q2 | `00` | | 1 | X2 | `00` |
| v1 | q3 | `000` | | □ | X3 | `000` |
| v2 | q4 | `0000` | | + | X4 | `0000` |
| v3 | q5 | `00000` | |  | |  |
| d0 | q6 | `000000` | |  | |  |
| i0 | q7 | `0000000` | |  | |  |
| z0 | q8 | `00000000` | |  | |  |
| i1 | q9 | `000000000` | |  | |  |
| r0 | q10 | `0000000000` | |  | |  |

| Regla de M | Con los números del código | Código |
|---|---|---|
| δ(v0, 0) = (v1, 0, R) | δ(q1, X1) = (q3, X1, R) | `010101000100` |
| δ(v0, 1) = (v1, 1, R) | δ(q1, X2) = (q3, X2, R) | `01001001000100` |
| δ(v1, 0) = (v1, 0, R) | δ(q3, X1) = (q3, X1, R) | `00010101000100` |
| δ(v1, 1) = (v1, 1, R) | δ(q3, X2) = (q3, X2, R) | `0001001001000100` |
| δ(v1, +) = (v2, +, R) | δ(q3, X4) = (q4, X4, R) | `000100001000010000100` |
| δ(v2, 0) = (v3, 0, R) | δ(q4, X1) = (q5, X1, R) | `00001010100000100` |
| δ(v2, 1) = (v3, 1, R) | δ(q4, X2) = (q5, X2, R) | `0000100100100000100` |
| δ(v3, 0) = (v3, 0, R) | δ(q5, X1) = (q5, X1, R) | `000001010100000100` |
| δ(v3, 1) = (v3, 1, R) | δ(q5, X2) = (q5, X2, R) | `00000100100100000100` |
| δ(v3, □) = (d0, □, L) | δ(q5, X3) = (q6, X3, L) | `0000010001000100000010` |
| δ(d0, 0) = (d0, 1, L) | δ(q6, X1) = (q6, X2, L) | `00000010100100000010` |
| δ(d0, 1) = (i0, 0, L) | δ(q6, X2) = (q7, X1, L) | `000000100101000000010` |
| δ(d0, +) = (z0, □, R) | δ(q6, X4) = (q8, X3, R) | `000000100001000100000000100` |
| δ(i0, 0) = (i0, 0, L) | δ(q7, X1) = (q7, X1, L) | `000000010101000000010` |
| δ(i0, 1) = (i0, 1, L) | δ(q7, X2) = (q7, X2, L) | `00000001001001000000010` |
| δ(i0, +) = (i1, +, L) | δ(q7, X4) = (q9, X4, L) | `00000001000010000100000000010` |
| δ(i1, 1) = (i1, 0, L) | δ(q9, X2) = (q9, X1, L) | `00000000010010100000000010` |
| δ(i1, 0) = (r0, 1, R) | δ(q9, X1) = (q10, X2, R) | `0000000001010010000000000100` |
| δ(i1, □) = (r0, 1, R) | δ(q9, X3) = (q10, X2, R) | `000000000100010010000000000100` |
| δ(r0, 0) = (r0, 0, R) | δ(q10, X1) = (q10, X1, R) | `0000000000101010000000000100` |
| δ(r0, 1) = (r0, 1, R) | δ(q10, X2) = (q10, X2, R) | `000000000010010010000000000100` |
| δ(r0, +) = (r0, +, R) | δ(q10, X4) = (q10, X4, R) | `0000000000100001000010000000000100` |
| δ(r0, □) = (d0, □, L) | δ(q10, X3) = (q6, X3, L) | `000000000010001000100000010` |
| δ(z0, 1) = (z0, □, R) | δ(q8, X2) = (q8, X3, R) | `000000001001000100000000100` |
| δ(z0, □) = (qf, □, S) | δ(q8, X3) = (q2, X3, S) | `00000000100010001001000` |

⟨M⟩ tiene 615 símbolos (las reglas en este orden, separadas por 11):

```text
010101000100110100100100010011000101010001001100010010010001
001100010000100001000010011000010101000001001100001001001000
001001100000101010000010011000001001001000001001100000100010
001000000101100000010100100000010110000001001010000000101100
000010000100010000000010011000000010101000000010110000000100
100100000001011000000010000100001000000000101100000000010010
100000000010110000000001010010000000000100110000000001000100
100000000001001100000000001010100000000001001100000000001001
001000000000010011000000000010000100001000000000010011000000
000010001000100000010110000000010010001000000001001100000000
100010001001000
```

**(c) Las seis entradas.** «Esperado» sale de la definición del lenguaje o de la suma, no de la máquina. Las columnas de JFLAP son las corridas de la MTU corregida y de M en JFLAP 7.1; la de la MTU del software es la misma MTU corrida con el simulador de la Práctica 8.

| w | ⟨M, w⟩ (después de ⟨M⟩111) | Esperado | M en JFLAP | MTU en JFLAP | MTU en el software | Cinta de M al final |
|---|---|---|---|---|---|---|
| `1+1` | `1110010000100` | acepta | acepta, 16 pasos | acepta en ACEPTA, 17772 pasos | acepta, 17772 pasos | `10` |
| `10+11` | `111001010000100100` | acepta | acepta, 40 pasos | acepta en ACEPTA, 46203 pasos | acepta, 46203 pasos | `101` |
| `111+0` | `111001001001000010` | acepta | acepta, 10 pasos | acepta en ACEPTA, 8409 pasos | acepta, 8409 pasos | `111` |
| `1+` | `1110010000` | rechaza | rechaza, 2 pasos | rechaza en C6, 2633 pasos | rechaza, 2633 pasos | `1+` |
| `+1` | `1110000100` | rechaza | rechaza, 0 pasos | rechaza en C6, 2081 pasos | rechaza, 2081 pasos | `+1` |
| `1+1+1` | `111001000010010000100` | rechaza | rechaza, 3 pasos | rechaza en C6, 3229 pasos | rechaza, 3229 pasos | `1+1+1` |

**(d) Capturas de JFLAP.** M sola, con las seis entradas en *Multiple Run*:

![Suma en binario x+y en JFLAP con las seis entradas.](../../evidencias/practica9/jflap/suma-binaria-multiple.png)

![La MTU corregida con `111+0` (acepta): JFLAP después de 8409 pasos con Step; termina en ACEPTA. Cinta 2: la cinta de M (`111`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-suma-binaria-aceptada.png)

![La MTU corregida con `+1` (no acepta): JFLAP después de 2081 pasos con Step; termina en C6. Cinta 2: la cinta de M (`+1`); cinta 3: el estado de M.](../../evidencias/practica9/jflap/mtu-suma-binaria-rechazada.png)

## 2.5. Las mismas 18 simulaciones en las otras dos MTU

Las 18 entradas se corrieron también en la MTU original de Copstein y Melo (la copia para JFLAP 7.1, con la misma cadena ⟨M, w⟩) y en la de lyhng (CS 154), con la cadena en su formato. El formato de lyhng tiene w primero, reglas con D y F con los estados de aceptación; en él el blanco es 1, L = 1 y R = 11, y no hay S. Para la máquina de $0^*1^*$ se usó la versión equivalente sin S de la Práctica 8. Con `--capturar`, `p9_mtu.py` genera esas cadenas. La MTU de lyhng termina en sus estados accept o reject, los dos finales en JFLAP, y deja A o R bajo la cabeza; lo que cuenta es la letra.

| Máquina | w | Esperado | MTU corregida (JFLAP) | MTU original (JFLAP) | MTU de lyhng (JFLAP) | Pasos de lyhng |
|---|---|---|---|---|---|---:|
| palindromos | λ | acepta | acepta | rechaza (C6) | acepta (A) | 26888 |
| palindromos | `aba` | acepta | acepta | acepta (M5) | acepta (A) | 114169 |
| palindromos | `abba` | acepta | acepta | acepta (M5) | acepta (A) | 169371 |
| palindromos | `ab` | rechaza | rechaza | acepta (M5) | rechaza (R) | 33142 |
| palindromos | `aab` | rechaza | rechaza | acepta (M5) | rechaza (R) | 41049 |
| palindromos | `abbb` | rechaza | rechaza | acepta (M5) | rechaza (R) | 51060 |
| ceros-unos | λ | acepta | acepta | rechaza (C6) | acepta (A) | 7307 |
| ceros-unos | `0011` | acepta | acepta | acepta (M5) | acepta (A) | 18844 |
| ceros-unos | `111` | acepta | acepta | acepta (M5) | acepta (A) | 17408 |
| ceros-unos | `10` | rechaza | rechaza | rechaza (C6) | rechaza (R) | 5046 |
| ceros-unos | `0101` | rechaza | rechaza | rechaza (C6) | rechaza (R) | 7674 |
| ceros-unos | `110` | rechaza | rechaza | rechaza (C6) | rechaza (R) | 8510 |
| suma-binaria | `1+1` | acepta | acepta | acepta (M5) | acepta (A) | 449284 |
| suma-binaria | `10+11` | acepta | acepta | acepta (M5) | acepta (A) | 1113099 |
| suma-binaria | `111+0` | acepta | acepta | acepta (M5) | acepta (A) | 248490 |
| suma-binaria | `1+` | rechaza | rechaza | acepta (M5) | rechaza (R) | 44691 |
| suma-binaria | `+1` | rechaza | rechaza | rechaza (C6) | rechaza (R) | 12297 |
| suma-binaria | `1+1+1` | rechaza | rechaza | rechaza (C6) | rechaza (R) | 71674 |

**Resultado.** La MTU corregida y la de lyhng dan el resultado esperado en las 18 entradas (18 de 18 en la de lyhng). La original falla en 6: rechaza λ en las dos máquinas que la aceptan, porque con la cinta 2 vacía no encuentra regla, y acepta 4 entradas que M rechaza porque M se movió a la derecha desde el último símbolo antes de detenerse. Las fallas son las del documento de correcciones (E2 y E5). La de lyhng da, en total, unas 23 veces más pasos que la corregida: en una sola cinta, cada consulta a la cinta de M, a las reglas o al estado obliga a recorrer toda la cinta.

## Reproducir

```bash
python3 herramientas/p9_corregir_mtu.py automatas/practica9/mtu/copstein-melo-original.jff automatas/practica9/mtu/mtu-corregida.jff 3
python3 herramientas/p9_mtu.py              # codificaciones y este documento
python3 herramientas/p9_mtu.py --capturar   # además corre todo en JFLAP 7.1 (TC_CAPTURAS, LYHNG)
```
