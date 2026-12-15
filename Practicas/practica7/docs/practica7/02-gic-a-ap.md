# Ejercicio 1.2. De una gramática a un autómata de pila

**Construcción** (la de JFLAP, *Convert CFG to PDA (LL)*; Hopcroft et al., 2007, teorema 6.13). Tres estados:

1. **Transición inicial** $q_0 \xrightarrow{\lambda,\ Z/SZ} q_1$: pone la variable inicial sobre el fondo.
2. **Una transición por producción** $A \to \beta$: $q_1 \xrightarrow{\lambda,\ A/\beta} q_1$ sustituye la variable de la cima por el lado derecho.
3. **Una transición por terminal** $a$: $q_1 \xrightarrow{a,\ a/\lambda} q_1$ empareja la entrada con la cima.
4. **Salida** $q_1 \xrightarrow{\lambda,\ Z/\lambda} q_2$: cuando sólo queda el fondo, lo retira y entra al estado final.

El AP simula derivaciones más a la izquierda: la pila guarda la parte de la forma sentencial que falta por producir. Como al llegar a $q_2$ la pila queda vacía, acepta el mismo lenguaje por estado final y por pila vacía (los reactivos 377 a 380 piden pila vacía). Cada paso lleva el mismo número y color en la tabla y en el diagrama. El AP lo construye `src/nucleo/gramatica.py` (`a_automata_pila`), y se comprobó que tiene **exactamente las mismas transiciones** que el que exporta JFLAP. En las tablas, «—» indica una cadena que no se corrió en JFLAP: *Multiple Brute Force Parse* no evalúa la cadena vacía (λ se comprobó en el AP con *Multiple Run*).

## Gramática del ejemplo de clase

La gramática equivalente más corta que dan las láminas para el kit (lámina 219) y la que convierte el kit GIC→ADP de la lámina 168. Se comprobó con el software que genera lo mismo que la gramática de tripletas del Ejercicio 1.1 en todas las palabras de longitud ≤ 10.

```text
S -> aSb | λ
```

| # | Paso | Transición | Qué hace |
|---:|---|---|---|
| $\color{blue}{\textbf{1}}$ | inicio | q0 → q1: `λ, Z/SZ` | pone la variable inicial S sobre el fondo Z |
| $\color{red}{\textbf{2}}$ | S → aSb | q1 → q1: `λ, S/aSb` | con S en la cima, la sustituye por aSb |
| $\color{teal}{\textbf{3}}$ | S → λ | q1 → q1: `λ, S/λ` | con S en la cima, la sustituye por λ |
| $\color{purple}{\textbf{4}}$ | terminal a | q1 → q1: `a, a/λ` | lee a cuando a está en la cima y lo retira |
| $\color{orange}{\textbf{5}}$ | terminal b | q1 → q1: `b, b/λ` | lee b cuando b está en la cima y lo retira |
| $\color{brown}{\textbf{6}}$ | salida | q1 → q2: `λ, Z/λ` | con el fondo Z en la cima, lo retira y entra al estado final |

![AP de clase con las transiciones numeradas y coloreadas como en la tabla.](../../evidencias/practica7/diagramas/gic-ap-clase.png)

JFLAP construyó un AP con **las mismas transiciones**.

![Convert CFG to PDA (LL) de JFLAP para clase, con todas las transiciones creadas.](../../evidencias/practica7/jflap/gic-ap-clase-convertir.png)

**Mismas cadenas en los dos modelos.**

| Cadena | GIC (software) | AP (software) | GIC (JFLAP) | AP de JFLAP (JFLAP) |
|---|---|---|---|---|
| λ | genera | acepta | — | Accept |
| `ab` | genera | acepta | Accept | Accept |
| `aabb` | genera | acepta | Accept | Accept |
| `aaabbb` | genera | acepta | Accept | Accept |
| `aaaabbbb` | genera | acepta | Accept | Accept |
| `abab` | no genera | rechaza | Reject | Reject |
| `aabbab` | no genera | rechaza | Reject | Reject |
| `a` | no genera | rechaza | Reject | Reject |
| `ba` | no genera | rechaza | Reject | Reject |
| `aab` | no genera | rechaza | Reject | Reject |

