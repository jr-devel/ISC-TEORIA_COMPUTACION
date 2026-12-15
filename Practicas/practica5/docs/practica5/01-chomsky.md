# Ejercicio 1. Forma Normal de Chomsky con JFLAP

Una gramática está en **Forma Normal de Chomsky** (FNC) si toda producción es $A \to BC$ o $A \to a$, con $A, B, C$ variables y $a$ un terminal (Chomsky, 1959; Hopcroft et al., 2007, §7.1.5). JFLAP 7.1 la obtiene con *Convert → Transform Grammar*, que aplica en orden cuatro etapas y muestra sólo las que cambian algo:

1. **Lambda Removal**: calcula las variables anulables, agrega las versiones de cada producción que omiten anulables y borra las producciones λ.
2. **Unit Removal**: sustituye cada producción unitaria $A \to B$ por las producciones no unitarias de $B$.
3. **Useless Removal**: borra las variables que no generan ninguna cadena terminal y después las inalcanzables desde $S$ (las dibuja como un grafo de dependencias).
4. **Chomsky Converter**: reemplaza los terminales dentro de lados derechos largos por variables $X \to a$ y parte los lados derechos de más de dos variables en cadenas de producciones binarias.

Todas las capturas de este documento se tomaron en JFLAP 7.1; los archivos están en `automatas/practica5/gramaticas/`.

| Gramática | Original | Transformada (FNC exportada por JFLAP) |
|---|---|---|
| 341 | `341.jff` | `341-fnc.jff` |
| 343 | `343.jff` | `343-fnc.jff` |
| Propia | `propia.jff` | `propia-fnc.jff` |

## Gramática del ejercicio 341

$$S \to aAbB,\qquad A \to aA \mid a,\qquad B \to bB \mid b \qquad L = a^{n}b^{m},\ n \ge 2,\ m \ge 2$$

*Test for Grammar Type* la reconoce como independiente del contexto:

![Test for Grammar Type: la gramática 341 es independiente del contexto.](../../evidencias/practica5/jflap/341-tipo.png)

**Etapas.** No hay producciones λ, ni unitarias, ni símbolos inútiles ($A$ y $B$ generan terminales y son alcanzables), así que JFLAP pasa directamente a la etapa de Chomsky. En ella introduce $C \to a$ y $D \to b$ para los terminales de $aAbB$ y $aA$, $bB$, y parte $CADB$ en producciones binarias con las variables nuevas $E$ y $F$:

![Chomsky Converter sobre la gramática 341.](../../evidencias/practica5/jflap/341-4-chomsky.png)

$$S \to CE,\quad E \to AF,\quad F \to DB,\quad A \to CA \mid a,\quad B \to DB \mid b,\quad C \to a,\quad D \to b$$

**Equivalencia.** Las mismas diez cadenas (cinco del lenguaje y cinco fuera de él) en la original y en la FNC con *Multiple Brute Force Parse*; los resultados coinciden renglón por renglón:

![Multiple Brute Force Parse en la gramática original 341.](../../evidencias/practica5/jflap/341-multiple.png)

![Las mismas cadenas en la FNC de 341.](../../evidencias/practica5/jflap/341-fnc-multiple.png)

Además de las diez cadenas, el script `herramientas/p5_gramaticas.py` comparó original y FNC con todas las palabras sobre $\{a,b\}$ de longitud ≤ 10 y no encontró diferencias.

**CYK.** La cadena `aabbb` en la FNC:

![CYK Parse de aabbb en la FNC de 341, con su árbol de derivación.](../../evidencias/practica5/jflap/341-cyk.png)

## Gramática del ejercicio 343

$$S \to abSb \mid a \mid aAb,\qquad A \to bS \mid aAAb$$

![Test for Grammar Type: la gramática 343 es independiente del contexto.](../../evidencias/practica5/jflap/343-tipo.png)

**Etapas.** Tampoco hay producciones λ, unitarias ni inútiles. La etapa de Chomsky introduce $B \to a$, $C \to b$ y parte $BCSC$, $BAC$ y $BAAC$:

![Chomsky Converter sobre la gramática 343.](../../evidencias/practica5/jflap/343-4-chomsky.png)

$$\begin{aligned}&S \to BF \mid BE \mid a,\quad F \to CG,\quad G \to SC,\quad E \to AC,\\ &A \to CS \mid BD,\quad D \to AE,\quad B \to a,\quad C \to b\end{aligned}$$

El lenguaje es escaso: entre las palabras de longitud ≤ 10 sólo pertenecen `a`, `abab`, `abababb`, `aabababb` y `ababababbb`. Ésas son las cinco cadenas aceptadas de la prueba.

![Multiple Brute Force Parse en la gramática original 343.](../../evidencias/practica5/jflap/343-multiple.png)

![Las mismas cadenas en la FNC de 343.](../../evidencias/practica5/jflap/343-fnc-multiple.png)

**CYK.** La cadena `abab`. Esta gramática es ambigua (`abab` se obtiene con $S \Rightarrow abSb$ y con $S \Rightarrow aAb \Rightarrow abSb$); CYK muestra uno de los árboles, el que pasa por $A \to CS$:

