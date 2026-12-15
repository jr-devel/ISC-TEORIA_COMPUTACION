# Ejercicio 1.1. De un autómata de pila a una gramática

**Construcción** (Hopcroft et al., 2007, teorema 6.14). La variable $[pXq]$ genera las palabras con las que el AP pasa del estado $p$ al $q$ retirando $X$ de la cima sin tocar lo que hay debajo. La regla inicial es $S \to [q_0 Z p]$ para todo estado $p$. Una transición $\delta(q, a, X) \ni (r, Y_1 \cdots Y_k)$ aporta $[q X r_k] \to a\,[r Y_1 r_1][r_1 Y_2 r_2] \cdots [r_{k-1} Y_k r_k]$ para toda elección de estados $r_1, \dots, r_k$; si $k = 0$, aporta $[q X r] \to a$. La construcción supone que el AP acepta **por pila vacía** y que cada transición retira **exactamente un símbolo**. Si no es así, primero se normaliza:

- **Criterio.** Si el AP acepta por estado final, se construye uno equivalente por pila vacía (teorema 6.11): estado inicial nuevo $p_0$ que pone $Z$ sobre un fondo nuevo $X$, y desde cada estado final transiciones λ a $v_0$, que vacía toda la pila. El fondo nuevo evita que el AP original acepte por vaciar la pila en un estado no final.
- **Retiros.** Una transición que no retira nada (λ en la cima) se cambia por una por cada símbolo $Y$ de la pila que retira $Y$ y apila $\gamma Y$.

Las transiciones se numeran y colorean; cada producción lleva el número y el color de la transición que la aporta. Después se quitan los símbolos inútiles (variables que no generan ninguna cadena terminal o que no se alcanzan desde $S$), que en esta construcción son la mayoría. Todo lo calcula `src/nucleo/gramatica.py` (`ap_a_gramatica`), la misma función que usa el software.

**Comprobación con JFLAP.** *Convert → Convert to Grammar* exige un AP con un solo estado final, al que se entra al retirar el fondo $Z$, y transiciones que retiran un símbolo y apilan cero o dos. Para cada caso se preparó esa copia (`*-jflap.jff`), JFLAP construyó y exportó su gramática (`*-jflap-gic.jff`, ya sin las producciones inútiles) y se corrieron las mismas cadenas en el AP, en la gramática del software y en la de JFLAP. *Multiple Brute Force Parse* no evalúa la cadena vacía; λ se comprobó con *Multiple Run* en el AP y con el analizador del software.

## Ejemplo de clase (kit «Ejemplo ADP⇄GIC 2027-1»)

**Lenguaje:** $L = \{a^nb^n : n \ge 0\}$. Es el AP del kit JFLAP de las diapositivas de la Unidad II (Hurtado Avilés, 2026, lámina 77): $\Sigma = \{a, b\}$, $\Gamma = \{Y, Z\}$, $F = \{q_2\}$ y pila inicial $Z$. $I$ y $q_0$ apilan una $Y$ por cada $a$ (transiciones 1 y 2), $q_1$ sólo desapila con $b$ (3 y 4) y $q_2$ no tiene salidas; la transición 6 acepta λ. La conversión se aplica a la versión normalizada del kit (`02_ADP_normalizado.jff`, lámina 218), como en las láminas.

![Diagrama de clase con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-clase.png)

Aceptación por **pila vacía**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | I → q0: `a, Z/YZ` | δ(I, a, Z) ∋ (q0, YZ) |
| $\color{red}{\textbf{2}}$ | q0 → q0: `a, Y/YY` | δ(q0, a, Y) ∋ (q0, YY) |
| $\color{teal}{\textbf{3}}$ | q0 → q1: `b, Y/λ` | δ(q0, b, Y) ∋ (q1, λ) |
| $\color{purple}{\textbf{4}}$ | q1 → q1: `b, Y/λ` | δ(q1, b, Y) ∋ (q1, λ) |
| $\color{orange}{\textbf{5}}$ | q1 → q2: `λ, Z/λ` | δ(q1, λ, Z) ∋ (q2, λ) |
| $\color{brown}{\textbf{6}}$ | I → q2: `λ, Z/λ` | δ(I, λ, Z) ∋ (q2, λ) |

**Original y normalizado (lámina 218).** El kit trae dos archivos que sólo difieren en las dos transiciones a $q_2$; ninguna consume entrada:

| # | Arista | `01_ADP_original.jff` | `02_ADP_normalizado.jff` |
|---:|---|---|---|
| $\color{orange}{\textbf{5}}$ | q1 → q2 | `λ, Z/Z` | `λ, Z/λ` |
| $\color{brown}{\textbf{6}}$ | I → q2 | `λ, Z/Z` | `λ, Z/λ` |
| | Configuración final | $(q_2, \lambda, Z)$ | $(q_2, \lambda, \lambda)$ |

El original acepta por estado final y deja $Z$; el normalizado lo retira, así que acepta el mismo lenguaje por estado final y por pila vacía. Se comprobó con el software que el original (por estado final) y el normalizado (por pila vacía) aceptan las mismas palabras de longitud ≤ 10. El normalizado ya cumple lo que pide *Convert to Grammar* de JFLAP (un solo estado final, al que se entra al retirar $Z$, y transiciones que retiran un símbolo y apilan cero o dos), así que se convirtió tal cual.

![AP original del kit (`clase-original.jff`): acepta por estado final y deja Z en la pila.](../../evidencias/practica7/diagramas/ap-gic-clase-original.png)

![Multiple Run del AP original del kit en JFLAP (estado final).](../../evidencias/practica7/jflap/ap-gic-clase-original.png)

**Normalización.** El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| $\color{blue}{\textbf{1}}$ | δ(I, a, Z) ∋ (q0, YZ) | `[IZI] → a [q0YI] [IZI]`<br>`[IZq0] → a [q0YI] [IZq0]`<br>`[IZq1] → a [q0YI] [IZq1]`<br>`[IZq2] → a [q0YI] [IZq2]`<br>`[IZI] → a [q0Yq0] [q0ZI]`<br>`[IZq0] → a [q0Yq0] [q0Zq0]`<br>… (16 en total) |
| $\color{red}{\textbf{2}}$ | δ(q0, a, Y) ∋ (q0, YY) | `[q0YI] → a [q0YI] [IYI]`<br>`[q0Yq0] → a [q0YI] [IYq0]`<br>`[q0Yq1] → a [q0YI] [IYq1]`<br>`[q0Yq2] → a [q0YI] [IYq2]`<br>`[q0YI] → a [q0Yq0] [q0YI]`<br>`[q0Yq0] → a [q0Yq0] [q0Yq0]`<br>… (16 en total) |
| $\color{teal}{\textbf{3}}$ | δ(q0, b, Y) ∋ (q1, λ) | `[q0Yq1] → b` |
| $\color{purple}{\textbf{4}}$ | δ(q1, b, Y) ∋ (q1, λ) | `[q1Yq1] → b` |
| $\color{orange}{\textbf{5}}$ | δ(q1, λ, Z) ∋ (q2, λ) | `[q1Zq2] → λ` |
| $\color{brown}{\textbf{6}}$ | δ(I, λ, Z) ∋ (q2, λ) | `[IZq2] → λ` |

Regla inicial: `S → [IZI]`, `S → [IZq0]`, `S → [IZq1]`, `S → [IZq2]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 40 producciones quedan 7; el símbolo inicial es $S$:

```text
S -> [IZq2]
[IZq2] -> a [q0Yq1] [q1Zq2] | λ
[q0Yq1] -> a [q0Yq1] [q1Yq1] | b
[q1Zq2] -> λ
[q1Yq1] -> b
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 4 producciones:

```text
S -> a [q0Yq1] | λ
[q0Yq1] -> a [q0Yq1] b | b
```

Es exactamente la tabla de la lámina 219 («Las seis reglas del kit llegan a $a^nb^n$»): $[I Z q_2]$ da el primer par o el caso vacío, $[q_0 Y q_1]$ los pares interiores y la primera $b$, $[q_1 Y q_1]$ cancela una $Y$ y $[q_1 Z q_2]$ es el vaciado al cierre. La gramática equivalente más corta que dan las láminas, $S \to aSb \mid \lambda$, genera lo mismo que el AP en todas las palabras de longitud ≤ 10 (comprobado con el software); es la que se convierte de vuelta a AP en el Ejercicio 1.2.

Con letras (como la guarda `clase-gic.jff`; A = [q0Yq1]):

```text
S -> aA | λ
A -> aAb | b
```

La gramática que exportó JFLAP tiene 6 producciones (con otros nombres de variables) y genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ 8: coinciden.

Son las seis reglas de la lámina 219 con letras: `S -> λ | aEA`, `E -> b | aEM`, `A -> λ`, `M -> b`, donde S = [IZq2], E = [q0Yq1], A = [q1Zq2] y M = [q1Yq1].

