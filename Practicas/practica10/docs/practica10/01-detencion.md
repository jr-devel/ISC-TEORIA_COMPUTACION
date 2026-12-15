<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# Ejercicio 1. Detención de máquinas de Turing en problemas decidibles

Se eligieron dos problemas de la Lista 7, definidos por una propiedad de conteo:

| Máquina | Ejercicio | Problema | Lenguaje |
|---|---|---|---|
| M1 | 393 | ¿La cadena binaria tiene tantos 0 como 1? | L₁ = { w ∈ {0,1}* : \|w\|₀ = \|w\|₁ } |
| M2 | 395 | ¿La cadena es de la forma aⁿbⁿcⁿ? | L₂ = { aⁿbⁿcⁿ : n ≥ 0 } |

L₁ es independiente del contexto pero no regular. L₂ no es independiente del contexto: es el ejemplo clásico del lema de bombeo para estos lenguajes (Hopcroft et al., 2007, §7.2). Los dos se deciden con una cinta y marcas. En los dos se toma n ≥ 0, así que λ pertenece al lenguaje: tiene cero símbolos de cada clase. Si se quisiera excluir la cadena vacía, bastaría con un estado inicial nuevo que se detenga con □ y que, con cualquier otro símbolo, haga lo mismo que q0. Eso cambia el lenguaje, pero no el argumento de detención.

**Convenciones.** Las máquinas son deterministas, de una cinta infinita en ambas direcciones y con movimientos L y R, como en AUTECH y en JFLAP. El blanco es □; en AUTECH aparece como `_` y en el texto de las reglas del software se escribe `B`. Una **regla ausente** significa que la máquina se detiene; si el estado no es de aceptación, la entrada se rechaza. Ésta es la convención de Hopcroft et al. (2007, §8.2.6) y la de AUTECH. Las capturas se tomaron con AUTECH 1.1.2 (actualización del 12 de diciembre de 2026) en un teléfono POCO X8 Pro Max, modelo 2602BPC18G, con Android. Un «paso» es una transición. El reproductor de AUTECH muestra dos cuadros más, el inicial y el del veredicto (Hurtado Avilés, 2026a, láminas 38–40).

Las tres máquinas están también en `automatas/practica10/` (`m1.jff`, `m2.jff`, `v1.jff`). Se abren en la sección *Máquinas de Turing* del software y en JFLAP. Todos los números de este documento salen de `herramientas/p10_documentos.py`, y `tests/test_practica10.py` los comprueba.

## M1: tantos 0 como 1

### Idea

Cada **pasada** recorre la cinta de izquierda a derecha. Marca con X el primer símbolo sin marcar y busca a su derecha un símbolo del tipo contrario, sin marcar, para marcarlo también; después regresa al blanco del extremo izquierdo. Si en q0 ya no hay nada sin marcar, acepta. Si en q1 (buscando un 1) o en q2 (buscando un 0) se llega al blanco de la derecha, el símbolo marcado no tiene pareja y la máquina se detiene sin aceptar.

### Tupla

M1 = (Q, Σ, Γ, δ, q₀, B, F) con

- Q = {q0, q1, q2, q3, qa}
- Σ = {0, 1}
- Γ = {0, 1, X, □}
- q₀ = q0, B = □ (□ ∈ Γ, □ ∉ Σ)
- F = {qa}

### Tabla de transiciones

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| → q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qa, □, R) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | — |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |
| \* qa | — | — | — | — |

«—» es una regla ausente: la máquina se detiene. qa no tiene reglas. Las mismas reglas, con lo que hace cada una:

| # | Regla | Para qué sirve |
|---|---|---|
| 1 | δ(q0, X) = (q0, X, R) | salta las marcas ya hechas |
| 2 | δ(q0, 0) = (q1, X, R) | marca un 0 y busca un 1 |
| 3 | δ(q0, 1) = (q2, X, R) | marca un 1 y busca un 0 |
| 4 | δ(q0, □) = (qa, □, R) | ya no queda nada sin marcar: acepta |
| 5 | δ(q1, 0) = (q1, 0, R) | salta ceros buscando un 1 |
| 6 | δ(q1, X) = (q1, X, R) | salta marcas |
| 7 | δ(q1, 1) = (q3, X, L) | marca la pareja y regresa |
| 8 | δ(q2, 1) = (q2, 1, R) | salta unos buscando un 0 |
| 9 | δ(q2, X) = (q2, X, R) | salta marcas |
| 10 | δ(q2, 0) = (q3, X, L) | marca la pareja y regresa |
| 11 | δ(q3, 0) = (q3, 0, L) | regresa al principio |
| 12 | δ(q3, 1) = (q3, 1, L) | regresa al principio |
| 13 | δ(q3, X) = (q3, X, L) | regresa al principio |
| 14 | δ(q3, □) = (q0, □, R) | llegó al blanco izquierdo: nueva pasada |

