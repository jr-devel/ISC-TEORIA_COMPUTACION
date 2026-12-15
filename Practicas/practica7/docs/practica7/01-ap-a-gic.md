# Ejercicio 1.1. De un autómata de pila a una gramática

**Construcción** (Hopcroft et al., 2007, teorema 6.14). La variable $[pXq]$ genera las palabras con las que el AP pasa del estado $p$ al $q$ retirando $X$ de la cima sin tocar lo que hay debajo. La regla inicial es $S \to [q_0 Z p]$ para todo estado $p$. Una transición $\delta(q, a, X) \ni (r, Y_1 \cdots Y_k)$ aporta $[q X r_k] \to a\,[r Y_1 r_1][r_1 Y_2 r_2] \cdots [r_{k-1} Y_k r_k]$ para toda elección de estados $r_1, \dots, r_k$; si $k = 0$, aporta $[q X r] \to a$. La construcción supone que el AP acepta **por pila vacía** y que cada transición retira **exactamente un símbolo**. Si no es así, primero se normaliza:

- **Criterio.** Si el AP acepta por estado final, se construye uno equivalente por pila vacía (teorema 6.11): estado inicial nuevo $p_0$ que pone $Z$ sobre un fondo nuevo $X$, y desde cada estado final transiciones λ a $v_0$, que vacía toda la pila. El fondo nuevo evita que el AP original acepte por vaciar la pila en un estado no final.
- **Retiros.** Una transición que no retira nada (λ en la cima) se cambia por una por cada símbolo $Y$ de la pila que retira $Y$ y apila $\gamma Y$.

Las transiciones se numeran y colorean; cada producción lleva el número y el color de la transición que la aporta. Después se quitan los símbolos inútiles (variables que no generan ninguna cadena terminal o que no se alcanzan desde $S$), que en esta construcción son la mayoría. Todo lo calcula `src/nucleo/gramatica.py` (`ap_a_gramatica`), la misma función que usa el software.

**Comprobación con JFLAP.** *Convert → Convert to Grammar* exige un AP con un solo estado final, al que se entra al retirar el fondo $Z$, y transiciones que retiran un símbolo y apilan cero o dos. Para cada caso se preparó esa copia (`*-jflap.jff`), JFLAP construyó y exportó su gramática (`*-jflap-gic.jff`, ya sin las producciones inútiles) y se corrieron las mismas cadenas en el AP, en la gramática del software y en la de JFLAP. *Multiple Brute Force Parse* no evalúa la cadena vacía; λ se comprobó con *Multiple Run* en el AP y con el analizador del software.

## Ejemplo de clase

**Lenguaje:** $L = \{a^nb^n : n \ge 0\}$. Apila un 1 por cada $a$ (transición 1) y retira uno por cada $b$ (2 y 3). Al ver el fondo $Z$, lo retira y entra al estado final $q_2$ (4 y 5); la transición 4 acepta λ. La presentación `Conversion_ADP_GIC_2027-1.pptx` no venía con el material de la práctica, así que el AP se diseñó para cumplir lo que fija el enunciado: aceptar λ, `ab` y `aabb` y rechazar `abab` y `aabbab`.

![Diagrama de clase con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-clase.png)

Aceptación por **estado final**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | q0 → q0: `a, λ/1` | δ(q0, a, λ) ∋ (q0, 1) |
| $\color{red}{\textbf{2}}$ | q0 → q1: `b, 1/λ` | δ(q0, b, 1) ∋ (q1, λ) |
| $\color{teal}{\textbf{3}}$ | q1 → q1: `b, 1/λ` | δ(q1, b, 1) ∋ (q1, λ) |
| $\color{purple}{\textbf{4}}$ | q0 → q2: `λ, Z/λ` | δ(q0, λ, Z) ∋ (q2, λ) |
| $\color{orange}{\textbf{5}}$ | q1 → q2: `λ, Z/λ` | δ(q1, λ, Z) ∋ (q2, λ) |