![Multiple Brute Force Parse de la gramática clase.](../../evidencias/practica7/jflap/gic-ap-clase-gic.png)

![Multiple Run del AP que exportó JFLAP para clase.](../../evidencias/practica7/jflap/gic-ap-clase-ap.png)

**Derivación de `aabb`:** $S$ ⇒ $aSb$ ⇒ $aaSbb$ ⇒ $aabb$

**Recorrido de `aabb`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, aabb, Z) | inicial |
| 1 | (q1, aabb, SZ) | $\color{blue}{\textbf{1}}$ `λ, Z/SZ` |
| 2 | (q1, aabb, aSbZ) | $\color{red}{\textbf{2}}$ `λ, S/aSb` |
| 3 | (q1, abb, SbZ) | $\color{purple}{\textbf{4}}$ `a, a/λ` |
| 4 | (q1, abb, aSbbZ) | $\color{red}{\textbf{2}}$ `λ, S/aSb` |
| 5 | (q1, bb, SbbZ) | $\color{purple}{\textbf{4}}$ `a, a/λ` |
| 6 | (q1, bb, bbZ) | $\color{teal}{\textbf{3}}$ `λ, S/λ` |
| 7 | (q1, b, bZ) | $\color{orange}{\textbf{5}}$ `b, b/λ` |
| 8 | (q1, λ, Z) | $\color{orange}{\textbf{5}}$ `b, b/λ` |
| 9 | (q2, λ, λ) | $\color{brown}{\textbf{6}}$ `λ, Z/λ` |

**Los tres modelos del ejemplo de clase** (AP original del kit, gramática de tripletas del Ejercicio 1.1 y AP construido desde $S \to aSb \mid \lambda$). El enunciado pide que acepten λ, `ab` y `aabb` y rechacen `abab` y `aabbab`:

| Cadena | AP original | GIC de tripletas | AP desde la GIC |
|---|---|---|---|
| λ | acepta | genera | acepta |
| `ab` | acepta | genera | acepta |
| `aabb` | acepta | genera | acepta |
| `abab` | rechaza | no genera | rechaza |
| `aabbab` | rechaza | no genera | rechaza |

El kit de la lámina 168 dibuja el mismo AP con los estados $I$, $M$ y $F$; aquí se llaman $q_0$, $q_1$ y $q_2$, como los nombra JFLAP.

## Reactivo 377

Forma normal de Greibach del reactivo 377, escrita con letras: `<S> ::= "a" <S> <B> | "b" <A> | "b" | "d"`, `<A> ::= "b" <A> | "b"`, `<B> ::= "c"`.

```text
S -> aSB | bA | b | d
B -> c
A -> bA | b
```

| # | Paso | Transición | Qué hace |
|---:|---|---|---|
| $\color{blue}{\textbf{1}}$ | inicio | q0 → q1: `λ, Z/SZ` | pone la variable inicial S sobre el fondo Z |
| $\color{red}{\textbf{2}}$ | S → aSB | q1 → q1: `λ, S/aSB` | con S en la cima, la sustituye por aSB |
| $\color{teal}{\textbf{3}}$ | S → bA | q1 → q1: `λ, S/bA` | con S en la cima, la sustituye por bA |
| $\color{purple}{\textbf{4}}$ | S → b | q1 → q1: `λ, S/b` | con S en la cima, la sustituye por b |
| $\color{orange}{\textbf{5}}$ | S → d | q1 → q1: `λ, S/d` | con S en la cima, la sustituye por d |
| $\color{brown}{\textbf{6}}$ | A → bA | q1 → q1: `λ, A/bA` | con A en la cima, la sustituye por bA |
| $\color{magenta}{\textbf{7}}$ | A → b | q1 → q1: `λ, A/b` | con A en la cima, la sustituye por b |
| $\color{olive}{\textbf{8}}$ | B → c | q1 → q1: `λ, B/c` | con B en la cima, la sustituye por c |
| $\color{violet}{\textbf{9}}$ | terminal a | q1 → q1: `a, a/λ` | lee a cuando a está en la cima y lo retira |
| $\color{black}{\textbf{10}}$ | terminal b | q1 → q1: `b, b/λ` | lee b cuando b está en la cima y lo retira |
| $\color{blue}{\textbf{11}}$ | terminal d | q1 → q1: `d, d/λ` | lee d cuando d está en la cima y lo retira |
| $\color{red}{\textbf{12}}$ | terminal c | q1 → q1: `c, c/λ` | lee c cuando c está en la cima y lo retira |
| $\color{teal}{\textbf{13}}$ | salida | q1 → q2: `λ, Z/λ` | con el fondo Z en la cima, lo retira y entra al estado final |