**Estados.** q0 busca el primer símbolo sin marcar; q1 busca un 1 para el 0 marcado; q2 busca un 0 para el 1 marcado; q3 regresa al extremo izquierdo; qa es el único estado de aceptación.

**Aceptación y rechazo.** M1 acepta sólo por la regla δ(q0, □) = (qa, □, R), es decir, cuando una pasada no encuentra símbolos sin marcar. Rechaza al detenerse en q1 o en q2 leyendo □: es el único hueco de la tabla en esos estados. q0 y q3 tienen las cuatro reglas, así que nunca se detienen ahí.

Diagrama (Graphviz, a partir de las mismas reglas):

![Diagrama de M1.](../../evidencias/practica10/diagramas/m1.png)

### Definición en AUTECH

![M1 en la pestaña Definición de AUTECH](../../evidencias/practica10/autech/m1-definicion.png)

### Simulaciones

Cinco entradas que acepta y cinco que rechaza, incluidos los casos límite: la cadena vacía, un solo símbolo, una cadena de longitud par pero desbalanceada y un símbolo sobrante al final.

| Entrada | Resultado | Pasos | Estado al detenerse | Cinta al detenerse | Caso |
|---|---|---|---|---|---|
| λ | acepta | 1 | qa | `vacía` | límite: cadena vacía |
| `01` | acepta | 7 | qa | `XX` |  |
| `10` | acepta | 7 | qa | `XX` |  |
| `0110` | acepta | 17 | qa | `XXXX` |  |
| `1100` | acepta | 19 | qa | `XXXX` | pares lejanos |
| `0` | rechaza | 1 | q1 | `X` | límite: un solo símbolo |
| `1` | rechaza | 1 | q2 | `X` | límite: un solo símbolo |
| `00` | rechaza | 2 | q1 | `X0` | sin pareja desde el inicio |
| `011` | rechaza | 7 | q2 | `XXX` | sobra un 1 al final |
| `1101` | rechaza | 10 | q2 | `XXX1` | longitud par pero desbalanceada |

Las corridas en AUTECH. Las dos que piden las dos pestañas (`0110` y `011`) están completas más abajo; de las otras ocho se muestra la parte superior de la pestaña *Simulación*, con el veredicto, el estado y la cinta:

![Las otras ocho corridas de M1 en AUTECH (parte superior de la pestaña Simulación: veredicto, estado y cinta).](../../evidencias/practica10/autech/m1-corridas.png)

**AUTECH y el software dan lo mismo.** El reproductor de AUTECH cuenta la configuración inicial y la del veredicto además de las transiciones, así que muestra pasos + 2 cuadros: con λ, «Paso 2 de 3» es la única transición. Con esa cuenta, las diez corridas coinciden en número de pasos, estado final y veredicto. AUTECH numera las celdas desde la más a la izquierda que se ha usado. Por eso, en las corridas que regresan al blanco de la izquierda (todas las de más de una pasada), sus posiciones van una celda a la derecha respecto a las trazas de este documento: con `01`, la cabeza termina en la celda 3 de la traza y en la 4 de AUTECH.

| Entrada | AUTECH: cuadros del reproductor | AUTECH: veredicto | Software: pasos | Software: veredicto | ¿Coinciden? |
|---|---|---|---|---|---|
| λ | 3 | acepta en qa | 1 | acepta en qa | sí |
| `01` | 9 | acepta en qa | 7 | acepta en qa | sí |
| `10` | 9 | acepta en qa | 7 | acepta en qa | sí |
| `0110` | 19 | acepta en qa | 17 | acepta en qa | sí |
| `1100` | 21 | acepta en qa | 19 | acepta en qa | sí |
| `0` | 3 | rechaza en q1 | 1 | rechaza en q1 | sí |
| `1` | 3 | rechaza en q2 | 1 | rechaza en q2 | sí |
| `00` | 4 | rechaza en q1 | 2 | rechaza en q1 | sí |
| `011` | 9 | rechaza en q2 | 7 | rechaza en q2 | sí |
| `1101` | 12 | rechaza en q2 | 10 | rechaza en q2 | sí |