**Normalización.** El AP acepta por estado final. Se construye uno equivalente por pila vacía: estado inicial nuevo p0 con fondo nuevo X (debajo de Z, para que el AP original nunca vacíe la pila por su cuenta) y, desde cada estado final, transiciones λ a v0, que retira todo lo que quede. Se normalizaron las transiciones para que cada una retire exactamente un símbolo.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| aux. | δ(p0, λ, X) ∋ (q0, ZX) | `[p0Xp0] → [q0Zp0] [p0Xp0]`<br>`[p0Xq0] → [q0Zp0] [p0Xq0]`<br>`[p0Xq1] → [q0Zp0] [p0Xq1]`<br>`[p0Xq2] → [q0Zp0] [p0Xq2]`<br>`[p0Xv0] → [q0Zp0] [p0Xv0]`<br>`[p0Xp0] → [q0Zq0] [q0Xp0]`<br>… (25 en total) |
| $\color{blue}{\textbf{1}}$ | δ(q0, a, 1) ∋ (q0, 11) | `[q01p0] → a [q01p0] [p01p0]`<br>`[q01q0] → a [q01p0] [p01q0]`<br>`[q01q1] → a [q01p0] [p01q1]`<br>`[q01q2] → a [q01p0] [p01q2]`<br>`[q01v0] → a [q01p0] [p01v0]`<br>`[q01p0] → a [q01q0] [q01p0]`<br>… (25 en total) |
| $\color{blue}{\textbf{1}}$ | δ(q0, a, X) ∋ (q0, 1X) | `[q0Xp0] → a [q01p0] [p0Xp0]`<br>`[q0Xq0] → a [q01p0] [p0Xq0]`<br>`[q0Xq1] → a [q01p0] [p0Xq1]`<br>`[q0Xq2] → a [q01p0] [p0Xq2]`<br>`[q0Xv0] → a [q01p0] [p0Xv0]`<br>`[q0Xp0] → a [q01q0] [q0Xp0]`<br>… (25 en total) |
| $\color{blue}{\textbf{1}}$ | δ(q0, a, Z) ∋ (q0, 1Z) | `[q0Zp0] → a [q01p0] [p0Zp0]`<br>`[q0Zq0] → a [q01p0] [p0Zq0]`<br>`[q0Zq1] → a [q01p0] [p0Zq1]`<br>`[q0Zq2] → a [q01p0] [p0Zq2]`<br>`[q0Zv0] → a [q01p0] [p0Zv0]`<br>`[q0Zp0] → a [q01q0] [q0Zp0]`<br>… (25 en total) |
| $\color{red}{\textbf{2}}$ | δ(q0, b, 1) ∋ (q1, λ) | `[q01q1] → b` |
| $\color{teal}{\textbf{3}}$ | δ(q1, b, 1) ∋ (q1, λ) | `[q11q1] → b` |
| $\color{purple}{\textbf{4}}$ | δ(q0, λ, Z) ∋ (q2, λ) | `[q0Zq2] → λ` |
| $\color{orange}{\textbf{5}}$ | δ(q1, λ, Z) ∋ (q2, λ) | `[q1Zq2] → λ` |
| aux. | δ(q2, λ, 1) ∋ (v0, λ) | `[q21v0] → λ` |
| aux. | δ(q2, λ, X) ∋ (v0, λ) | `[q2Xv0] → λ` |
| aux. | δ(q2, λ, Z) ∋ (v0, λ) | `[q2Zv0] → λ` |
| aux. | δ(v0, λ, 1) ∋ (v0, λ) | `[v01v0] → λ` |
| aux. | δ(v0, λ, X) ∋ (v0, λ) | `[v0Xv0] → λ` |
| aux. | δ(v0, λ, Z) ∋ (v0, λ) | `[v0Zv0] → λ` |

