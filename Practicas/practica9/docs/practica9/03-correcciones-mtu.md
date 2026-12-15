# Correcciones a la máquina de Turing universal de Copstein y Melo

La MTU del segundo repositorio del Ejercicio 2 (Copstein y Melo, 2016) es una máquina de JFLAP de cuatro cintas que recibe ⟨M, w⟩ en la cinta 1. Este documento explica cómo funciona, qué errores tiene, cómo se corrigió cada uno y cómo se verificó la versión corregida. Los casos de la lámina 225 de la Unidad III, donde la MTU y la máquina ordinaria no coinciden, se reproducen y se resuelven en la sección 5.

**Resultado.** La MTU original no se puede abrir en JFLAP 7.1. Una vez convertida al formato de la 7.1, sin cambiarle ninguna transición, difiere de la máquina ordinaria en 878 de 2000 corridas de máquinas generadas al azar. Tiene siete errores de comportamiento:

- acepta cuando M se sale de la cinta por la derecha;
- no reconoce el estado de aceptación de M;
- no tiene código para el blanco;
- no funciona con la entrada vacía;
- se atora al moverse a la izquierda hasta la primera celda;
- se atora al salir por la izquierda;
- no tiene el movimiento S.

La MTU corregida tiene 50 estados y 115 transiciones: se quitaron 5 transiciones de la original y se agregaron 31. Coincide con la máquina ordinaria, en el veredicto y en la cinta final, en las 2000 corridas al azar, en 893 corridas de doce máquinas de la Lista 7 y en todos los casos de este documento. Todo se comprobó con el simulador de JFLAP 7.1.

| Archivo | Qué es |
|---|---|
| `automatas/practica9/mtu/copstein-melo-original.jff` | La MTU del repositorio, sin cambios (JFLAP 6.4). |
| `automatas/practica9/mtu/copstein-melo-jflap71.jff` | La misma máquina en el formato de JFLAP 7.1: las mismas 89 transiciones; sólo cambian el formato y los nombres repetidos. |
| `automatas/practica9/mtu/mtu-corregida.jff` | La MTU corregida. |
| `herramientas/p9_corregir_mtu.py` | Genera los dos archivos anteriores a partir del original; cada corrección está comentada. |
| `herramientas/capturas-jflap/CorrerTM.java` | Corre máquinas de Turing con el simulador de JFLAP 7.1 sin abrir ventanas. |

## 1. Cómo funciona la MTU original

**Cintas.**

| Cinta | Contenido |
|---|---|
| 1 | ⟨M, w⟩. Sólo se lee. |
| 2 | La cinta de M, con cada símbolo codificado ($X_j \mapsto 0^j$) y un 1 entre símbolos. La cabeza de M es la posición de la cabeza de esta cinta: está al principio del código del símbolo actual. |
| 3 | El estado actual de M, $q_i \mapsto 0^i$. |
| 4 | Auxiliar: se usa para reescribir la cinta 2 cuando el símbolo nuevo tiene otra longitud. |

**Codificación de Copstein y Melo.** $q_i \mapsto 0^i$ con $q_1$ inicial; los símbolos $\Sigma_j \mapsto 0^j$; L = 0 y R = 00; cada regla $(q_i, \Sigma_j, \Sigma_l, q_k, D)$ en ese orden (origen, leído, escrito, destino, movimiento), con 1 entre campos, 11 entre reglas y 111 antes de la entrada, cuyos símbolos se separan con 1. A diferencia de Hopcroft et al. (2007, §9.1.2), el símbolo escrito va antes del estado destino (lámina 196).

**Ciclo.** La figura 1 muestra las fases; los estados conservan los nombres del archivo original.

| Estados | Qué hacen |
|---|---|
| A1–A6 | Buscan 111 en la cinta 1, copian w a la cinta 2 y regresan las cabezas al principio. |
| B1 | Escribe 0 ($q_1$) en la cinta 3. |
| C1–C5, C7–C9 | Buscan en la cinta 1 una regla cuyo estado de origen sea igual al de la cinta 3; C7 y C8 regresan la cabeza de la cinta 3. Si llegan a 111 sin encontrarla, pasan a **C6**, que no tiene transiciones: la MTU se detiene sin aceptar. |
| D1, D3 | Comparan el símbolo leído de la regla con el de la cinta 2. Si no coinciden, regresan a buscar la regla siguiente; si coinciden, marcan con *x* los extremos del símbolo actual en la cinta 2. |
| F1–F9 | Reescriben el símbolo: copian la cinta 2 a la cinta 4 con el código nuevo en lugar del anterior, la regresan a la cinta 2 y quitan las marcas. |
| G1, G2 | Borran el estado de la cinta 3 y escriben el estado destino. |
| M1–M7 | Leen el movimiento (0 o 00) y llevan la cabeza de la cinta 2 al símbolo anterior o al siguiente; M6 regresa la cabeza de la cinta 1 al principio para el paso siguiente. En el archivo original estos estados también se llamaban F1–F7. |
| M5 | El **único estado final** de la original. Se llega a él cuando M se mueve a la derecha y no hay ningún símbolo después. |