![M1 con λ en AUTECH, cuadro 2 de 3: la transición δ(q0, □) = (qa, □, R)](../../evidencias/practica10/autech/m1-vacia-transicion.png)

Cuando no hay regla, AUTECH lo dice explícitamente, por ejemplo «Sin transición para (q1, \_) — RECHAZADA» con `0`. Ésa es la convención de la regla ausente.

**Corrida aceptada: `0110`.** Las descripciones instantáneas (la cabeza está sobre el símbolo que sigue al estado):

```text
  0  q0 0110
  1  X q1 110
  2  q3 XX10
  3  q3 □XX10
  4  q0 XX10
  5  X q0 X10
  6  XX q0 10
  7  XXX q2 0
  8  XX q3 XX
  9  X q3 XXX
 10  q3 XXXX
 11  q3 □XXXX
 12  q0 XXXX
 13  X q0 XXX
 14  XX q0 XX
 15  XXX q0 X
 16  XXXX q0 □
 17  XXXX□ qa □
```

![M1 acepta 0110: pestañas Simulación (izquierda) y Grafo (derecha)](../../evidencias/practica10/autech/m1-0110-pestanas.png)

**Corrida rechazada: `011`.** Tras la primera pasada queda un 1 sin pareja; q2 lo marca, busca un 0, llega al blanco y se detiene.

```text
  0  q0 011
  1  X q1 11
  2  q3 XX1
  3  q3 □XX1
  4  q0 XX1
  5  X q0 X1
  6  XX q0 1
  7  XXX q2 □
```

![M1 rechaza 011 en q2: pestañas Simulación (izquierda) y Grafo (derecha)](../../evidencias/practica10/autech/m1-011-pestanas.png)

### M1 se detiene con toda entrada

Las simulaciones sólo muestran los casos probados. Para afirmar que M1 se detiene con **toda** w ∈ {0, 1}*, con n = |w|, se usa el siguiente argumento.

1. **La cabeza no sale de las celdas −1 a n.** Ninguna regla escribe □, así que entre las celdas 0 y n − 1 nunca hay blancos y los únicos blancos alcanzables son los de las celdas −1 y n. Los estados que van a la derecha (q0, q1, q2) se detienen o cambian de estado al leer □, y sólo q3 va a la izquierda, hasta el □ de la celda −1, donde regresa a q0 en la celda 0.
2. **Cada pasada dura a lo más 2n + 2 pasos.** Una pasada empieza en q0 en la celda 0. Va a la derecha, primero en q0 y después en q1 o q2, sin retroceder: a lo más n + 1 pasos. Luego va a la izquierda en q3 hasta la celda −1 y da un paso a la celda 0: a lo más n + 1 pasos más.
3. **Cada pasada completa marca exactamente dos símbolos.** Sea u el número de símbolos sin marcar (0 o 1). Una pasada que vuelve a q0 escribió dos X (las reglas 2 o 3, y después 7 o 10) y ninguna regla borra una X, así que u baja exactamente 2. Como u empieza en n y nunca es negativo, hay a lo más ⌊n/2⌋ pasadas completas.
4. **La pasada que no se completa termina en una detención.** Una pasada sólo deja de volver a q0 si en q0 lee □ (acepta) o si en q1 o q2 lee □ (rechaza).

Por lo tanto, M1 da a lo más ⌊n/2⌋ + 1 pasadas y se detiene en a lo más **(⌊n/2⌋ + 1)(2n + 2)** pasos. La prueba `test_cada_pasada_de_m1_marca_dos_simbolos` comprueba el paso 3 en la traza de `011010`: al volver a q0 en la celda 0, u vale 6, 4, 2 y 0.