![AP de 377 con las transiciones numeradas y coloreadas como en la tabla.](../../evidencias/practica7/diagramas/gic-ap-377.png)

JFLAP construyó un AP con **las mismas transiciones**.

![Convert CFG to PDA (LL) de JFLAP para 377, con todas las transiciones creadas.](../../evidencias/practica7/jflap/gic-ap-377-convertir.png)

**Mismas cadenas en los dos modelos.**

| Cadena | GIC (software) | AP (software) | GIC (JFLAP) | AP de JFLAP (JFLAP) |
|---|---|---|---|---|
| `b` | genera | acepta | Accept | Accept |
| `abbbc` | genera | acepta | Accept | Accept |
| `abbbbbc` | genera | acepta | Accept | Accept |
| `aabbbbbcc` | genera | acepta | Accept | Accept |
| `bbbbbbbbbb` | genera | acepta | Accept | Accept |
| `a` | no genera | rechaza | Reject | Reject |
| `bccaca` | no genera | rechaza | Reject | Reject |
| `acacbbc` | no genera | rechaza | Reject | Reject |
| `bcbccac` | no genera | rechaza | Reject | Reject |
| `ccccccc` | no genera | rechaza | Reject | Reject |

![Multiple Brute Force Parse de la gramática 377.](../../evidencias/practica7/jflap/gic-ap-377-gic.png)

![Multiple Run del AP que exportó JFLAP para 377.](../../evidencias/practica7/jflap/gic-ap-377-ap.png)

**Derivación de `abbbc`:** $S$ ⇒ $aSB$ ⇒ $abAB$ ⇒ $abbAB$ ⇒ $abbbB$ ⇒ $abbbc$

**Recorrido de `abbbc`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, abbbc, Z) | inicial |
| 1 | (q1, abbbc, SZ) | $\color{blue}{\textbf{1}}$ `λ, Z/SZ` |
| 2 | (q1, abbbc, aSBZ) | $\color{red}{\textbf{2}}$ `λ, S/aSB` |
| 3 | (q1, bbbc, SBZ) | $\color{violet}{\textbf{9}}$ `a, a/λ` |
| 4 | (q1, bbbc, bABZ) | $\color{teal}{\textbf{3}}$ `λ, S/bA` |
| 5 | (q1, bbc, ABZ) | $\color{black}{\textbf{10}}$ `b, b/λ` |
| 6 | (q1, bbc, bABZ) | $\color{brown}{\textbf{6}}$ `λ, A/bA` |
| 7 | (q1, bc, ABZ) | $\color{black}{\textbf{10}}$ `b, b/λ` |
| 8 | (q1, bc, bBZ) | $\color{magenta}{\textbf{7}}$ `λ, A/b` |
| 9 | (q1, c, BZ) | $\color{black}{\textbf{10}}$ `b, b/λ` |
| 10 | (q1, c, cZ) | $\color{olive}{\textbf{8}}$ `λ, B/c` |
| 11 | (q1, λ, Z) | $\color{red}{\textbf{12}}$ `c, c/λ` |
| 12 | (q2, λ, λ) | $\color{teal}{\textbf{13}}$ `λ, Z/λ` |

## Reactivo 378

Reactivo 378. Tiene un ciclo de producciones unitarias ($S \to E$, $E \to S$) y λ.

```text
S -> 0S1 | E
E -> 1E0 | S | λ
```