![Fases de la MTU. En verde, lo que se agregó en la versión corregida; en rojo, el estado donde la MTU se detiene sin aceptar.](../../evidencias/practica9/diagramas/fases-mtu.png)

## 2. Cómo se probó

- **Máquina ordinaria.** Se usó el simulador de la Práctica 8: M acepta en cuanto entra en un estado de aceptación, aunque quede entrada por leer (Hopcroft et al., 2007, §8.2.5; lámina 209), y rechaza si se detiene en un estado que no es de aceptación.
- **MTU.** `CorrerTM.java` carga el `.jff` con las clases de JFLAP 7.1 y avanza con `TMSimulator` hasta que la máquina se detiene; no abre la ventana, igual que en la lámina 208. Así se pudieron correr miles de casos. El resultado es el de JFLAP: la configuración en un estado final acepta y la que no tiene transición rechaza. JFLAP 7.1 entrega cada configuración siguiente repetida una vez por cinta y, al final, una copia marcada como detenida. Se quitan las copias idénticas y no se cuenta esa última llamada; con eso, los pasos coinciden con los de un simulador propio con la misma semántica.
- **Comparación.** Para cada caso se comparan el veredicto y el contenido final de la cinta de M: el de la máquina ordinaria y el que queda en la cinta 2 de la MTU, decodificado.
- **Capturas.** Las capturas de las corridas son de JFLAP 7.1 (*Input → Step*) en el paso en que la MTU se detiene; muestran el estado y las cuatro cintas.

## 3. Errores y correcciones

| # | Error | Efecto | Corrección |
|---|---|---|---|
| E1 | El archivo no abre en JFLAP 7.1 | No se puede probar | Formato de JFLAP 7.1; nombres únicos |
| E2 | M5 es final: salirse por la derecha es aceptar | Acepta lo que M rechaza | Al llegar al final, se agrega un blanco (R1–R4) |
| E3 | No sabe cuál es el estado de aceptación de M | Rechaza lo que M acepta | $q_2$ es el de aceptación; K1–K3 lo detectan y van a ACEPTA |
| E4 | No hay código para el blanco | M no puede leer ni escribir □ | □ = $X_3$ = 000, como en Hopcroft |
| E5 | Con w = λ la cinta 2 queda vacía | Rechaza siempre | A7–A9 escriben un blanco |
| E6 | M7 no tiene transición con □ | Se atora al volver a la primera celda | M7 □ → M6 |
| E7 | M4 no tiene transición con □ | Se atora al salir por la izquierda | L1–L3 agregan un blanco a la izquierda |
| E8 | No hay movimiento S | 000 se interpreta como R | S1: 000 deja la cabeza en su lugar |
| E9 | G1 borra sólo un 0 del estado | La cinta 3 crece con basura | G0 borra todo el estado |

Los casos de esta sección usan Σ = {a, b}. Con la codificación de la sección 6, a = 0, b = 00 y □ = 000, de modo que una máquina que no usa el blanco ni S se escribe igual en las dos versiones. Así, la misma cadena ⟨M, w⟩ sirve para las tres corridas de cada caso.