**M1 acepta exactamente L₁.** En cada pasada, el primer símbolo sin marcar está a la izquierda de todos los demás sin marcar. Por eso la búsqueda en q1 o q2 recorre todos los que quedan, y falla sólo si ya no queda ninguno del tipo contrario. Si |w|₀ = |w|₁, cada pasada encuentra pareja, u llega a 0 y M1 acepta. Si no, el tipo minoritario se agota primero y la búsqueda de una pareja falla: M1 rechaza.

La cota no es una estimación: con las 8 191 cadenas de longitud 0 a 12, M1 se detuvo siempre, dio la respuesta correcta y nunca pasó la cota. También se probaron 150 cadenas al azar de longitud 13 a 40.

| n = \|w\| | Cadenas probadas | Máximo de pasos observado | Cota del argumento |
|---|---|---|---|
| 0 | 1 | 1 | 2 |
| 1 | 2 | 1 | 4 |
| 2 | 4 | 7 | 12 |
| 3 | 8 | 9 | 16 |
| 4 | 16 | 19 | 30 |
| 5 | 32 | 23 | 36 |
| 6 | 64 | 37 | 56 |
| 7 | 128 | 43 | 64 |
| 8 | 256 | 61 | 90 |
| 9 | 512 | 69 | 100 |
| 10 | 1024 | 91 | 132 |
| 11 | 2048 | 101 | 144 |
| 12 | 4096 | 127 | 182 |

**Por qué el problema es decidible.** M1 es un decidor, porque se detiene con toda entrada y acepta exactamente L₁. Un lenguaje es decidible si existe un decidor para él (Sipser, 2012, §3.1), así que L₁ es decidible. La cota da algo más que la detención: sin ejecutar M1, se sabe cuántos pasos bastan para cada longitud. Un problema es decidible cuando tiene un algoritmo así.

## M2: aⁿbⁿcⁿ

### Idea

Cada pasada marca una a (como X), la primera b sin marcar (como Y) y la primera c sin marcar (como Z), y regresa hasta la última X. Cuando q0 encuentra una Y en lugar de una a, ya no quedan a. Entonces revisa (q4 y q5) que el resto sea sólo Y seguidas de sólo Z y después el blanco. Si aparece otra cosa, no hay regla y la máquina se detiene sin aceptar.

### Tupla y tabla de transiciones

M2 = (Q, Σ, Γ, δ, q₀, B, F) con

- Q = {q0, q1, q2, q3, q4, q5, qa}
- Σ = {a, b, c}
- Γ = {a, b, c, X, Y, Z, □}
- q₀ = q0, B = □ (□ ∈ Γ, □ ∉ Σ)
- F = {qa}

| δ | a | b | c | X | Y | Z | □ |
|---|---|---|---|---|---|---|---|
| → q0 | (q1, X, R) | — | — | — | (q4, Y, R) | — | (qa, □, R) |
| q1 | (q1, a, R) | (q2, Y, R) | — | — | (q1, Y, R) | — | — |
| q2 | — | (q2, b, R) | (q3, Z, L) | — | — | (q2, Z, R) | — |
| q3 | (q3, a, L) | (q3, b, L) | — | (q0, X, R) | (q3, Y, L) | (q3, Z, L) | — |
| q4 | — | — | — | — | (q4, Y, R) | (q5, Z, R) | (qa, □, R) |
| q5 | — | — | — | — | — | (q5, Z, R) | (qa, □, R) |
| \* qa | — | — | — | — | — | — | — |

| # | Regla | Para qué sirve |
|---|---|---|
| 1 | δ(q0, a) = (q1, X, R) | marca una a (X) y busca su b |
| 2 | δ(q0, Y) = (q4, Y, R) | ya no quedan a: pasa a revisar |
| 3 | δ(q0, □) = (qa, □, R) | cadena vacía: acepta |
| 4 | δ(q1, a) = (q1, a, R) | salta a |
| 5 | δ(q1, Y) = (q1, Y, R) | salta b ya marcadas |
| 6 | δ(q1, b) = (q2, Y, R) | marca la b (Y) y busca su c |
| 7 | δ(q2, b) = (q2, b, R) | salta b |
| 8 | δ(q2, Z) = (q2, Z, R) | salta c ya marcadas |
| 9 | δ(q2, c) = (q3, Z, L) | marca la c (Z) y regresa |
| 10 | δ(q3, a) = (q3, a, L) | regresa |
| 11 | δ(q3, b) = (q3, b, L) | regresa |
| 12 | δ(q3, Y) = (q3, Y, L) | regresa |
| 13 | δ(q3, Z) = (q3, Z, L) | regresa |
| 14 | δ(q3, X) = (q0, X, R) | encontró la última X: nueva pasada |
| 15 | δ(q4, Y) = (q4, Y, R) | revisa que sólo queden Y… |
| 16 | δ(q4, Z) = (q5, Z, R) | …y después sólo Z |
| 17 | δ(q4, □) = (qa, □, R) | acepta |
| 18 | δ(q5, Z) = (q5, Z, R) | revisa que sólo queden Z |
| 19 | δ(q5, □) = (qa, □, R) | acepta |