| # | Paso | Transición | Qué hace |
|---:|---|---|---|
| $\color{blue}{\textbf{1}}$ | inicio | q0 → q1: `λ, Z/SZ` | pone la variable inicial S sobre el fondo Z |
| $\color{red}{\textbf{2}}$ | S → 0S1 | q1 → q1: `λ, S/0S1` | con S en la cima, la sustituye por 0S1 |
| $\color{teal}{\textbf{3}}$ | S → E | q1 → q1: `λ, S/E` | con S en la cima, la sustituye por E |
| $\color{purple}{\textbf{4}}$ | E → 1E0 | q1 → q1: `λ, E/1E0` | con E en la cima, la sustituye por 1E0 |
| $\color{orange}{\textbf{5}}$ | E → S | q1 → q1: `λ, E/S` | con E en la cima, la sustituye por S |
| $\color{brown}{\textbf{6}}$ | E → λ | q1 → q1: `λ, E/λ` | con E en la cima, la sustituye por λ |
| $\color{magenta}{\textbf{7}}$ | terminal 0 | q1 → q1: `0, 0/λ` | lee 0 cuando 0 está en la cima y lo retira |
| $\color{olive}{\textbf{8}}$ | terminal 1 | q1 → q1: `1, 1/λ` | lee 1 cuando 1 está en la cima y lo retira |
| $\color{violet}{\textbf{9}}$ | salida | q1 → q2: `λ, Z/λ` | con el fondo Z en la cima, lo retira y entra al estado final |

![AP de 378 con las transiciones numeradas y coloreadas como en la tabla.](../../evidencias/practica7/diagramas/gic-ap-378.png)

JFLAP construyó un AP con **las mismas transiciones**.

![Convert CFG to PDA (LL) de JFLAP para 378, con todas las transiciones creadas.](../../evidencias/practica7/jflap/gic-ap-378-convertir.png)

**Mismas cadenas en los dos modelos.**

| Cadena | GIC (software) | AP (software) | GIC (JFLAP) | AP de JFLAP (JFLAP) |
|---|---|---|---|---|
| `01` | genera | acepta | Accept | Accept |
| `00010111` | genera | acepta | Accept | Accept |
| `0000011111` | genera | acepta | Accept | Accept |
| `1000011110` | genera | acepta | Accept | Accept |
| `1111100000` | genera | acepta | Accept | Accept |
| `0` | no genera | rechaza | Reject | — |
| `000100` | no genera | rechaza | Reject | — |
| `0001000` | no genera | rechaza | Reject | — |
| `1000011` | no genera | rechaza | Reject | — |
| `1111111` | no genera | rechaza | Reject | — |

En JFLAP el AP sólo se corrió con las cadenas aceptadas: con una rechazada, el ciclo de transiciones λ de $S \to E$ y $E \to S$ hace que JFLAP explore sin fin. El software sí da un resultado concluyente: descarta las configuraciones repetidas y poda las que ya tienen en la pila más símbolos de los que quedan por leer.

![Multiple Brute Force Parse de la gramática 378.](../../evidencias/practica7/jflap/gic-ap-378-gic.png)

![Multiple Run del AP que exportó JFLAP para 378.](../../evidencias/practica7/jflap/gic-ap-378-ap.png)

**Derivación de `01`:** $S$ ⇒ $0S1$ ⇒ $0E1$ ⇒ $01$

**Recorrido de `01`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, 01, Z) | inicial |
| 1 | (q1, 01, SZ) | $\color{blue}{\textbf{1}}$ `λ, Z/SZ` |
| 2 | (q1, 01, 0S1Z) | $\color{red}{\textbf{2}}$ `λ, S/0S1` |
| 3 | (q1, 1, S1Z) | $\color{magenta}{\textbf{7}}$ `0, 0/λ` |
| 4 | (q1, 1, E1Z) | $\color{teal}{\textbf{3}}$ `λ, S/E` |
| 5 | (q1, 1, 1Z) | $\color{brown}{\textbf{6}}$ `λ, E/λ` |
| 6 | (q1, λ, Z) | $\color{olive}{\textbf{8}}$ `1, 1/λ` |
| 7 | (q2, λ, λ) | $\color{violet}{\textbf{9}}$ `λ, Z/λ` |

## Reactivo 379

Reactivo 379.

```text
S -> aEE
E -> aE | bE | a
```