| Caso | M (reglas) | w | Máquina ordinaria | MTU original | MTU corregida |
|---|---|---|---|---|---|
| C1 | δ(q1, a) = (q2, a, R) | ab | acepta en q2, 1 paso | **rechaza** en C6, 118 pasos | acepta en ACEPTA, 108 pasos |
| C2 | δ(q1, a) = (q3, a, R) | a | rechaza en q3, 1 paso | **acepta** en M5, 69 pasos | rechaza en C6, 119 pasos |
| C3 | δ(q1, a) = (q1, a, R), δ(q1, b) = (q1, b, R), δ(q1, □) = (q3, □, L), δ(q3, a) = (q2, a, R) | bb | rechaza en q3, 3 pasos | **acepta** en M5, 306 pasos | rechaza en C6, 644 pasos |
| C4 | δ(q1, a) = (q3, a, R), δ(q3, b) = (q4, b, L), δ(q4, a) = (q2, a, R) | ab | acepta en q2, 3 pasos | **se atora** en M7, 245 pasos | acepta en ACEPTA, 474 pasos |
| C5 | δ(q1, a) = (q3, b, S), δ(q3, b) = (q2, b, R) | aa | acepta en q2, 2 pasos, cinta ba | **rechaza** en C6, 187 pasos | acepta en ACEPTA, 271 pasos, cinta ba |
| C6 | δ(q1, □) = (q2, □, R) | λ | acepta en q2, 1 paso | **rechaza** en C6, 60 pasos | acepta en ACEPTA, 124 pasos |
| C7 | δ(q1, a) = (q1, □, R), δ(q1, □) = (q2, □, R) | aa | acepta en q2, 3 pasos, cinta vacía | acepta en M5, 194 pasos | acepta en ACEPTA, 391 pasos, cinta vacía |
| C8 | Ejemplo 1 de Copstein y Melo: δ(q1, 0) = (q1, 0, R), δ(q1, 1) = (q1, 1, R) | 0001 | rechaza en q1, 4 pasos | **acepta** en M5, 384 pasos | rechaza en C6, 494 pasos |
| C9 | δ(q1, a) = (q3, a, L), δ(q3, □) = (q2, □, R) | a | acepta en q2, 2 pasos | **se atora** en M4, 104 pasos | acepta en ACEPTA, 258 pasos |

### E1. El archivo no abre en JFLAP 7.1

**Qué pasa.** `Universal Turing Machine.jff` se guardó con JFLAP 6.4 y declara sus 35 estados como `<block>`, la forma en que JFLAP guarda los bloques de construcción. Con el tipo `turing`, JFLAP 7.1 crea una máquina de Turing sin bloques y, al leer el primer bloque, la trata como si los tuviera: falla con `ClassCastException: TuringMachine cannot be cast to TuringMachineBuildingBlocks` y no la abre. Además, siete estados tienen nombres repetidos: hay dos F1, dos F2… hasta dos F7. JFLAP los distingue por su número interno, pero en el diagrama y en una traza no se sabe cuál es cuál.

**Corrección.** Cada `<block>` se escribe como `<state>` con el mismo número, nombre y posición, y se quitan las etiquetas `<tag>` y `<MachineN/>` de los bloques. El grupo que mueve la cabeza (los F1–F7 de la parte inferior del diagrama) se renombró M1–M7. El resultado es `copstein-melo-jflap71.jff`, con las mismas 89 transiciones. Es la «copia compatible» de la lámina 226: con ella se reproducen los cuatro resultados de la lámina 225 con los mismos pasos (419, 525, 160 y 477).

### E2. Salirse por la derecha cuenta como aceptar

**Qué pasa.** Cuando M se mueve a la derecha, M3 recorre el código del símbolo actual. Si encuentra un 1, pasa al símbolo siguiente. Si encuentra el blanco, porque no hay símbolo siguiente, la transición `M3, ~|□|~|~ → M5` lleva al único estado final. Así, la MTU **acepta en cuanto M se mueve a la derecha desde el último símbolo escrito**, sin importar el estado de M. Es la razón de los casos C2, C3 y C8, y de los dos aceptados indebidamente de la lámina 225. En el ejemplo 1 del informe (C8), M no tiene ningún estado de aceptación y, aun así, la MTU acepta.

**Por qué es un error.** La aceptación de una máquina de Turing depende de su estado (Hopcroft et al., 2007, §8.2.5), no de la posición de la cabeza. Llegar al final de lo escrito no tiene nada especial: a la derecha hay blancos, y M debe poder leerlos.

**Corrección.** Esa transición ahora escribe un 1 (separador) en la cinta 2 y pasa a R1–R4, que escriben 000, el código del blanco, y dejan la cabeza al principio de ese código. Después la MTU sigue igual que con cualquier otro símbolo (M6). La cinta de M crece hacia la derecha con un blanco explícito, y M5 desaparece.

### E3. No reconoce el estado de aceptación de M