**Aceptación y rechazo.** M2 acepta por δ(q0, □) (cadena vacía) o por δ(q5, □). La regla δ(q4, □) nunca se usa: cada pasada escribe una Y junto con una Z a su derecha, así que q4 siempre encuentra Z antes del blanco. Se dejó porque no cambia el lenguaje y hace explícito que «sólo Y» también terminaría en aceptación. Rechaza en cualquier hueco de la tabla, por ejemplo:

- q0 leyendo b, c o Z: sobra una b o una c antes de las a;
- q1 leyendo c o □: falta una b;
- q2 leyendo a o □: falta una c, o el orden está mal;
- q5 leyendo a, b o c: sobra algo al final.

Las reglas de q1 y q2 sólo saltan a, Y y b, Z respectivamente, así que la forma a\*b\*c\* también se comprueba al paso.

![Diagrama de M2.](../../evidencias/practica10/diagramas/m2.png)

![M2 en la pestaña Definición de AUTECH](../../evidencias/practica10/autech/m2-definicion.png)

### Simulaciones

| Entrada | Resultado | Pasos | Estado al detenerse | Cinta al detenerse | Caso |
|---|---|---|---|---|---|
| λ | acepta | 1 | qa | `vacía` | límite: cadena vacía |
| `abc` | acepta | 8 | qa | `XYZ` |  |
| `aabbcc` | acepta | 23 | qa | `XXYYZZ` |  |
| `aaabbbccc` | acepta | 46 | qa | `XXXYYYZZZ` |  |
| `aaaabbbbcccc` | acepta | 77 | qa | `XXXXYYYYZZZZ` | n = 4 |
| `a` | rechaza | 1 | q1 | `X` | un solo símbolo |
| `abcc` | rechaza | 7 | q5 | `XYZc` | sobra una c (falla en la revisión final) |
| `aabbc` | rechaza | 13 | q2 | `XXYYZ` | falta una c |
| `acb` | rechaza | 1 | q1 | `Xcb` | orden incorrecto |
| `cba` | rechaza | 0 | q0 | `cba` | empieza con c: ninguna regla |

Las corridas en AUTECH (las de `aaabbbccc` y `cba` están completas más abajo, con las dos pestañas):

![Las otras ocho corridas de M2 en AUTECH (parte superior de la pestaña Simulación: veredicto, estado y cinta).](../../evidencias/practica10/autech/m2-corridas.png)

Las diez coinciden con el software: cuadros = pasos + 2, el mismo estado final y el mismo veredicto. Aquí también coinciden las posiciones de la cabeza, porque M2 nunca va a la izquierda de la primera X. Con `cba` no hay ni un paso: AUTECH muestra 2 cuadros y «Sin transición para (q0, c) — RECHAZADA».

| Entrada | AUTECH: cuadros del reproductor | AUTECH: veredicto | Software: pasos | Software: veredicto | ¿Coinciden? |
|---|---|---|---|---|---|
| λ | 3 | acepta en qa | 1 | acepta en qa | sí |
| `abc` | 10 | acepta en qa | 8 | acepta en qa | sí |
| `aabbcc` | 25 | acepta en qa | 23 | acepta en qa | sí |
| `aaabbbccc` | 48 | acepta en qa | 46 | acepta en qa | sí |
| `aaaabbbbcccc` | 79 | acepta en qa | 77 | acepta en qa | sí |
| `a` | 3 | rechaza en q1 | 1 | rechaza en q1 | sí |
| `abcc` | 9 | rechaza en q5 | 7 | rechaza en q5 | sí |
| `aabbc` | 15 | rechaza en q2 | 13 | rechaza en q2 | sí |
| `acb` | 3 | rechaza en q1 | 1 | rechaza en q1 | sí |
| `cba` | 2 | rechaza en q0 | 0 | rechaza en q0 | sí |