| # | Paso | Transición | Qué hace |
|---:|---|---|---|
| $\color{blue}{\textbf{1}}$ | inicio | q0 → q1: `λ, Z/SZ` | pone la variable inicial S sobre el fondo Z |
| $\color{red}{\textbf{2}}$ | S → aEE | q1 → q1: `λ, S/aEE` | con S en la cima, la sustituye por aEE |
| $\color{teal}{\textbf{3}}$ | E → aE | q1 → q1: `λ, E/aE` | con E en la cima, la sustituye por aE |
| $\color{purple}{\textbf{4}}$ | E → bE | q1 → q1: `λ, E/bE` | con E en la cima, la sustituye por bE |
| $\color{orange}{\textbf{5}}$ | E → a | q1 → q1: `λ, E/a` | con E en la cima, la sustituye por a |
| $\color{brown}{\textbf{6}}$ | terminal a | q1 → q1: `a, a/λ` | lee a cuando a está en la cima y lo retira |
| $\color{magenta}{\textbf{7}}$ | terminal b | q1 → q1: `b, b/λ` | lee b cuando b está en la cima y lo retira |
| $\color{olive}{\textbf{8}}$ | salida | q1 → q2: `λ, Z/λ` | con el fondo Z en la cima, lo retira y entra al estado final |

![AP de 379 con las transiciones numeradas y coloreadas como en la tabla.](../../evidencias/practica7/diagramas/gic-ap-379.png)

JFLAP construyó un AP con **las mismas transiciones**.

![Convert CFG to PDA (LL) de JFLAP para 379, con todas las transiciones creadas.](../../evidencias/practica7/jflap/gic-ap-379-convertir.png)

**Mismas cadenas en los dos modelos.**

| Cadena | GIC (software) | AP (software) | GIC (JFLAP) | AP de JFLAP (JFLAP) |
|---|---|---|---|---|
| `aaa` | genera | acepta | Accept | Accept |
| `abbaaaa` | genera | acepta | Accept | Accept |
| `abababba` | genera | acepta | Accept | Accept |
| `aaabbbaba` | genera | acepta | Accept | Accept |
| `abaabbbba` | genera | acepta | Accept | Accept |
| `a` | no genera | rechaza | Reject | Reject |
| `bbbba` | no genera | rechaza | Reject | Reject |
| `bbbbba` | no genera | rechaza | Reject | Reject |
| `baabbba` | no genera | rechaza | Reject | Reject |
| `bbbbbbb` | no genera | rechaza | Reject | Reject |

![Multiple Brute Force Parse de la gramática 379.](../../evidencias/practica7/jflap/gic-ap-379-gic.png)

![Multiple Run del AP que exportó JFLAP para 379.](../../evidencias/practica7/jflap/gic-ap-379-ap.png)

**Derivación de `aaa`:** $S$ ⇒ $aEE$ ⇒ $aaE$ ⇒ $aaa$

**Recorrido de `aaa`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, aaa, Z) | inicial |
| 1 | (q1, aaa, SZ) | $\color{blue}{\textbf{1}}$ `λ, Z/SZ` |
| 2 | (q1, aaa, aEEZ) | $\color{red}{\textbf{2}}$ `λ, S/aEE` |
| 3 | (q1, aa, EEZ) | $\color{brown}{\textbf{6}}$ `a, a/λ` |
| 4 | (q1, aa, aEZ) | $\color{orange}{\textbf{5}}$ `λ, E/a` |
| 5 | (q1, a, EZ) | $\color{brown}{\textbf{6}}$ `a, a/λ` |
| 6 | (q1, a, aZ) | $\color{orange}{\textbf{5}}$ `λ, E/a` |
| 7 | (q1, λ, Z) | $\color{brown}{\textbf{6}}$ `a, a/λ` |
| 8 | (q2, λ, λ) | $\color{olive}{\textbf{8}}$ `λ, Z/λ` |

## Reactivo 380

Reactivo 380. Tiene recursión izquierda ($S \to S0$).

```text
S -> E1 | S0 | 1S0
E -> 0F0 | 1E | 1
F -> 1 | 0 | SE
```