![Convert to Grammar de JFLAP sobre la copia normalizada de clase, con todas las producciones mostradas.](../../evidencias/practica7/jflap/ap-gic-clase-convertir.png)

**Mismas cadenas en los modelos** (la «GIC del software» es la forma compacta).

| Cadena | AP (software) | GIC (software) | AP (JFLAP) | GIC del software (JFLAP) | GIC de JFLAP (JFLAP) |
|---|---|---|---|---|---|
| λ | acepta | genera | Accept | — | — |
| `ab` | acepta | genera | Accept | Accept | Accept |
| `aabb` | acepta | genera | Accept | Accept | Accept |
| `aaabbb` | acepta | genera | Accept | Accept | Accept |
| `aaaabbbb` | acepta | genera | Accept | Accept | Accept |
| `abab` | rechaza | no genera | Reject | Reject | Reject |
| `aabbab` | rechaza | no genera | Reject | Reject | Reject |
| `a` | rechaza | no genera | Reject | Reject | Reject |
| `ba` | rechaza | no genera | Reject | Reject | Reject |
| `aab` | rechaza | no genera | Reject | Reject | Reject |

Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ 10.

![Multiple Run del AP de clase en JFLAP.](../../evidencias/practica7/jflap/ap-gic-clase-ap.png)

![Multiple Brute Force Parse de la gramática del software (clase-gic.jff).](../../evidencias/practica7/jflap/ap-gic-clase-gic.png)

**Derivación de `aabb`** en la forma compacta:

$S$ ⇒ `a [q0Yq1]` ⇒ `a a [q0Yq1] b` ⇒ $aabb$

**Recorrido de `aabb`** en el AP normalizado:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (I, aabb, Z) | inicial |
| 1 | (q0, abb, YZ) | $\color{blue}{\textbf{1}}$ `a, Z/YZ` |
| 2 | (q0, bb, YYZ) | $\color{red}{\textbf{2}}$ `a, Y/YY` |
| 3 | (q1, b, YZ) | $\color{teal}{\textbf{3}}$ `b, Y/λ` |
| 4 | (q1, λ, Z) | $\color{purple}{\textbf{4}}$ `b, Y/λ` |
| 5 | (q2, λ, λ) | $\color{orange}{\textbf{5}}$ `λ, Z/λ` |

**Recorrido de `aabb`** en el AP original (lámina 99; termina en $q_2$ con $Z$ en la pila):

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (I, aabb, Z) | inicial |
| 1 | (q0, abb, YZ) | $\color{blue}{\textbf{1}}$ `a, Z/YZ` |
| 2 | (q0, bb, YYZ) | $\color{red}{\textbf{2}}$ `a, Y/YY` |
| 3 | (q1, b, YZ) | $\color{teal}{\textbf{3}}$ `b, Y/λ` |
| 4 | (q1, λ, Z) | $\color{purple}{\textbf{4}}$ `b, Y/λ` |
| 5 | (q2, λ, Z) | $\color{orange}{\textbf{5}}$ `λ, Z/Z` |

## Reactivo 368

**Lenguaje:** $N(M)$. AP de la figura 1 de la Lista 6, con las transiciones numeradas como en las láminas 232 a 240 de la Unidad II (Hurtado Avilés, 2026). El símbolo inicial de pila $\alpha_0$ se escribe $Z$ en los archivos porque JFLAP usa $Z$. Acepta por pila vacía.

![Diagrama de 368 con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-368.png)

Aceptación por **pila vacía**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | A → A: `0, Z/0` | δ(A, 0, Z) ∋ (A, 0) |
| $\color{red}{\textbf{2}}$ | A → A: `1, Z/1` | δ(A, 1, Z) ∋ (A, 1) |
| $\color{teal}{\textbf{3}}$ | A → A: `0, 1/λ` | δ(A, 0, 1) ∋ (A, λ) |
| $\color{purple}{\textbf{4}}$ | A → B: `1, 0/00` | δ(A, 1, 0) ∋ (B, 00) |
| $\color{orange}{\textbf{5}}$ | A → B: `0, 1/λ` | δ(A, 0, 1) ∋ (B, λ) |
| $\color{brown}{\textbf{6}}$ | B → A: `0, 1/10` | δ(B, 0, 1) ∋ (A, 10) |
| $\color{magenta}{\textbf{7}}$ | B → A: `1, 0/01` | δ(B, 1, 0) ∋ (A, 01) |
| $\color{olive}{\textbf{8}}$ | B → B: `0, 0/λ` | δ(B, 0, 0) ∋ (B, λ) |
| $\color{violet}{\textbf{9}}$ | B → B: `1, 1/λ` | δ(B, 1, 1) ∋ (B, λ) |

