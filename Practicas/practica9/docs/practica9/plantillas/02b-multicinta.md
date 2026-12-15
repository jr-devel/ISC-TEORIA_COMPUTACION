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
