<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# Ejercicio 3. Teoría de la Computación y compiladores

Un compilador traduce un programa de un lenguaje fuente a uno objeto. Por dentro es una cadena de traducciones, y cada una trabaja sobre una representación más estructurada que la anterior (Aho et al., 2007, §1.2). Las dos primeras fases son aplicaciones directas de los modelos del curso. Las demás usan herramientas propias (tablas de símbolos, análisis de flujo de datos), pero sus límites los fija la teoría de la computabilidad.

![Fases de un compilador y el modelo que sustenta cada una.](../../evidencias/practica10/diagramas/fases-compilador.png)

## Las fases y su modelo

| Fase | Entrada → salida | Modelo de la teoría | Qué aporta el modelo |
|---|---|---|---|
| Análisis léxico | caracteres → componentes léxicos (tokens) | expresiones regulares y autómatas finitos (Hopcroft et al., 2007, §3.3) | Cada clase de token se especifica con una expresión regular. El analizador es el AFD mínimo de su unión y lee cada carácter una vez. |
| Análisis sintáctico | tokens → árbol sintáctico | gramáticas independientes del contexto y autómatas de pila (Hopcroft et al., 2007, §5.3) | La gramática define qué programas están bien formados. Los analizadores LL y LR son autómatas de pila deterministas construidos a partir de ella. |
| Análisis semántico | árbol → árbol anotado | gramáticas con atributos, tablas de símbolos; límites: teorema de Rice (Hopcroft et al., 2007, §9.3) | Revisa tipos y declaraciones, propiedades que no son independientes del contexto. Las propiedades de lo que el programa *hace* son indecidibles. |
| Código intermedio | árbol → código de tres direcciones | traducción dirigida por la sintaxis | Cada producción lleva una acción, así que la traducción sigue el árbol de derivación. |
| Optimización | código → código equivalente más rápido | análisis de flujo de datos sobre retículas finitas; límites: Rice | Las optimizaciones exactas serían indecidibles; se usan aproximaciones **conservadoras** que siempre terminan. |
| Generación de código | código intermedio → instrucciones de la máquina | autómatas de árboles para seleccionar instrucciones; coloración de gráficas para asignar registros | La asignación óptima de registros es NP-completa (coloración); se usan heurísticas. |

**Análisis léxico.** Cada token se describe con una expresión regular: identificadores, números, operadores, palabras reservadas. Un generador como `lex` o `flex` aplica la construcción de Thompson (expresión regular → AFN-λ), la construcción de subconjuntos (→ AFD) y la minimización. Son las conversiones de las Prácticas 3 y 4, y el resultado es un AFD que reconoce el token más largo posible en cada posición. Las palabras reservadas suelen reconocerse como identificadores y después se buscan en una tabla, para que el AFD no crezca. Esta fase usa los autómatas finitos porque los tokens son lenguajes regulares y porque un AFD reconoce en tiempo lineal, sin retroceder y con memoria constante.

**Análisis sintáctico.** Los programas tienen estructura anidada: paréntesis balanceados, bloques dentro de bloques. Un lenguaje con anidamiento no acotado no es regular (lema de bombeo), así que hace falta una gramática independiente del contexto. Reconocerla requiere una pila, que es justamente lo que un AFD no tiene (Práctica 6). En la práctica, la gramática se diseña para que el autómata de pila sea **determinista** (LL(1), LR(1)). Así el análisis es lineal en lugar del O(n³) del algoritmo CYK general que usa el software de la Práctica 7. La gramática también debe ser **no ambigua**, porque el árbol que produce el análisis es el que da significado al programa.

**Análisis semántico.** «Toda variable se declara antes de usarse» o «los tipos de una asignación coinciden» no son propiedades independientes del contexto: el lenguaje { wcw }, una declaración seguida de un uso del mismo nombre, no lo es (Aho et al., 2007, §4.3.5). Por eso esta fase complementa la gramática con atributos y una tabla de símbolos. En principio, cualquier propiedad que una máquina de Turing decida se puede revisar. Las propiedades del **comportamiento** del programa (si termina, si una variable se lee antes de escribirse en alguna ejecución, si un índice sale del arreglo) son indecidibles por el teorema de Rice. El compilador sólo puede aproximarlas.

**Código intermedio, optimización y generación de código.** La traducción se adjunta a las producciones de la gramática (traducción dirigida por la sintaxis), así que el árbol de derivación de la fase anterior también dirige esta. Las optimizaciones (propagar constantes, eliminar código muerto, sacar cálculos de los ciclos) necesitan saber qué hace el programa y, por lo tanto, chocan con Rice. Por eso los compiladores calculan una aproximación segura: una solución de punto fijo sobre una retícula finita, que termina siempre y nunca cambia el significado del programa, aunque a veces deje de aplicar una optimización válida. La generación de código, por último, está limitada por la complejidad, no por la decidibilidad: asignar registros de forma óptima equivale a colorear una gráfica, que es NP-completo (Garey y Johnson, 1979).