**Normalización.** El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| $\color{blue}{\textbf{1}}$ | δ(A, 0, Z) ∋ (A, 0) | `[AZA] → 0 [A0A]`<br>`[AZB] → 0 [A0B]` |
| $\color{red}{\textbf{2}}$ | δ(A, 1, Z) ∋ (A, 1) | `[AZA] → 1 [A1A]`<br>`[AZB] → 1 [A1B]` |
| $\color{teal}{\textbf{3}}$ | δ(A, 0, 1) ∋ (A, λ) | `[A1A] → 0` |
| $\color{purple}{\textbf{4}}$ | δ(A, 1, 0) ∋ (B, 00) | `[A0A] → 1 [B0A] [A0A]`<br>`[A0B] → 1 [B0A] [A0B]`<br>`[A0A] → 1 [B0B] [B0A]`<br>`[A0B] → 1 [B0B] [B0B]` |
| $\color{orange}{\textbf{5}}$ | δ(A, 0, 1) ∋ (B, λ) | `[A1B] → 0` |
| $\color{brown}{\textbf{6}}$ | δ(B, 0, 1) ∋ (A, 10) | `[B1A] → 0 [A1A] [A0A]`<br>`[B1B] → 0 [A1A] [A0B]`<br>`[B1A] → 0 [A1B] [B0A]`<br>`[B1B] → 0 [A1B] [B0B]` |
| $\color{magenta}{\textbf{7}}$ | δ(B, 1, 0) ∋ (A, 01) | `[B0A] → 1 [A0A] [A1A]`<br>`[B0B] → 1 [A0A] [A1B]`<br>`[B0A] → 1 [A0B] [B1A]`<br>`[B0B] → 1 [A0B] [B1B]` |
| $\color{olive}{\textbf{8}}$ | δ(B, 0, 0) ∋ (B, λ) | `[B0B] → 0` |
| $\color{violet}{\textbf{9}}$ | δ(B, 1, 1) ∋ (B, λ) | `[B1B] → 1` |

Regla inicial: `S → [AZA]`, `S → [AZB]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 22 producciones quedan 13; el símbolo inicial es $S$:

```text
S -> [AZA] | [AZB]
[AZA] -> 1 [A1A]
[AZB] -> 0 [A0B] | 1 [A1B]
[A0B] -> 1 [B0B] [B0B]
[A1A] -> 0
[A1B] -> 0
[B0B] -> 1 [A0B] [B1B] | 0
[B1B] -> 0 [A1A] [A0B] | 0 [A1B] [B0B] | 1
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 9 producciones:

```text
S -> 10 | [AZB]
[AZB] -> 0 1 [B0B] [B0B] | 10
[B0B] -> 1 1 [B0B] [B0B] [B1B] | 0
[B1B] -> 0 0 1 [B0B] [B0B] | 0 0 [B0B] | 1
```

Las 22 producciones incluyen las dos iniciales, como dice la lámina 238. Las variables que no generan cadenas terminales son `[A0A]`, `[B0A]`, `[B1A]`, las mismas que señala la lámina. Con los nombres de esa lámina (Q = `[A0B]`, V = `[B0B]`, X = `[B1B]`), la gramática abreviada es:

```text
S -> 10 | 0Q
Q -> 1VV
V -> 0 | 1QX
X -> 1 | 00Q | 00V
```

y genera lo mismo que el AP en todas las palabras de longitud ≤ 10 (comprobado con el software).

Con letras (como la guarda `368-gic.jff`; A = [AZB], B = [B0B], C = [B1B]):

```text
S -> 10 | A
A -> 01BB | 10
B -> 11BBC | 0
C -> 001BB | 00B | 1
```

La gramática que exportó JFLAP tiene 17 producciones (con otros nombres de variables) y genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ 8: coinciden.

![Convert to Grammar de JFLAP sobre la copia normalizada de 368, con todas las producciones mostradas.](../../evidencias/practica7/jflap/ap-gic-368-convertir.png)

**Mismas cadenas en los modelos** (la «GIC del software» es la forma compacta).