![CYK Parse de abab en la FNC de 343.](../../evidencias/practica5/jflap/343-cyk.png)

## Gramática propia

Se diseñó para que aparezcan las tres cosas que la transformación debe limpiar:

$$S \to SaA \mid B \mid \lambda,\quad A \to bA \mid b \mid C,\quad B \to cB \mid c,\quad C \to Cd,\quad D \to d$$

- producción λ: $S \to \lambda$;
- producciones unitarias: $S \to B$ y $A \to C$;
- símbolos inútiles: $C$ no genera ninguna cadena terminal (toda derivación desde $C$ conserva una $C$) y $D$ no es alcanzable desde $S$.

Genera $L = (\lambda + c^{+})(ab^{+})^{*}$.

![Test for Grammar Type: la gramática propia es independiente del contexto.](../../evidencias/practica5/jflap/propia-tipo.png)

**Etapa 1, producciones λ.** La única variable anulable es $S$. De $S \to SaA$ se agrega $S \to aA$ y se borra $S \to \lambda$. JFLAP avisa que la variable inicial deriva λ y que la gramática nueva no producirá la cadena vacía:

![Lambda Removal: conjunto de anulables {S} y producción nueva S → aA.](../../evidencias/practica5/jflap/propia-1-lambda.png)

**Etapa 2, producciones unitarias.** $S \to B$ se reemplaza por $S \to cB \mid c$ y $A \to C$ por $A \to Cd$:

![Unit Removal.](../../evidencias/practica5/jflap/propia-2-unit.png)

**Etapa 3, símbolos inútiles.** Las variables que generan terminales son $\{A, B, D, S\}$; $C$ no está, así que se borran $C \to Cd$ y $A \to Cd$. En el grafo de dependencias $D$ queda aislado de $S$, así que también se borra $D \to d$:

![Useless Removal: el grafo muestra que D es inalcanzable.](../../evidencias/practica5/jflap/propia-3-useless.png)

Queda $S \to SaA \mid aA \mid cB \mid c$, $A \to bA \mid b$, $B \to cB \mid c$.

**Etapa 4, FNC.**

![Chomsky Converter sobre la gramática propia.](../../evidencias/practica5/jflap/propia-4-chomsky.png)

$$\begin{aligned}&S \to SF \mid CA \mid EB \mid c,\quad F \to CA,\quad A \to DA \mid b,\\ &B \to EB \mid c,\quad C \to a,\quad D \to b,\quad E \to c\end{aligned}$$

**Equivalencia.** Mismas cadenas en la original y en la FNC (y, en el Ejercicio 2, en la FNG):

![Multiple Brute Force Parse en la gramática propia original.](../../evidencias/practica5/jflap/propia-multiple.png)

![Las mismas cadenas en la FNC de la gramática propia.](../../evidencias/practica5/jflap/propia-fnc-multiple.png)

La comparación exhaustiva del script (todas las palabras sobre $\{a,b,c,d\}$ de longitud 1 a 8) tampoco encontró diferencias.

**CYK.** La cadena `cabab`; el árbol muestra la recursión izquierda $S \to SF$ que la FNC conserva:

![CYK Parse de cabab en la FNC de la gramática propia.](../../evidencias/practica5/jflap/propia-cyk.png)

## ¿Qué pasa con λ?

La gramática propia genera λ ($S \Rightarrow \lambda$), pero una gramática en FNC no puede generarla: cada producción $A \to BC$ conserva o aumenta la longitud de la forma sentencial y cada $A \to a$ deja un terminal, así que ninguna derivación termina en la cadena vacía. Por eso el teorema de la FNC se enuncia para $L - \{\lambda\}$ (Hopcroft et al., 2007, teorema 7.16), y JFLAP lo advierte en la etapa de producciones λ (*«New Grammar will not produce lambda String»*). La gramática transformada genera exactamente $L(G) - \{\lambda\}$.

Si se necesita conservar λ, la convención usual es agregar una variable inicial nueva $S_0 \to S \mid \lambda$ y permitir esa única producción λ con la condición de que $S_0$ no aparezca en ningún lado derecho (Sipser, 2012, §2.1). Las pruebas de equivalencia de este ejercicio usan sólo cadenas no vacías; Multiple Brute Force Parse de JFLAP tampoco evalúa un renglón vacío.

## Observaciones

- En 341 y 343 JFLAP no muestra pestañas de producciones λ, unitarias ni inútiles porque no había nada que eliminar; esto no es un error de la captura, es como funciona *Transform Grammar*.
- JFLAP ejecuta CYK sobre una gramática que ya esté en FNC; por eso las capturas de CYK se tomaron sobre los archivos `*-fnc.jff` exportados por la propia herramienta.
- Las capturas se tomaron automatizando JFLAP 7.1 (mismas ventanas y botones que se usarían a mano: *Do All*, *Proceed*, *Export*, *Start*, *Step*); el procedimiento está en `herramientas/capturas-jflap/`.