## Ejemplo 1: identificadores con una expresión regular y su AFD

En C, Java o Python, un identificador empieza con una letra o guion bajo y sigue con letras, dígitos o guiones bajos. Para no dibujar 63 símbolos, el alfabeto se toma por **clases**: l = letra (A–Z, a–z), d = dígito (0–9) y \_ = guion bajo. El analizador léxico convierte cada carácter en su clase antes de consultar el AFD. La expresión regular, con la notación del curso:

> **(l + \_)(l + d + \_)\***  — en Python, `[A-Za-z_][A-Za-z0-9_]*`

El AFD mínimo tiene tres estados: q0 inicial, q1 de aceptación (ya se leyó un identificador válido) y q2 sumidero (empezó con un dígito).

| δ | l | d | _ |
|---|---|---|---|
| → q0 | q1 | q2 | q1 |
| \* q1 | q1 | q1 | q1 |
| q2 | q2 | q2 | q2 |

![AFD de los identificadores.](../../evidencias/practica10/diagramas/afd-identificadores.png)

En AUTECH, el AFD se construye en **Expresiones regulares → Construir** (3 estados y 9 transiciones, las nueve celdas de la tabla). Con `l_d`, el recorrido es q0 → q1 → q1 → q1 y termina en el estado de aceptación:

![AFD de identificadores en AUTECH con l_d: aceptada](../../evidencias/practica10/autech/afd-l_d.png)

![El AFD de identificadores en AUTECH con _, ldll, dl y la cadena vacía.](../../evidencias/practica10/autech/afd-corridas.png)

| Cadena (clases) | AUTECH | Software | Estado final |
|---|---|---|---|
| `l_d` | aceptada | acepta | q1 |
| `_` | aceptada | acepta | q1 |
| `ldll` | aceptada | acepta | q1 |
| `dl` | rechazada | rechaza | q2 (sumidero) |
| λ (AUTECH la escribe ε) | rechazada | rechaza | q0 |

Las cinco respuestas de AUTECH coinciden con las del software; lo comprueba la prueba `test_afd_de_identificadores`. Con λ, AUTECH muestra 0/0 pasos y rechaza porque q0 no es de aceptación: un identificador no puede ser vacío.

**Una observación sobre la herramienta.** Al agregar una transición, el diálogo de AUTECH ofrece botones rápidos con ε, 0, 1, a y b, aunque el autómata use l, d y \_. Los símbolos de las clases hay que escribirlos a mano en la etiqueta. En el simulador de máquinas de Turing, en cambio, el alfabeto se actualiza con los símbolos que ya se usaron.

![Diálogo de transición en Expresiones regulares: los botones rápidos no incluyen l, d ni _](../../evidencias/practica10/autech/afd-dialogo-transicion.png)

Con texto real, a través de las clases (`herramientas/p10_maquinas.py`, función `es_identificador`):

| Texto | Clases | ¿Identificador? |
|---|---|---|
| `x` | `l` | sí |
| `_tmp` | `_lll` | sí |
| `suma2` | `lllld` | sí |
| `a_b_1` | `l_l_d` | sí |
| `2x` | `dl` | no |
| `a-b` | `l-l` | no |
| `_` | `_` | sí |

Que el AFD y la expresión regular describen el mismo lenguaje se comprueba con las 1 093 cadenas sobre {l, d, \_} de longitud 0 a 6, comparando con `re.fullmatch` (`test_afd_equivale_a_la_expresion_regular`). Además, el software lo puede comprobar con su sección *ER → AFD*, que construye el AFD mínimo desde la expresión y lo compara con este en *Equivalencia*. El AFD está en `automatas/practica10/identificadores.jff`.

## Ejemplo 2: una gramática para expresiones aritméticas y una derivación

La gramática clásica de expresiones con suma, producto y paréntesis (Aho et al., 2007, §4.1.2), con i como el token «identificador o número» que entrega el analizador léxico:

```text
E → E + T | T        (expresión: suma de términos)
T → T * F | F        (término: producto de factores)
F → ( E ) | i        (factor: paréntesis o un operando)
```

La gramática tiene tres niveles (E, T, F), uno por cada nivel de **precedencia**, y la recursión a la izquierda da **asociatividad izquierda**. Por eso es no ambigua: i + i \* i tiene un solo árbol, en el que el producto queda más abajo y se calcula primero. Con la gramática ambigua E → E + E | E \* E | (E) | i, la misma cadena tiene dos árboles, uno de los cuales suma primero. Así, la forma de la gramática decide el significado del programa.

Derivación más a la izquierda de `i+i*i`, obtenida con el analizador del software (sección *Gramática ↔ AP*):

