# Ejercicio 2. Forma Normal de Greibach y Forma de Backus-Naur

Una gramática está en **Forma Normal de Greibach** (FNG) si toda producción es $A \to a\alpha$, con $a$ un terminal y $\alpha$ una cadena (posiblemente vacía) de variables. JFLAP no hace esta transformación, pero sí la reconoce con *Test for Grammar Type*; por eso se hizo a mano y se comprobó con la herramienta.

## Método

Se siguió el procedimiento de Hopcroft, Motwani y Ullman (2007, ejercicio 7.1.11), que parte de una gramática sin producciones λ, sin producciones unitarias y sin símbolos inútiles:

1. **Limpiar** la gramática: eliminar producciones λ, unitarias e inútiles (las mismas etapas del Ejercicio 1).
2. **Ordenar** las variables $A_1, A_2, \ldots, A_n$ y reescribir cada $A_i \to A_j\gamma$ con $j < i$ sustituyendo las producciones de $A_j$, hasta que todo lado derecho empiece con un terminal o con una variable de índice mayor o igual.
3. **Eliminar la recursión izquierda inmediata**: $A \to A\alpha_1 \mid \cdots \mid A\alpha_m \mid \beta_1 \mid \cdots \mid \beta_k$ se reemplaza por
   $A \to \beta_1 \mid \cdots \mid \beta_k \mid \beta_1T \mid \cdots \mid \beta_kT$ y $T \to \alpha_1 \mid \cdots \mid \alpha_m \mid \alpha_1T \mid \cdots \mid \alpha_mT$, con $T$ una variable nueva.
4. **Sustituir hacia atrás**: empezando por la última variable (cuyas producciones ya empiezan con un terminal), se sustituye en las anteriores hasta que todas empiecen con un terminal.
5. **Terminales en medio**: si un terminal $b$ queda después del primer símbolo, se reemplaza por una variable $X_b \to b$.

## Gramática del ejercicio 344

$$S \to aAB \mid bBA,\qquad A \to aA \mid \lambda,\qquad B \to bB \mid \lambda$$

1. **Anulables:** $A$ y $B$ (tienen $A \to \lambda$, $B \to \lambda$). $S$ no es anulable, porque sus dos producciones empiezan con un terminal; por lo tanto $\lambda \notin L(G)$ y no hace falta conservar ninguna producción λ.
2. Se agregan todas las versiones que omiten anulables y se borran las producciones λ:
   $S \to aAB \mid aA \mid aB \mid a \mid bBA \mid bB \mid bA \mid b$, $A \to aA \mid a$, $B \to bB \mid b$.
3. No hay producciones unitarias ni símbolos inútiles, y **todos los lados derechos ya empiezan con un terminal seguido de variables**: los pasos 2 a 5 no cambian nada.

$$S \to aAB \mid aA \mid aB \mid a \mid bBA \mid bB \mid bA \mid b,\qquad A \to aA \mid a,\qquad B \to bB \mid b$$

Ambas generan $L = a^+b^* \cup b^+a^*$ (se comprobó con todas las palabras de longitud ≤ 10).

Observación sobre JFLAP: *Test for Grammar Type* reporta como FNG también la gramática original, porque JFLAP acepta $A \to \lambda$ dentro de la FNG. En la definición del curso una producción λ no está en FNG, así que la transformación sí es necesaria.

![JFLAP reconoce la gramática transformada de 344 como FNG.](../../evidencias/practica5/jflap/344-fng-tipo.png)

![Multiple Brute Force Parse con las mismas cadenas en la gramática original de 344.](../../evidencias/practica5/jflap/344-multiple.png)

![Las mismas cadenas en la FNG de 344: los resultados coinciden.](../../evidencias/practica5/jflap/344-fng-multiple.png)

## Gramática propia del Ejercicio 1

$$S \to SaA \mid B \mid \lambda,\quad A \to bA \mid b \mid C,\quad B \to cB \mid c,\quad C \to Cd,\quad D \to d$$