Regla inicial: `S → [p0Xp0]`, `S → [p0Xq0]`, `S → [p0Xq1]`, `S → [p0Xq2]`, `S → [p0Xv0]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 115 producciones quedan 9; el símbolo inicial es $S$:

```text
S -> [p0Xv0]
[p0Xv0] -> [q0Zq2] [q2Xv0]
[q0Zq2] -> a [q01q1] [q1Zq2] | λ
[q2Xv0] -> λ
[q01q1] -> a [q01q1] [q11q1] | b
[q11q1] -> b
[q1Zq2] -> λ
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 4 producciones:

```text
S -> a [q01q1] | λ
[q01q1] -> a [q01q1] b | b
```

Con letras (como la guarda `clase-gic.jff`; A = [q01q1]):

```text
S -> aA | λ
A -> aAb | b
```

La gramática que exportó JFLAP tiene 10 producciones (con otros nombres de variables) y genera lo mismo que la del software en todas las palabras no vacías de longitud ≤ 8: coinciden.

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

**Derivación de `ab`** en la forma compacta:

$S$ ⇒ `a [q01q1]` ⇒ $ab$

**Recorrido de `ab`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, ab, Z) | inicial |
| 1 | (q0, b, 1Z) | $\color{blue}{\textbf{1}}$ `a, λ/1` |
| 2 | (q1, λ, Z) | $\color{red}{\textbf{2}}$ `b, 1/λ` |
| 3 | (q2, λ, λ) | $\color{orange}{\textbf{5}}$ `λ, Z/λ` |

## Reactivo 368

**Lenguaje:** $N(M)$. AP de la figura 1 de la Lista 6 ($\alpha_0$ se escribe $Z$). Acepta por pila vacía.

![Diagrama de 368 con las transiciones numeradas y coloreadas.](../../evidencias/practica7/diagramas/ap-gic-368.png)

Aceptación por **pila vacía**.

| # | Transición | δ |
|---:|---|---|
| $\color{blue}{\textbf{1}}$ | A → A: `0, Z/0` | δ(A, 0, Z) ∋ (A, 0) |
| $\color{red}{\textbf{2}}$ | A → A: `1, Z/1` | δ(A, 1, Z) ∋ (A, 1) |
| $\color{teal}{\textbf{3}}$ | A → A: `0, 1/λ` | δ(A, 0, 1) ∋ (A, λ) |
| $\color{purple}{\textbf{4}}$ | A → B: `1, 0/00` | δ(A, 1, 0) ∋ (B, 00) |
| $\color{orange}{\textbf{5}}$ | A → B: `0, 1/λ` | δ(A, 0, 1) ∋ (B, λ) |
| $\color{brown}{\textbf{6}}$ | B → B: `0, 0/λ` | δ(B, 0, 0) ∋ (B, λ) |
| $\color{magenta}{\textbf{7}}$ | B → B: `1, 1/λ` | δ(B, 1, 1) ∋ (B, λ) |
| $\color{olive}{\textbf{8}}$ | B → A: `0, 1/10` | δ(B, 0, 1) ∋ (A, 10) |
| $\color{violet}{\textbf{9}}$ | B → A: `1, 0/01` | δ(B, 1, 0) ∋ (A, 01) |

**Normalización.** El AP ya acepta por pila vacía: la construcción de ternas se aplica directamente.

**Producciones que aporta cada transición** (antes de quitar las inútiles; las auxiliares de la normalización van sin número):