| Paso | Forma sentencial | Producción |
|---|---|---|
| 0 | `E` | — |
| 1 | `E+T` | `E → E+T` |
| 2 | `T+T` | `E → T` |
| 3 | `F+T` | `T → F` |
| 4 | `i+T` | `F → i` |
| 5 | `i+T*F` | `T → T*F` |
| 6 | `i+F*F` | `T → F` |
| 7 | `i+i*F` | `F → i` |
| 8 | `i+i*i` | `F → i` |

![Árbol de derivación de i+i*i.](../../evidencias/practica10/diagramas/arbol-expresion.png)

Ese árbol es la entrada de la fase siguiente. Una traducción dirigida por la sintaxis lo recorre de abajo hacia arriba y produce código de tres direcciones: `t1 = i₂ * i₃; t2 = i₁ + t1`. La prueba `test_gramatica_de_expresiones` verifica que la gramática genera `i+i*i` y `(i+i)*i`, que no genera `i+*i` y que la derivación tiene ocho pasos. Con la Práctica 7, la gramática se convierte en un autómata de pila que reconoce el mismo lenguaje.

## Ejemplo 3: una propiedad que ningún compilador puede decidir

**«¿Alguna ejecución del programa llega a la instrucción I?»** Un compilador que contestara esto con exactitud podría avisar de todo el código muerto y eliminarlo sin riesgo. No puede existir.

*Demostración por reducción desde el problema de la detención.* Supongamos que un compilador C decide, para todo programa Q y toda instrucción I de Q, si I se alcanza. Dado un programa P y una entrada x, se construye este programa Q:

```text
Q:  ejecutar P con la entrada x      (x va escrita dentro de Q)
    I: imprimir "fin"
```

I se alcanza si y sólo si P se detiene con x. Construir Q a partir de ⟨P, x⟩ es un cálculo sencillo que siempre termina. Entonces, preguntarle a C por I decidiría si P se detiene con x, lo que contradice la indecidibilidad del problema de la detención (Turing, 1937; Sipser, 2012, §5.1). Por lo tanto, C no existe.

El **teorema de Rice** dice que esto no es un caso aislado. Toda propiedad no trivial del comportamiento de un programa (de la función que calcula, no de su texto) es indecidible (Rice, 1953; Hopcroft et al., 2007, §9.3.3). Por ejemplo:

- ¿el programa termina con toda entrada?
- ¿dos programas calculan lo mismo? Si esto se pudiera decidir, se podría comprobar que una optimización no cambió el programa.
- ¿alguna ejecución divide entre cero?
- ¿una variable se lee sin haberse inicializado?

**Qué hacen los compiladores entonces.** Responden una pregunta más débil que sí es decidible y la usan del lado seguro:

- Java declara inalcanzable sólo lo que reglas sintácticas finitas pueden ver (por ejemplo, lo que sigue a un `return`). Para «asignación definida» usa reglas que rechazan algunos programas correctos.
- Los optimizadores eliminan código sólo cuando el análisis de flujo **prueba** que es muerto. Si no lo prueba, lo dejan, aunque nunca se ejecute.
- Las herramientas de verificación estática aceptan **falsos positivos** o la posibilidad de no terminar.

La teoría no impide hacer análisis útiles, pero garantiza que todo análisis exacto y automático de comportamiento tiene que fallar en algún programa.

## Cómo la teoría sostiene el diseño de un compilador

1. **Da la especificación.** Las expresiones regulares y las gramáticas son la definición formal del lenguaje de programación: lo que el manual de referencia de C o de Java publica como su léxico y su sintaxis.
2. **Da los algoritmos y su garantía.** Que todo lenguaje regular tenga un AFD mínimo único, o que una gramática LR(1) tenga un autómata de pila determinista, permite *generar* el analizador a partir de la especificación (`flex`, `bison`, ANTLR) con la seguridad de que reconoce exactamente ese lenguaje y en tiempo lineal.
3. **Separa lo posible de lo imposible.** La jerarquía regular ⊂ independiente del contexto ⊂ decidible ⊂ reconocible dice qué fase puede hacer qué. Con un AFD no se balancean paréntesis. Una gramática independiente del contexto no revisa declaraciones. Ningún algoritmo decide el comportamiento: por Rice, el análisis semántico y la optimización deben ser aproximados.
4. **Explica el costo.** La complejidad (NP-completitud de la asignación de registros o de la planificación de instrucciones) explica por qué el generador de código usa heurísticas en lugar de buscar el óptimo.
5. **Hace posible la propia idea de compilar.** Un compilador es un programa que recibe programas como datos: es la máquina universal de Turing (Práctica 9) convertida en herramienta. Que un lenguaje sea *Turing completo* es lo que le permite expresar cualquier algoritmo y también lo que hace indecidibles sus propiedades de comportamiento.