| Cadena | AP (software) | GIC (software) | AP (JFLAP) | GIC del software (JFLAP) | GIC de JFLAP (JFLAP) |
|---|---|---|---|---|---|
| `10` | acepta | genera | Accept | Accept | Accept |
| `0100` | acepta | genera | Accept | Accept | Accept |
| `01011001` | acepta | genera | Accept | Accept | Accept |
| `0101100000` | acepta | genera | Accept | Accept | Accept |
| `0111000000` | acepta | genera | Accept | Accept | Accept |
| `0` | rechaza | no genera | Reject | Reject | Reject |
| `000011` | rechaza | no genera | Reject | Reject | Reject |
| `010101` | rechaza | no genera | Reject | Reject | Reject |
| `1000000` | rechaza | no genera | Reject | Reject | Reject |
| `1111111` | rechaza | no genera | Reject | Reject | Reject |

Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ 10.

![Multiple Run del AP de 368 en JFLAP.](../../evidencias/practica7/jflap/ap-gic-368-ap.png)

![Multiple Brute Force Parse de la gramática del software (368-gic.jff).](../../evidencias/practica7/jflap/ap-gic-368-gic.png)

**`0100` en paralelo (lámina 239).** Cada transición del recorrido aceptado del AP corresponde a una producción de la derivación más a la izquierda en la gramática de tripletas. El paso 0 usa la regla inicial $S \to [AZB]$ (en las láminas, $[A\alpha_0B]$):

| Paso | Transición | Configuración del AP | Forma sentencial |
|---:|---|---|---|
| 0 | inicial | (A, 0100, Z) | `[AZB]` |
| 1 | $\color{blue}{\textbf{1}}$ `0, Z/0` | (A, 100, 0) | `0 [A0B]` |
| 2 | $\color{purple}{\textbf{4}}$ `1, 0/00` | (B, 00, 00) | `0 1 [B0B] [B0B]` |
| 3 | $\color{olive}{\textbf{8}}$ `0, 0/λ` | (B, 0, 0) | `0 1 0 [B0B]` |
| 4 | $\color{olive}{\textbf{8}}$ `0, 0/λ` | (B, λ, λ) | `0100` |

Derivación completa: `S` ⇒ `[AZB]` ⇒ `0 [A0B]` ⇒ `0 1 [B0B] [B0B]` ⇒ `0 1 0 [B0B]` ⇒ `0100`

**010101: un control que detecta el error (lámina 240).** El AP rechaza `010101`: después de la transición 7 queda en $(A, 01, 01)$ y no hay transición para leer 0 con 0 en la cima. La gramática de tripletas tampoco lo genera:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (A, 010101, Z) | inicial |
| 1 | (A, 10101, 0) | $\color{blue}{\textbf{1}}$ `0, Z/0` |
| 2 | (B, 0101, 00) | $\color{purple}{\textbf{4}}$ `1, 0/00` |
| 3 | (B, 101, 0) | $\color{olive}{\textbf{8}}$ `0, 0/λ` |
| 4 | (A, 01, 01) | $\color{magenta}{\textbf{7}}$ `1, 0/01` |

La transición 7, $\delta(B, 1, 0) \ni (A, 01)$, con $r = B$ y $q = B$ aporta `[B0B] → 1 [A0B] [B1B]`. Si al copiarla se escribe el estado de llegada de la transición a la izquierda y no al principio de la primera tripleta, queda `[B0A] → 1 [B0B] [B1B]`. Con ese único cambio en las 22 producciones, la gramática sí genera `010101`:

`S` ⇒ `[AZA]` ⇒ `0 [A0A]` ⇒ `0 1 [B0B] [B0A]` ⇒ `0 1 0 [B0A]` ⇒ `0 1 0 1 [B0B] [B1B]` ⇒ `0 1 0 1 0 [B1B]` ⇒ `010101`

Entre las palabras de longitud ≤ 8, la gramática con el error genera `010101`, `01010000`, `01101100`, que el AP rechaza, y deja de generar `01011001`, `01110010`, que el AP acepta. La comprobación con cadenas que el AP rechaza es la que descubre el error.

## Reactivo 369

**Lenguaje:** $N(M)$. AP de la figura 2 de la Lista 6 ($\alpha_0$ se escribe $Z$). Acepta por pila vacía.

![Diagrama de 369 con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-369.png)

