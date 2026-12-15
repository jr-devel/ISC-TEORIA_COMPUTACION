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