**Corrida aceptada: `aaabbbccc`** (46 pasos; AUTECH muestra 48 cuadros). La traza de `abc`, más corta, muestra el mismo recorrido de una pasada:

```text
  0  q0 abc
  1  X q1 bc
  2  XY q2 c
  3  X q3 YZ
  4  q3 XYZ
  5  X q0 YZ
  6  XY q4 Z
  7  XYZ q5 □
  8  XYZ□ qa □
```

![M2 acepta aaabbbccc: pestañas Simulación (izquierda) y Grafo (derecha), con qa como estado actual](../../evidencias/practica10/autech/m2-aaabbbccc-pestanas.png)

**Corrida rechazada: `cba`.** Es el caso límite del rechazo: q0 no tiene regla para c, así que M2 se detiene sin dar un solo paso. AUTECH muestra 2 cuadros y q0 como estado actual.

![M2 rechaza cba en q0 sin dar un paso: pestañas Simulación (izquierda) y Grafo (derecha)](../../evidencias/practica10/autech/m2-cba-pestanas.png)

Un rechazo que sí recorre la cinta es `aabbc` (está en la figura de las corridas). La segunda pasada marca la segunda b y busca una c sin marcar; sólo encuentra Z y el blanco, y q2 no tiene regla para □:

```text
  0  q0 aabbc
  1  X q1 abbc
  2  Xa q1 bbc
  3  XaY q2 bc
  4  XaYb q2 c
  5  XaY q3 bZ
  6  Xa q3 YbZ
  7  X q3 aYbZ
  8  q3 XaYbZ
  9  X q0 aYbZ
 10  XX q1 YbZ
 11  XXY q1 bZ
 12  XXYY q2 Z
 13  XXYYZ q2 □
```

### M2 se detiene con toda entrada

Sea n = |w|.

1. **Las pasadas.** Una pasada empieza en q0 sobre el primer símbolo después de las X. Si lee una a, escribe X y va a la derecha (q1, q2) sin retroceder hasta encontrar una c o detenerse; después va a la izquierda (q3) hasta la X que acaba de escribir y vuelve a q0 una celda a la derecha. Como esa X existe, q3 nunca pasa del extremo izquierdo. Cada pasada dura a lo más 2n + 2 pasos.
2. **Cada pasada completa marca tres símbolos** (X, Y y Z) y ninguna regla borra una marca. Así, el número de a, b y c sin marcar baja exactamente 3, y hay a lo más ⌊n/3⌋ pasadas completas.
3. **La revisión final** (q4, q5) sólo va a la derecha y termina en el blanco de la celda n, a lo más n + 1 pasos después. Cualquier símbolo inesperado la detiene antes.
4. En q0 sólo hay tres salidas que no son una pasada: □ (acepta), Y (revisión) y un hueco (rechaza).

Por lo tanto, M2 se detiene en a lo más **(⌊n/3⌋ + 1)(2n + 2) + n + 1** pasos. Se comprobó con las 29 524 cadenas sobre {a, b, c} de longitud 0 a 9 (y con 150 al azar de longitud 13 a 40):

| n = \|w\| | Cadenas probadas | Máximo de pasos observado | Cota del argumento |
|---|---|---|---|
| 0 | 1 | 1 | 3 |
| 1 | 3 | 1 | 6 |
| 2 | 9 | 2 | 9 |
| 3 | 27 | 8 | 20 |
| 4 | 81 | 9 | 25 |
| 5 | 243 | 13 | 30 |
| 6 | 729 | 23 | 49 |
| 7 | 2187 | 25 | 56 |
| 8 | 6561 | 32 | 63 |
| 9 | 19683 | 46 | 90 |

**M2 acepta exactamente L₂.** Si w = aⁿbⁿcⁿ, cada pasada marca un trío y la revisión encuentra Yⁿ Zⁿ □. Si w ∉ L₂, puede fallar la forma a\*b\*c\* o los conteos. Si falla la forma, algún estado encuentra un símbolo para el que no tiene regla (por ejemplo, q1 no salta c ni Z). Si fallan los conteos, se agotan antes las b o las c, y q1 o q2 llegan al blanco, o bien q0 deja de ver a mientras sobran b o c, y la revisión final encuentra una b o una c. Como M2 es un decidor de L₂, **L₂ es decidible**, aunque ningún autómata de pila lo reconozca.