Aceptación por **pila vacía**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | A → A: `0, Z/0` | δ(A, 0, Z) ∋ (A, 0) |
| $\color{red}{\textbf{2}}$ | A → A: `1, Z/1` | δ(A, 1, Z) ∋ (A, 1) |
| $\color{teal}{\textbf{3}}$ | A → A: `1, 1/λ` | δ(A, 1, 1) ∋ (A, λ) |
| $\color{purple}{\textbf{4}}$ | A → A: `0, 0/λ` | δ(A, 0, 0) ∋ (A, λ) |
| $\color{orange}{\textbf{5}}$ | A → B: `1, 0/00` | δ(A, 1, 0) ∋ (B, 00) |
| $\color{brown}{\textbf{6}}$ | A → B: `0, 1/11` | δ(A, 0, 1) ∋ (B, 11) |
| $\color{magenta}{\textbf{7}}$ | B → B: `1, 0/1` | δ(B, 1, 0) ∋ (B, 1) |
| $\color{olive}{\textbf{8}}$ | B → B: `0, 1/0` | δ(B, 0, 1) ∋ (B, 0) |
| $\color{violet}{\textbf{9}}$ | B → A: `1, 1/11` | δ(B, 1, 1) ∋ (A, 11) |
| $\color{black}{\textbf{10}}$ | B → A: `0, 0/00` | δ(B, 0, 0) ∋ (A, 00) |

**Normalización.** El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| $\color{blue}{\textbf{1}}$ | δ(A, 0, Z) ∋ (A, 0) | `[AZA] → 0 [A0A]`<br>`[AZB] → 0 [A0B]` |
| $\color{red}{\textbf{2}}$ | δ(A, 1, Z) ∋ (A, 1) | `[AZA] → 1 [A1A]`<br>`[AZB] → 1 [A1B]` |
| $\color{teal}{\textbf{3}}$ | δ(A, 1, 1) ∋ (A, λ) | `[A1A] → 1` |
| $\color{purple}{\textbf{4}}$ | δ(A, 0, 0) ∋ (A, λ) | `[A0A] → 0` |
| $\color{orange}{\textbf{5}}$ | δ(A, 1, 0) ∋ (B, 00) | `[A0A] → 1 [B0A] [A0A]`<br>`[A0B] → 1 [B0A] [A0B]`<br>`[A0A] → 1 [B0B] [B0A]`<br>`[A0B] → 1 [B0B] [B0B]` |
| $\color{brown}{\textbf{6}}$ | δ(A, 0, 1) ∋ (B, 11) | `[A1A] → 0 [B1A] [A1A]`<br>`[A1B] → 0 [B1A] [A1B]`<br>`[A1A] → 0 [B1B] [B1A]`<br>`[A1B] → 0 [B1B] [B1B]` |
| $\color{magenta}{\textbf{7}}$ | δ(B, 1, 0) ∋ (B, 1) | `[B0A] → 1 [B1A]`<br>`[B0B] → 1 [B1B]` |
| $\color{olive}{\textbf{8}}$ | δ(B, 0, 1) ∋ (B, 0) | `[B1A] → 0 [B0A]`<br>`[B1B] → 0 [B0B]` |
| $\color{violet}{\textbf{9}}$ | δ(B, 1, 1) ∋ (A, 11) | `[B1A] → 1 [A1A] [A1A]`<br>`[B1B] → 1 [A1A] [A1B]`<br>`[B1A] → 1 [A1B] [B1A]`<br>`[B1B] → 1 [A1B] [B1B]` |
| $\color{black}{\textbf{10}}$ | δ(B, 0, 0) ∋ (A, 00) | `[B0A] → 0 [A0A] [A0A]`<br>`[B0B] → 0 [A0A] [A0B]`<br>`[B0A] → 0 [A0B] [B0A]`<br>`[B0B] → 0 [A0B] [B0B]` |

Regla inicial: `S → [AZA]`, `S → [AZB]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 28 producciones quedan 11; el símbolo inicial es $S$:

```text
S -> [AZA]
[AZA] -> 0 [A0A] | 1 [A1A]
[A0A] -> 0 | 1 [B0A] [A0A]
[A1A] -> 1 | 0 [B1A] [A1A]
[B0A] -> 1 [B1A] | 0 [A0A] [A0A]
[B1A] -> 0 [B0A] | 1 [A1A] [A1A]
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 10 producciones:

```text
S -> 0 [A0A] | 1 [A1A]
[A0A] -> 0 | 1 [B0A] [A0A]
[A1A] -> 1 | 0 [B1A] [A1A]
[B0A] -> 1 [B1A] | 0 [A0A] [A0A]
[B1A] -> 0 [B0A] | 1 [A1A] [A1A]
```

Con letras (como la guarda `369-gic.jff`; A = [A0A], B = [A1A], C = [B0A], D = [B1A]):