**Qué pasa.** La MTU original no sabe cuál es el estado de aceptación de M; de hecho, la codificación del informe no lo indica. Si M se detiene en su estado de aceptación porque no tiene reglas para él, la búsqueda de C1–C5 llega a 111 y la MTU termina en C6, sin aceptar (caso C1). Como M nunca puede leer el blanco (E4), la única forma de aceptar es salirse por la derecha (E2).

**Corrección.** Se adopta la convención de la lámina 27 y de Hopcroft et al. (2007, §9.1.2): $q_1$ es el estado inicial y **$q_2$ el de aceptación**. Si M tiene varios estados de aceptación, se renumeran como $q_2$, porque en todos se detiene y acepta. Cada vez que la MTU regresa la cabeza de la cinta 3 para buscar una regla (C7, C8: al empezar un paso de M y al pasar a la regla siguiente), K1–K3 revisan si la cinta 3 dice exactamente 00. Si es así, pasa a **ACEPTA**, el nuevo y único estado final; si no, regresan la cabeza y siguen en C1. Esto implementa «acepta en cuanto entra en un estado de aceptación», aunque quede entrada por leer (lámina 209). Las reglas que salen de $q_2$ no se codifican, porque nunca se usan.

### E4. No hay código para el blanco

**Qué pasa.** En la codificación de Copstein y Melo, los símbolos son los de Σ; el blanco no tiene código. La cinta 2 sólo contiene lo que se copió de w. Una regla que lea □ nunca coincide, y una que escriba □ no se puede escribir. Por eso la máquina del informe no puede reconocer exactamente $0^+1$. La lámina 225 lo señala: para eso hace falta comprobar que hay un blanco después del 1.

**Corrección.** El blanco es **$X_3$ = 000**, como en Hopcroft et al. (2007, §9.1.2) y en la lámina 27 ($X_1$ = 0, $X_2$ = 1, $X_3$ = B). Los demás símbolos ocupan $X_1$, $X_2$, $X_4$, $X_5$… (primero los de Σ, en orden, y luego el resto de Γ). Con Σ = {0, 1}, los códigos de 0 y 1 son los mismos que en el informe, así que sus ejemplos se escriben igual. La MTU escribe 000 cuando M llega a una celda que no se había usado (E2, E5 y E7), y a partir de ahí □ se lee y se escribe como cualquier otro símbolo (casos C3 y C7).

### E5. La entrada vacía

**Qué pasa.** Con w = λ, la cinta 2 queda vacía. D1 compara el primer 0 del símbolo leído de cada regla con un blanco de la cinta 2: nunca coincide, y la MTU termina en C6. Rechaza aunque M acepte λ (caso C6).

**Corrección.** A6 ya no avanza con cualquier símbolo (`~`). Si la cinta 2 empieza con 0, pasa a B1 como antes; si está vacía, A7–A9 escriben 000 y regresan al principio. La cinta de M es entonces un blanco, que es lo que M lee con la entrada vacía.

### E6. Volver a la primera celda

**Qué pasa.** Para moverse a la izquierda, M4 retrocede hasta el 1 que separa el símbolo actual del anterior y M7 recorre el anterior hasta el 1 que lo precede. Pero el primer símbolo no tiene un 1 a su izquierda: tiene un blanco, y M7 no tiene transición con □. La MTU se detiene en M7 sin aceptar (caso C4).

**Corrección.** Una transición nueva, `M7, ~|□|~|~ → M6` con la cabeza de la cinta 2 a la derecha, deja la cabeza en el primer símbolo.

### E7. Salir por la izquierda

**Qué pasa.** Si M está en la primera celda y se mueve a la izquierda, M4 encuentra un blanco y tampoco tiene transición: la MTU se detiene en M4 (caso C9). En la máquina ordinaria la cinta es infinita hacia los dos lados, y a la izquierda hay blancos.

**Corrección.** `M4, ~|□|~|~` escribe un 1 y pasa a L1–L3, que escriben 000 hacia la izquierda y dejan la cabeza en el primer 0. La cinta de M crece por la izquierda con un blanco.

### E8. El movimiento S

**Qué pasa.** La codificación sólo tiene L = 0 y R = 00. M1 lee el primer 0 del movimiento y M2 decide con el segundo carácter. Un tercer 0 nunca se lee, así que 000 se toma como R (caso C5: M escribe b, debía quedarse sobre él y lo busca una celda más allá).