| # | Transición normalizada | Producciones |
|---|---|---|
| $\color{blue}{\textbf{1}}$ | δ(A, 0, Z) ∋ (A, 0) | `[AZA] → 0 [A0A]`<br>`[AZB] → 0 [A0B]` |
| $\color{red}{\textbf{2}}$ | δ(A, 1, Z) ∋ (A, 1) | `[AZA] → 1 [A1A]`<br>`[AZB] → 1 [A1B]` |
| $\color{teal}{\textbf{3}}$ | δ(A, 0, 1) ∋ (A, λ) | `[A1A] → 0` |
| $\color{purple}{\textbf{4}}$ | δ(A, 1, 0) ∋ (B, 00) | `[A0A] → 1 [B0A] [A0A]`<br>`[A0B] → 1 [B0A] [A0B]`<br>`[A0A] → 1 [B0B] [B0A]`<br>`[A0B] → 1 [B0B] [B0B]` |
| $\color{orange}{\textbf{5}}$ | δ(A, 0, 1) ∋ (B, λ) | `[A1B] → 0` |
| $\color{brown}{\textbf{6}}$ | δ(B, 0, 0) ∋ (B, λ) | `[B0B] → 0` |
| $\color{magenta}{\textbf{7}}$ | δ(B, 1, 1) ∋ (B, λ) | `[B1B] → 1` |
| $\color{olive}{\textbf{8}}$ | δ(B, 0, 1) ∋ (A, 10) | `[B1A] → 0 [A1A] [A0A]`<br>`[B1B] → 0 [A1A] [A0B]`<br>`[B1A] → 0 [A1B] [B0A]`<br>`[B1B] → 0 [A1B] [B0B]` |
| $\color{violet}{\textbf{9}}$ | δ(B, 1, 0) ∋ (A, 01) | `[B0A] → 1 [A0A] [A1A]`<br>`[B0B] → 1 [A0A] [A1B]`<br>`[B0A] → 1 [A0B] [B1A]`<br>`[B0B] → 1 [A0B] [B1B]` |

Regla inicial: `S → [AZA]`, `S → [AZB]`.

**Gramática simplificada.** Al quitar los símbolos inútiles, de 22 producciones quedan 13; el símbolo inicial es $S$:

```text
S -> [AZA] | [AZB]
[AZA] -> 1 [A1A]
[AZB] -> 0 [A0B] | 1 [A1B]
[A0B] -> 1 [B0B] [B0B]
[A1A] -> 0
[A1B] -> 0
[B0B] -> 0 | 1 [A0B] [B1B]
[B1B] -> 1 | 0 [A1A] [A0B] | 0 [A1B] [B0B]
```

**Forma compacta.** Para leerla mejor, se sustituye cada variable que tiene una sola producción (y no se menciona a sí misma) por su lado derecho, y si $S$ sólo deriva otra variable, esa variable pasa a ser $S$. El lenguaje no cambia; quedan 9 producciones:

```text
S -> 10 | [AZB]
[AZB] -> 0 1 [B0B] [B0B] | 10
[B0B] -> 0 | 1 1 [B0B] [B0B] [B1B]
[B1B] -> 1 | 0 0 1 [B0B] [B0B] | 0 0 [B0B]
```

Con letras (como la guarda `368-gic.jff`; A = [AZB], B = [B0B], C = [B1B]):

```text
S -> 10 | A
A -> 01BB | 10
B -> 0 | 11BBC
C -> 1 | 001BB | 00B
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
| `0000010` | rechaza | no genera | Reject | Reject | Reject |
| `1000000` | rechaza | no genera | Reject | Reject | Reject |
| `1111111` | rechaza | no genera | Reject | Reject | Reject |

Además, el AP y la forma compacta coinciden en todas las palabras de longitud ≤ 10.

![Multiple Run del AP de 368 en JFLAP.](../../evidencias/practica7/jflap/ap-gic-368-ap.png)

![Multiple Brute Force Parse de la gramática del software (368-gic.jff).](../../evidencias/practica7/jflap/ap-gic-368-gic.png)

**Derivación de `10`** en la forma compacta:

$S$ ⇒ $10$

**Recorrido de `10`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (A, 10, Z) | inicial |
| 1 | (A, 0, 1) | $\color{red}{\textbf{2}}$ `1, Z/1` |
| 2 | (A, λ, λ) | $\color{teal}{\textbf{3}}$ `0, 1/λ` |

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