```text
S -> 0A | 1B
A -> 0 | 1CA
B -> 1 | 0DB
C -> 1D | 0AA
D -> 0C | 1BB
```

La gramática que exportó JFLAP tiene 25 producciones (con otros nombres de variables) y genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ 8: coinciden.

![Convert to Grammar de JFLAP sobre la copia normalizada de 369, con todas las producciones mostradas.](../../evidencias/practica7/jflap/ap-gic-369-convertir.png)

**Mismas cadenas en los modelos** (la «GIC del software» es la forma compacta).

| Cadena | AP (software) | GIC (software) | AP (JFLAP) | GIC del software (JFLAP) | GIC de JFLAP (JFLAP) |
|---|---|---|---|---|---|
| `00` | acepta | genera | Accept | Accept | Accept |
| `0111110` | acepta | genera | Accept | Accept | Accept |
| `011011110` | acepta | genera | Accept | Accept | Accept |
| `0110100000` | acepta | genera | Accept | Accept | Accept |
| `1011101111` | acepta | genera | Accept | Accept | Accept |
| `0` | rechaza | no genera | Reject | Reject | Reject |
| `000010` | rechaza | no genera | Reject | Reject | Reject |
| `0000010` | rechaza | no genera | Reject | Reject | Reject |
| `1000000` | rechaza | no genera | Reject | Reject | Reject |
| `1111111` | rechaza | no genera | Reject | Reject | Reject |

Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ 10.

![Multiple Run del AP de 369 en JFLAP.](../../evidencias/practica7/jflap/ap-gic-369-ap.png)

![Multiple Brute Force Parse de la gramática del software (369-gic.jff).](../../evidencias/practica7/jflap/ap-gic-369-gic.png)

**Derivación de `00`** en la forma compacta:

$S$ ⇒ `0 [A0A]` ⇒ $00$

**Recorrido de `00`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (A, 00, Z) | inicial |
| 1 | (A, 0, 0) | $\color{blue}{\textbf{1}}$ `0, Z/0` |
| 2 | (A, λ, λ) | $\color{purple}{\textbf{4}}$ `0, 0/λ` |

## Puntaje adicional: AP propio de la Práctica 6 (ejercicio 357 de la Lista 5)

**Lenguaje:** $L = \{a^nb^ma^n : m, n \ge 1\}$. Diseñado en la Práctica 6: apila una $A$ por cada $a$ inicial, lee las $b$ exigiendo una $A$ en la cima, retira una $A$ por cada $a$ final y vacía la pila con $\lambda, Z/\lambda$.

![Diagrama de 357 con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-357.png)

Aceptación por **pila vacía**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | q0 → q0: `a, Z/AZ` | δ(q0, a, Z) ∋ (q0, AZ) |
| $\color{red}{\textbf{2}}$ | q0 → q0: `a, A/AA` | δ(q0, a, A) ∋ (q0, AA) |
| $\color{teal}{\textbf{3}}$ | q0 → q1: `b, A/A` | δ(q0, b, A) ∋ (q1, A) |
| $\color{purple}{\textbf{4}}$ | q1 → q1: `b, A/A` | δ(q1, b, A) ∋ (q1, A) |
| $\color{orange}{\textbf{5}}$ | q1 → q2: `a, A/λ` | δ(q1, a, A) ∋ (q2, λ) |
| $\color{brown}{\textbf{6}}$ | q2 → q2: `a, A/λ` | δ(q2, a, A) ∋ (q2, λ) |
| $\color{magenta}{\textbf{7}}$ | q2 → q2: `λ, Z/λ` | δ(q2, λ, Z) ∋ (q2, λ) |