**Corrección.** **S = 000.** M2 ya no pasa directamente a M3 con el segundo 0: avanza a S1, que lee el tercer carácter. Si es 1, el movimiento era 00 y sigue en M3 (derecha); si es 0, el movimiento es 000 y pasa a M6 sin mover la cabeza de la cinta 2. Ésta es la pista del profesor sobre cómo representar S. La alternativa, cambiar cada S por R y L con un estado auxiliar (Práctica 8), también funciona, pero duplica los pasos y obliga a modificar M.

### E9. La cinta del estado acumula basura

**Qué pasa.** Al encontrar la regla, C1 deja la cabeza de la cinta 3 en el último 0 del estado. G1 borra desde ahí hacia la derecha, así que sólo borra ese 0, y G2 escribe el estado nuevo a continuación. Los otros 0 del estado anterior quedan a la izquierda, separados por un blanco. No cambia ningún resultado, porque C7 y C8 regresan sólo hasta ese blanco, pero la cinta 3 crece en cada paso; en el ejemplo 2 del informe, con 0001, termina con `0□0□0□000`. Además, impide comprobar el estado completo, que es lo que necesita E3.

**Corrección.** G0 lleva primero la cabeza de la cinta 3 al principio del estado; G1 lo borra completo y G2 escribe el nuevo. La cinta 3 contiene sólo el estado actual.

### Las corridas en JFLAP 7.1

En cada captura, el círculo de arriba es el estado de la MTU y las cuatro filas son sus cintas.

![Caso C1 (M acepta al entrar a q2). Izquierda: la original se detiene en C6 sin aceptar. Derecha: la corregida termina en ACEPTA.](../../evidencias/practica9/jflap/correcciones-c1.png)

![Caso C2 (M se detiene en q3, que no es de aceptación). Izquierda: la original acepta en M5 porque M se movió a la derecha desde el último símbolo. Derecha: la corregida escribe un blanco, M no tiene regla para q3 con □ y la MTU termina en C6 sin aceptar.](../../evidencias/practica9/jflap/correcciones-c2.png)

![Caso C4 (M regresa a la primera celda). Izquierda: la original se atora en M7. Derecha: la corregida acepta.](../../evidencias/practica9/jflap/correcciones-c4.png)

![Caso C5 (movimiento S). Izquierda: la original toma 000 como R y termina en C6. Derecha: la corregida deja la cabeza sobre la b recién escrita y acepta.](../../evidencias/practica9/jflap/correcciones-c5.png)

## 4. Resumen de los cambios en el `.jff`

Transiciones que se **quitaron** de la original (5):

| Origen | Lee (cintas 1–4) | Destino | Escribe | Mueve | Por qué |
|---|---|---|---|---|---|
| A6 | ~ \| ~ \| ~ \| ~ | B1 | ~ \| ~ \| ~ \| ~ | S \| S \| S \| S | E5: se separa en «cinta 2 con 0» y «cinta 2 vacía». |
| C9 | ~ \| ~ \| ~ \| ~ | C1 | ~ \| ~ \| ~ \| ~ | S \| S \| S \| S | E3: antes de buscar la regla se revisa si el estado es $q_2$. |
| F9 | ~ \| ~ \| ~ \| □ | G1 | ~ \| ~ \| ~ \| □ | S \| S \| S \| S | E9: ahora va a G0. |
| M2 | 0 \| ~ \| ~ \| ~ | M3 | 0 \| ~ \| ~ \| ~ | S \| S \| S \| S | E8: hay que leer un tercer carácter. |
| M3 | ~ \| □ \| ~ \| ~ | M5 | ~ \| □ \| ~ \| ~ | S \| L \| S \| S | E2: salirse por la derecha no es aceptar. |

Transiciones **nuevas** (31), agrupadas por corrección:

| Corrección | Transiciones |
|---|---|
| E2 | `M3, ~\|□\|~\|~ → R1` escribe 1 y mueve la cinta 2 a la derecha; R1 y R2 escriben 0 y avanzan; R3 escribe 0 y regresa; R4 regresa sobre los 0 hasta el 1 y pasa a M6. |
| E3 | `C9, ~\|~\|0\|~ → K1`; K1 con 0 → K2, con □ → K3; K2 con □ → **ACEPTA**, con 0 → K3; K3 regresa sobre los 0 y, con □, pasa a C1. |
| E5 | `A6, ~\|0\|~\|~ → B1`; `A6, ~\|□\|~\|~ → A7` escribe 0; A7 y A8 escriben 0; A9 regresa al principio y pasa a B1. |
| E6 | `M7, ~\|□\|~\|~ → M6` con la cinta 2 a la derecha. |
| E7 | `M4, ~\|□\|~\|~ → L1` escribe 1 y mueve a la izquierda; L1 y L2 escriben 0 y siguen a la izquierda; L3 escribe 0 y pasa a M6. |
| E8 | `M2, 0\|~\|~\|~ → S1` con la cinta 1 a la derecha; S1 con 1 → M3 (R), con 0 → M6 (S). |
| E9 | `F9, ~\|~\|~\|□ → G0`; G0 regresa sobre los 0 de la cinta 3 y, con □, pasa a G1. |

Ninguna corrección cambia la búsqueda de reglas (C1–C5), la comparación de símbolos (D1, D3) ni la reescritura (F1–F9; sólo cambia a dónde va F9 al terminar). El diseño de Copstein y Melo se conserva; lo que se corrige son los bordes de la cinta, el criterio de aceptación y los códigos que faltaban.

## 5. Los casos de la lámina 225

La lámina 225 corre el ejemplo 2 del informe con la copia compatible, suponiendo que $q_3$ es el estado de aceptación. Las reglas del informe son $(q_1, 0, 0, q_2, R)$, $(q_2, 0, 0, q_2, R)$ y $(q_2, 1, 1, q_3, R)$. La MTU original y la copia compatible dan exactamente lo de la lámina:

| w | Máquina ordinaria ($q_3$ final) | MTU original (copia compatible), cadena del informe |
|---|---|---|
| 0101 | acepta en $q_3$, 2 pasos (queda 01 por leer) | se detiene en C6, 419 pasos, sin aceptar |
| 0001 | acepta en $q_3$, 4 pasos | acepta en M5, 525 pasos |
| 1 | se detiene sin aceptar, 0 pasos | se detiene sin aceptar en C6, 160 pasos |
| 0000 | se detiene sin aceptar, 4 pasos | acepta en M5, 477 pasos |

Hay dos causas. En 0101, la MTU no sabe que $q_3$ es de aceptación (E3) y M se detiene en $q_3$ al leer el 0. En 0000, M se mueve a la derecha desde la última celda y la MTU acepta (E2).

**El ajuste necesario para que coincidan.** La cadena del informe no dice cuál es el estado de aceptación, así que ninguna MTU puede dar el resultado de la columna «máquina ordinaria» con esa cadena tal cual. Con la convención de E3, el estado de aceptación es $q_2$: hay que renumerar los estados de M, de modo que $q_3$ pase a ser $q_2$ (00) y $q_2$ pase a ser $q_3$ (000). La máquina queda

```text
010101000100110001010100010011000100100100100          (sin la entrada; le siguen 111 y w)
```

y con ella la MTU corregida da los mismos resultados que la máquina ordinaria:

| w | Máquina ordinaria | MTU original | MTU corregida |
|---|---|---|---|
| 0101 | acepta, 2 pasos | rechaza (C6), 434 pasos | **acepta**, 401 pasos |
| 0001 | acepta, 4 pasos | acepta (M5), 552 pasos | **acepta**, 673 pasos |
| 1 | rechaza, 0 pasos | rechaza (C6), 169 pasos | **rechaza**, 175 pasos |
| 0000 | rechaza, 4 pasos | acepta (M5), 503 pasos | **rechaza**, 688 pasos |
| 01 | acepta, 2 pasos | acepta (M5), 268 pasos | **acepta**, 353 pasos |
| λ | rechaza, 0 pasos | rechaza (C6), 160 pasos | **rechaza**, 174 pasos |

**Reconocer exactamente $0^+1$**, como sugiere la lámina, requiere leer el blanco después del 1. Se agrega $\delta(q_3, \square) = (q_4, \square, R)$ con $q_4$ de aceptación (renumerado como $q_2$). La MTU original no puede ni escribir esa regla, porque no hay código para □; la corregida la ejecuta. Con 0101 rechaza en 567 pasos, igual que M (2 pasos); con 0001 acepta en 1003, igual que M (5 pasos); con 0000 rechaza; con 01 acepta.