| # | Paso | Transición | Qué hace |
|---:|---|---|---|
| $\color{blue}{\textbf{1}}$ | inicio | q0 → q1: `λ, Z/SZ` | pone la variable inicial S sobre el fondo Z |
| $\color{red}{\textbf{2}}$ | S → E1 | q1 → q1: `λ, S/E1` | con S en la cima, la sustituye por E1 |
| $\color{teal}{\textbf{3}}$ | S → S0 | q1 → q1: `λ, S/S0` | con S en la cima, la sustituye por S0 |
| $\color{purple}{\textbf{4}}$ | S → 1S0 | q1 → q1: `λ, S/1S0` | con S en la cima, la sustituye por 1S0 |
| $\color{orange}{\textbf{5}}$ | E → 0F0 | q1 → q1: `λ, E/0F0` | con E en la cima, la sustituye por 0F0 |
| $\color{brown}{\textbf{6}}$ | E → 1E | q1 → q1: `λ, E/1E` | con E en la cima, la sustituye por 1E |
| $\color{magenta}{\textbf{7}}$ | E → 1 | q1 → q1: `λ, E/1` | con E en la cima, la sustituye por 1 |
| $\color{olive}{\textbf{8}}$ | F → 1 | q1 → q1: `λ, F/1` | con F en la cima, la sustituye por 1 |
| $\color{violet}{\textbf{9}}$ | F → 0 | q1 → q1: `λ, F/0` | con F en la cima, la sustituye por 0 |
| $\color{black}{\textbf{10}}$ | F → SE | q1 → q1: `λ, F/SE` | con F en la cima, la sustituye por SE |
| $\color{blue}{\textbf{11}}$ | terminal 1 | q1 → q1: `1, 1/λ` | lee 1 cuando 1 está en la cima y lo retira |
| $\color{red}{\textbf{12}}$ | terminal 0 | q1 → q1: `0, 0/λ` | lee 0 cuando 0 está en la cima y lo retira |
| $\color{teal}{\textbf{13}}$ | salida | q1 → q2: `λ, Z/λ` | con el fondo Z en la cima, lo retira y entra al estado final |

![AP de 380 con las transiciones numeradas y coloreadas como en la tabla.](../../evidencias/practica7/diagramas/gic-ap-380.png)

JFLAP construyó un AP con **las mismas transiciones**.

![Convert CFG to PDA (LL) de JFLAP para 380, con todas las transiciones creadas.](../../evidencias/practica7/jflap/gic-ap-380-convertir.png)

**Mismas cadenas en los dos modelos.**

| Cadena | GIC (software) | AP (software) | GIC (JFLAP) | AP de JFLAP (JFLAP) |
|---|---|---|---|---|
| `11` | genera | acepta | Accept | Accept |
| `01100001` | genera | acepta | Accept | Accept |
| `011101000` | genera | acepta | Accept | Accept |
| `0001000000` | genera | acepta | Accept | Accept |
| `0111101000` | genera | acepta | Accept | Accept |
| `0` | no genera | rechaza | Reject | — |
| `000111` | no genera | rechaza | Reject | — |
| `0000110` | no genera | rechaza | Reject | — |
| `0111110` | no genera | rechaza | Reject | — |
| `1111101` | no genera | rechaza | Reject | — |

En JFLAP el AP sólo se corrió con las cadenas aceptadas: con una rechazada, la recursión izquierda $S \to S0$, que apila sin consumir entrada, hace que JFLAP explore sin fin. El software sí da un resultado concluyente: descarta las configuraciones repetidas y poda las que ya tienen en la pila más símbolos de los que quedan por leer.

![Multiple Brute Force Parse de la gramática 380.](../../evidencias/practica7/jflap/gic-ap-380-gic.png)

![Multiple Run del AP que exportó JFLAP para 380.](../../evidencias/practica7/jflap/gic-ap-380-ap.png)

**Derivación de `11`:** $S$ ⇒ $E1$ ⇒ $11$

**Recorrido de `11`** en el AP:

| Paso | Configuración | Transición |
|---:|---|---|
| 0 | (q0, 11, Z) | inicial |
| 1 | (q1, 11, SZ) | $\color{blue}{\textbf{1}}$ `λ, Z/SZ` |
| 2 | (q1, 11, E1Z) | $\color{red}{\textbf{2}}$ `λ, S/E1` |
| 3 | (q1, 11, 11Z) | $\color{magenta}{\textbf{7}}$ `λ, E/1` |
| 4 | (q1, 1, 1Z) | $\color{blue}{\textbf{11}}$ `1, 1/λ` |
| 5 | (q1, λ, Z) | $\color{blue}{\textbf{11}}$ `1, 1/λ` |
| 6 | (q2, λ, λ) | $\color{teal}{\textbf{13}}$ `λ, Z/λ` |