**Normalización.** El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| $\color{blue}{\textbf{1}}$ | δ(q0, a, Z) ∋ (q0, AZ) | `[q0Zq0] → a [q0Aq0] [q0Zq0]`<br>`[q0Zq1] → a [q0Aq0] [q0Zq1]`<br>`[q0Zq2] → a [q0Aq0] [q0Zq2]`<br>`[q0Zq0] → a [q0Aq1] [q1Zq0]`<br>`[q0Zq1] → a [q0Aq1] [q1Zq1]`<br>`[q0Zq2] → a [q0Aq1] [q1Zq2]`<br>… (9 en total) |
| $\color{red}{\textbf{2}}$ | δ(q0, a, A) ∋ (q0, AA) | `[q0Aq0] → a [q0Aq0] [q0Aq0]`<br>`[q0Aq1] → a [q0Aq0] [q0Aq1]`<br>`[q0Aq2] → a [q0Aq0] [q0Aq2]`<br>`[q0Aq0] → a [q0Aq1] [q1Aq0]`<br>`[q0Aq1] → a [q0Aq1] [q1Aq1]`<br>`[q0Aq2] → a [q0Aq1] [q1Aq2]`<br>… (9 en total) |
| $\color{teal}{\textbf{3}}$ | δ(q0, b, A) ∋ (q1, A) | `[q0Aq0] → b [q1Aq0]`<br>`[q0Aq1] → b [q1Aq1]`<br>`[q0Aq2] → b [q1Aq2]` |
| $\color{purple}{\textbf{4}}$ | δ(q1, b, A) ∋ (q1, A) | `[q1Aq0] → b [q1Aq0]`<br>`[q1Aq1] → b [q1Aq1]`<br>`[q1Aq2] → b [q1Aq2]` |
| $\color{orange}{\textbf{5}}$ | δ(q1, a, A) ∋ (q2, λ) | `[q1Aq2] → a` |
| $\color{brown}{\textbf{6}}$ | δ(q2, a, A) ∋ (q2, λ) | `[q2Aq2] → a` |
| $\color{magenta}{\textbf{7}}$ | δ(q2, λ, Z) ∋ (q2, λ) | `[q2Zq2] → λ` |

Regla inicial: `S → [q0Zq0]`, `S → [q0Zq1]`, `S → [q0Zq2]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 30 producciones quedan 8; el símbolo inicial es $S$:

```text
S -> [q0Zq2]
[q0Zq2] -> a [q0Aq2] [q2Zq2]
[q0Aq2] -> a [q0Aq2] [q2Aq2] | b [q1Aq2]
[q2Zq2] -> λ
[q2Aq2] -> a
[q1Aq2] -> b [q1Aq2] | a
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 5 producciones:

```text
S -> a [q0Aq2]
[q0Aq2] -> a [q0Aq2] a | b [q1Aq2]
[q1Aq2] -> b [q1Aq2] | a
```

Con letras (como la guarda `357-gic.jff`; A = [q0Aq2], B = [q1Aq2]):

```text
S -> aA
A -> aAa | bB
B -> bB | a
```

La gramática que exportó JFLAP tiene 19 producciones (con otros nombres de variables) y genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ 8: coinciden.

![Convert to Grammar de JFLAP sobre la copia normalizada de 357, con todas las producciones mostradas.](../../evidencias/practica7/jflap/ap-gic-357-convertir.png)

**Mismas cadenas en los modelos** (la «GIC del software» es la forma compacta).

| Cadena | AP (software) | GIC (software) | AP (JFLAP) | GIC del software (JFLAP) | GIC de JFLAP (JFLAP) |
|---|---|---|---|---|---|
| `aba` | acepta | genera | Accept | Accept | Accept |
| `aaabaaa` | acepta | genera | Accept | Accept | Accept |
| `aaaabaaaa` | acepta | genera | Accept | Accept | Accept |
| `aabbbbbbaa` | acepta | genera | Accept | Accept | Accept |
| `abbbbbbbbba` | acepta | genera | Accept | Accept | Accept |
| `a` | rechaza | no genera | Reject | Reject | Reject |
| `aaaabb` | rechaza | no genera | Reject | Reject | Reject |
| `aaaaaba` | rechaza | no genera | Reject | Reject | Reject |
| `baaaaba` | rechaza | no genera | Reject | Reject | Reject |
| `bbbbbbb` | rechaza | no genera | Reject | Reject | Reject |

Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ 11.

![Multiple Run del AP de 357 en JFLAP.](../../evidencias/practica7/jflap/ap-gic-357-ap.png)

![Multiple Brute Force Parse de la gramática del software (357-gic.jff).](../../evidencias/practica7/jflap/ap-gic-357-gic.png)

**Derivación de `aba`** en la forma compacta:

$S$ ⇒ `a [q0Aq2]` ⇒ `a b [q1Aq2]` ⇒ $aba$

**Recorrido de `aba`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, aba, Z) | inicial |
| 1 | (q0, ba, AZ) | $\color{blue}{\textbf{1}}$ `a, Z/AZ` |
| 2 | (q1, a, AZ) | $\color{teal}{\textbf{3}}$ `b, A/A` |
| 3 | (q2, λ, Z) | $\color{orange}{\textbf{5}}$ `a, A/λ` |
| 4 | (q2, λ, λ) | $\color{magenta}{\textbf{7}}$ `λ, Z/λ` |