## Reconocer no es decidir: la variante V1

V1 tiene las 14 reglas de M1 y dos más, con un estado nuevo qn que no es de aceptación:

| # | Regla nueva | Efecto |
|---|---|---|
| 15 | δ(q1, □) = (qn, □, R) | donde M1 se detenía para rechazar (un 0 sin pareja), V1 sigue |
| 16 | δ(qn, □) = (qn, □, R) | qn avanza a la derecha sobre blancos para siempre |

| δ | 0 | 1 | X | □ |
|---|---|---|---|---|
| → q0 | (q1, X, R) | (q2, X, R) | (q0, X, R) | (qa, □, R) |
| q1 | (q1, 0, R) | (q3, X, L) | (q1, X, R) | (qn, □, R) |
| q2 | (q3, X, L) | (q2, 1, R) | (q2, X, R) | — |
| q3 | (q3, 0, L) | (q3, 1, L) | (q3, X, L) | (q0, □, R) |
| \* qa | — | — | — | — |
| qn | — | — | — | (qn, □, R) |

![Diagrama de V1: M1 más qn.](../../evidencias/practica10/diagramas/v1.png)

**V1 reconoce L₁.** Con una w ∈ L₁, M1 nunca llega a q1 leyendo □, así que V1 hace exactamente la misma corrida y acepta en el mismo número de pasos. Con una w ∉ L₁, M1 se detiene en q1 o en q2 sin aceptar. V1 rechaza igual en el segundo caso (sobran unos). En el primero (sobran ceros) entra a qn y no vuelve a detenerse. Por eso L(V1) = L₁. Sin embargo, **V1 no decide L₁**, porque no se detiene con ninguna cadena que tenga más ceros que unos.

Con la cadena `0`, la cabeza avanza una celda por paso y nunca repite una configuración (la prueba `test_v1_con_0_avanza_una_celda_por_paso` lo verifica con límites de 10, 100 y 1000 pasos). Los primeros 12 pasos son:

```text
  0  q0 0
  1  X q1 □
  2  X□ qn □
  3  X□□ qn □
  4  X□□□ qn □
  5  X□□□□ qn □
  6  X□□□□□ qn □
  7  X□□□□□□ qn □
  8  X□□□□□□□ qn □
  9  X□□□□□□□□ qn □
 10  X□□□□□□□□□ qn □
 11  X□□□□□□□□□□ qn □
 12  X□□□□□□□□□□□ qn □
  …  (sigue sin detenerse)
```

De las 2047 cadenas binarias de longitud 0 a 10, V1 acepta 351 (exactamente las de L₁), rechaza 848 (las que tienen más unos) y no se detiene en 2000 pasos con 848 (las que tienen más ceros). Comparación con M1:

| Entrada | M1 | V1 (límite 1000 pasos) | ¿w ∈ L₁? |
|---|---|---|---|
| λ | acepta en qa, 1 paso | acepta en qa, 1 paso | sí |
| `0` | rechaza en q1, 1 paso | no se detiene (inconcluso) | no |
| `1` | rechaza en q2, 1 paso | rechaza en q2, 1 paso | no |
| `01` | acepta en qa, 7 pasos | acepta en qa, 7 pasos | sí |
| `10` | acepta en qa, 7 pasos | acepta en qa, 7 pasos | sí |
| `00` | rechaza en q1, 2 pasos | no se detiene (inconcluso) | no |
| `11` | rechaza en q2, 2 pasos | rechaza en q2, 2 pasos | no |
| `001` | rechaza en q1, 9 pasos | no se detiene (inconcluso) | no |
| `011` | rechaza en q2, 7 pasos | rechaza en q2, 7 pasos | no |
| `0110` | acepta en qa, 17 pasos | acepta en qa, 17 pasos | sí |
| `0001` | rechaza en q1, 12 pasos | no se detiene (inconcluso) | no |

### Lo que muestra AUTECH

V1 en la pestaña *Definición*: 6 estados y 16 reglas, las 14 de M1 más las dos de qn.