Si se pasa a la MTU corregida la cadena literal del informe, sin renumerar, acepta 0101 y 0001 en cuanto M entra a su $q_2$, el estado del ciclo. Eso es lo que dice la convención: en esa cadena, $q_2$ es el de aceptación. Por eso el ajuste es renumerar, no cambiar la MTU.

## 6. Esquema de codificación de la MTU corregida

| Elemento | Código |
|---|---|
| Estados | $q_1$ es el inicial y $q_2$ el de aceptación (varios estados de aceptación se funden en $q_2$); los demás, $q_3, q_4, \ldots$ $q_i \mapsto 0^i$. |
| Símbolos | $X_3$ = □. Los de Σ, en orden, y después el resto de Γ ocupan $X_1, X_2, X_4, X_5, \ldots$ $X_j \mapsto 0^j$. |
| Movimientos | L = 0, R = 00, **S = 000**. |
| Regla | $\delta(q_i, X_j) = (q_k, X_l, D)$ se escribe $0^i\,1\,0^j\,1\,0^l\,1\,0^k\,1\,0^d$: origen, leído, escrito, destino, movimiento (el orden de Copstein y Melo). |
| Separadores | 1 entre campos, 11 entre reglas, 111 entre la máquina y la entrada, 1 entre los símbolos de la entrada. Si w = λ, no se escribe nada después de 111. |
| Reglas que no se escriben | Las que salen de $q_2$: M se detiene al entrar a $q_2$. |

Frente al informe de Copstein y Melo, cambian tres cosas: el blanco tiene código, existe S y el estado de aceptación es $q_2$. Con Σ = {0, 1} y sin □ ni S en las reglas, una cadena del informe se lee igual; sólo cambia su significado si M usa $q_2$ como estado de trabajo, como en el ejemplo 2, que hay que renumerar.

## 7. Verificación

| Prueba | Corridas | MTU original | MTU corregida |
|---|---:|---|---|
| Casos C1–C9 (sección 3) | 9 | 8 resultados distintos de la máquina ordinaria (sólo C7 coincide, por casualidad) | todos coinciden |
| Lámina 225 renumerada y la variante $0^+1$ (seis entradas cada una) | 12 | 3 distintos | todos coinciden |
| Doce máquinas de la Lista 7 (393–401, 404–406), todas las entradas de longitud 4 a 6 según el alfabeto | 893 | — | todas coinciden (7.3 millones de pasos de la MTU; hasta 68 524 en una corrida) |
| Máquinas al azar: 2 a 4 estados, Γ = {a, b, X, □}, movimientos L, R y S, todas las entradas de longitud ≤ 3 con las que M se detiene en 60 pasos o menos | 2000 | **878 distintos**: en 417 termina en C6 y en 334 se atora (304 en M4, 30 en M7) cuando M acepta; en 127 acepta en M5 cuando M rechaza | todas coinciden |

En las corridas de la Lista 7 se comparó también la cinta final: lo que queda en la cinta 2 de la MTU, decodificado, es igual a la cinta de M. Esto incluye las máquinas que escriben o calculan, como 396, 398, 399, 400 y 405. Las 2000 corridas al azar se repitieron con un simulador propio con la semántica de JFLAP: el veredicto y el número de pasos coinciden en todas.

**Costo.** En las 893 corridas de la Lista 7, M dio 10 907 pasos y la MTU 7 292 137: unos 670 pasos de la MTU por cada paso de M, entre 145 y 1666 según la corrida. El costo crece con el número de reglas (hay que recorrerlas para encontrar la que se aplica) y con la longitud de la cinta (reescribir un símbolo copia toda la cinta 2 a la cinta 4 y de regreso).

## 8. Lo que la corrección no cambia

- **La MTU no revisa el formato** (como la de la lámina 211): una cadena mal formada da un resultado sin sentido o la deja sin regla. El software de la práctica sí valida la codificación antes de usarla.
- **M debe ser determinista y de una cinta.** Con dos reglas para el mismo estado y símbolo, la MTU usa la primera que encuentra.
- **Si el estado inicial de M es de aceptación**, M acepta sin dar pasos, pero la MTU empieza en $q_1$ y no revisa el estado hasta después del primer paso. La codificación lo resuelve con una regla $\delta(q_1, X) = (q_2, X, S)$ para cada símbolo $X$ de Γ: la MTU acepta tras simular un paso que no cambia nada.
- **Si M no se detiene, la MTU tampoco.** En JFLAP hay que detener la corrida a mano; el software usa un límite de pasos y da *inconcluso*.