1. **Limpiar.** Anulable: $S$. Al quitar $S \to \lambda$ se agrega $S \to aA$ (de $SaA$ sin $S$). Unitarias: $S \to B$ se sustituye por $S \to cB \mid c$, y $A \to C$ por las producciones de $C$. Inútiles: $C$ no genera ninguna cadena terminal ($C \to Cd$ nunca termina), así que se eliminan $C$ y $A \to Cd$; $D$ es inalcanzable. Queda
   $S \to SaA \mid aA \mid cB \mid c$, $A \to bA \mid b$, $B \to cB \mid c$.
2. **Ordenar** $S, A, B$: ningún lado derecho empieza con una variable de índice menor.
3. **Recursión izquierda** en $S$: $\alpha_1 = aA$; $\beta = aA, cB, c$. Con la variable nueva $T$:
   $S \to aA \mid cB \mid c \mid aAT \mid cBT \mid cT$, $T \to aA \mid aAT$.
4. **Sustitución hacia atrás:** no hace falta; todas las producciones ya empiezan con un terminal.
5. **Terminales en medio:** no hay.

$$S \to aA \mid cB \mid c \mid aAT \mid cBT \mid cT,\quad T \to aA \mid aAT,\quad A \to bA \mid b,\quad B \to cB \mid c$$

La gramática original genera $(\lambda + c^+)(ab^+)^*$ y la FNG genera lo mismo salvo $\lambda$: una gramática en FNG no puede generar la cadena vacía, porque cada paso agrega un terminal. Se comprobó con todas las palabras sobre $\{a, b, c\}$ de longitud ≤ 8.

![JFLAP reconoce la gramática propia transformada como FNG.](../../evidencias/practica5/jflap/propia-fng-tipo.png)

![Las cadenas del Ejercicio 1 en la FNG de la gramática propia: coinciden con la original y con la FNC.](../../evidencias/practica5/jflap/propia-fng-multiple.png)

Los archivos están en `automatas/practica5/gramaticas/`: `344.jff`, `344-fng.jff`, `propia.jff` y `propia-fng.jff`.

## Forma de Backus-Naur

La gramática del ejercicio 343 ($S \to abSb \mid a \mid aAb$, $A \to bS \mid aAAb$) en BNF:

```text
<S> ::= "ab" <S> "b" | "a" | "a" <A> "b"
<A> ::= "b" <S> | "a" <A> <A> "b"
```

Y la gramática propia, con nombres descriptivos para los no terminales:

```text
<secuencia>  ::= <secuencia> "a" <bes> | <ces> | ""
<bes>        ::= "b" <bes> | "b" | <ciclo>
<ces>        ::= "c" <ces> | "c"
<ciclo>      ::= <ciclo> "d"
<suelto>     ::= "d"
```

`::=` se lee «se define como», la barra separa alternativas, los terminales van entre comillas y `""` es la cadena vacía. La BNF no es una forma normal: no restringe la forma de las producciones, sólo es una notación (la de ALGOL 60) que permite nombres largos para los no terminales.

## Comparación de las tres formas

| | Forma Normal de Chomsky | Forma Normal de Greibach | Forma de Backus-Naur |
|---|---|---|---|
| Qué restringe | Toda producción es $A \to BC$ o $A \to a$ (más $S \to \lambda$ si $\lambda \in L$ y $S$ no aparece a la derecha) | Toda producción es $A \to a\alpha$, $\alpha \in V^*$ | Nada: es una notación para cualquier GIC |
| Derivación de una palabra de longitud $n \ge 1$ | Exactamente $2n - 1$ pasos: $n - 1$ con $A \to BC$ y $n$ con $A \to a$ | Exactamente $n$ pasos: cada paso produce un terminal | Depende de la gramática |
| Árbol de derivación | Binario: su altura acota la longitud de la palabra (lema de bombeo) | Cada nodo interno tiene un terminal como primer hijo | — |
| Para qué sirve | Algoritmo CYK, $O(n^3)$; demostraciones (lema de bombeo, decidibilidad de la pertenencia) | Construir un autómata de pila sin transiciones λ que lee un símbolo por paso; análisis descendente sin recursión izquierda | Documentar la sintaxis de lenguajes de programación; entrada de generadores de analizadores |
| ¿Puede generar λ? | Sólo con la excepción $S \to \lambda$ | No | Sí |