![V1 en la pestaña Definición de AUTECH](../../evidencias/practica10/autech/v1-definicion.png)

Con la cadena `0`, el reproductor de AUTECH anuncia desde el principio **502 cuadros**, es decir, 500 pasos más el inicio y el cierre. En el cuadro 16, V1 ya está en qn, la cabeza está en la celda 15 y cada paso aplica la misma regla δ(qn, □) = (qn, □, R):

![V1 con 0, cuadro 16 de 502 (izquierda: qn lee □, escribe □ y va a la derecha) y pestaña Grafo (derecha: qn activo con su lazo □ → □, R)](../../evidencias/practica10/autech/v1-0-pestanas.png)

Al final, AUTECH no dice ni «aceptada» ni «rechazada»:

![V1 con 0 al terminar: «Simulación no concluyente. Se alcanzó el límite de 500 pasos sin observar una parada.»](../../evidencias/practica10/autech/v1-0-final.png)

Con las cadenas que no tienen ceros de más, V1 termina igual que M1: `1` rechaza en q2 y `01` acepta en qa.

![V1 en AUTECH con 1 y 01: termina igual que M1 (pestañas Simulación y Grafo).](../../evidencias/practica10/autech/v1-corridas.png)

| Entrada | AUTECH: cuadros del reproductor | AUTECH: veredicto | Software: pasos | Software: veredicto | ¿Coinciden? |
|---|---|---|---|---|---|
| `0` | 502 | inconcluso en qn | 500 | inconcluso en qn | sí |
| `1` | 3 | rechaza en q2 | 1 | rechaza en q2 | sí |
| `01` | 9 | acepta en qa | 7 | acepta en qa | sí |

**AUTECH se detiene a los 500 pasos.** (Este reporte no comprobó si el límite se puede cambiar en la aplicación.) Al llegar a él, el encabezado cambia a «Simulación no concluyente» (con un reloj) (en naranja, distinto del verde de aceptación y del rojo de rechazo) y el aviso dice: «Se alcanzó el límite de 500 pasos sin observar una parada». La cabeza quedó en la celda 500 y el estado sigue siendo qn. El software da lo mismo con el mismo límite: 500 pasos, estado qn, cabeza en la celda 500, resultado **inconcluso** (`test_coincide_con_lo_que_mostro_autech`).

La redacción de AUTECH es precisa: no afirma que V1 «no se detiene», sino que no observó una parada en 500 pasos. Ningún simulador puede afirmar más. Con 5 000 pasos, V1 tampoco se detendría; con otra máquina, en cambio, podría detenerse en el paso 501. Distinguir los dos casos en general es el problema de la detención.

### La diferencia entre reconocer y decidir

M1 y V1 tienen el mismo lenguaje; lo que cambia es la máquina. **Decidible es una propiedad del lenguaje**: L₁ es decidible porque *existe* un decidor (M1). V1 sólo muestra que un mismo lenguaje decidible también tiene reconocedores que no son decidores. Cualquier lenguaje tiene infinitas máquinas que lo reconocen, y basta añadir un ciclo en un estado que rechaza para perder la detención.

Para quien sólo observa la corrida, la diferencia es lo que significa «todavía no termina». Con M1 hay una cota: si después de (⌊n/2⌋ + 1)(2n + 2) pasos no se ha detenido, la máquina está mal construida. Con V1 no hay cota; tras 1000 o 10¹⁰ pasos, la simulación de `0` sigue igual. En este caso el diagrama delata el ciclo: qn sólo se lee a sí mismo con □, así que es fácil ver que la corrida no termina. En general no se puede: decidir, para una máquina arbitraria y una entrada, si la corrida terminará es el problema de la detención, que es indecidible (Turing, 1937; Sipser, 2012, §4.2). Por eso un simulador como AUTECH o el del software sólo puede poner un límite y avisar que se alcanzó. No puede contestar «no se detendrá».

Hay lenguajes para los que no existe un M1, sino sólo reconocedores como V1. El ejemplo es HALT: la máquina universal de la Práctica 9 lo reconoce, porque simula M con w y acepta si la simulación termina, pero ningún decidor existe. En ese caso, el ciclo de V1 deja de ser un descuido de diseño y se vuelve inevitable.
