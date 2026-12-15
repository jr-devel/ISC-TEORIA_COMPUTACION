<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# Ejercicio 2. Modelado de problemas computacionales

Se modelaron cinco de los ocho problemas. Se eligieron de modo que cada concepto del curso apareciera por lo menos una vez y que hubiera casos decidibles y eficientes, decidibles con costo exponencial y decidibles por un criterio algebraico:

| Problema | Lenguaje | Modelos | ¿Decidible? | ¿Eficiente? |
|---|---|---|---|---|
| [Jarrones](#1-jarrones) | JARRONES | gráfica de estados = AFD; anillo ℤ (Bézout) | sí | sí: mcd con Euclides |
| [Hobbits y ogros](#2-hobbits-y-ogros) | HO | gráfica de estados = AFD | sí | polinomial en n (escrito en unario) |
| [Rompecabezas de 8 piezas](#3-rompecabezas-de-8-piezas) | OCHO | gráfica; grupo simétrico | sí | decidir, sí (paridad); la solución más corta del caso n × n es NP-difícil |
| [Mochila](#4-mochila) | MOCHILA | máquina de Turing (determinista y no determinista) | sí | no se conoce: NP-completo |
| [Torres de Hanói](#5-torres-de-hanói) | HANÓI | gramática; gráfica de 3ⁿ configuraciones | sí | verificar, sí; la solución mide 2ⁿ − 1 |

**Cómo se codifican las instancias.** En cada problema, una instancia es una cadena sobre un alfabeto finito. Los números se escriben en binario, salvo donde se indique, y las partes se separan con `#` y `;`. Si una cadena no tiene el formato, no pertenece al lenguaje. Esa revisión la hace un autómata finito antes del algoritmo, así que no afecta la decidibilidad.

**Implementación.** Los cinco modelos están en `src/nucleo/problemas.py`:

- una búsqueda en anchura genérica (`bfs`);
- la gráfica alcanzable (`alcanzables`);
- su conversión a AFD (`ProblemaDeEstados.afd`), que usa la clase `AFD` de las prácticas anteriores.

La sección **Modelado de problemas** del software decide cualquier instancia y recorre la solución. Las pruebas están en `tests/test_practica10.py`.

**Un argumento de detención común.** Jarrones, hobbits y ogros, el rompecabezas y Hanói tienen un número finito de estados alcanzables. La búsqueda en anchura mete cada estado a la cola a lo más una vez, así que termina tras visitarlos todos, con una solución o con la certeza de que no la hay. Es el mismo argumento de M1: una cantidad que crece en cada paso (los estados visitados) está acotada, en este caso por el tamaño de la gráfica.

```text
BFS(inicio, sucesores, es_meta):
    padre ← {inicio: nada};  cola ← [inicio]
    mientras cola no esté vacía:
        e ← sacar el primero de cola
        si es_meta(e): regresar el camino de inicio a e (siguiendo padre)
        para cada (acción, s) en sucesores(e):
            si s no está en padre: padre[s] ← (e, acción);  meter s a cola
    regresar «no hay solución»
```

---

## 1. Jarrones

**Problema.** Hay dos jarrones sin marcas, de a y b litros, y una llave de agua. Se puede llenar un jarrón, vaciarlo o pasar agua de uno al otro hasta que el primero se vacíe o el segundo se llene. ¿Se pueden dejar exactamente c litros en el jarrón indicado? La instancia clásica es a = 4, b = 3, c = 2 en el de 4 litros.

**Como lenguaje.** JARRONES = { ⟨a, b, c, j⟩ : partiendo de (0, 0), alguna sucesión de acciones deja c litros en el jarrón j }. La codificación es `a#b#c#j` con j ∈ {a, b, \*}, donde \* significa «en cualquiera». Por ejemplo, `100#11#10#a` en binario.

**Modelo 1: autómata finito.** Un estado es el par (x, y) de litros en cada jarrón, con 0 ≤ x ≤ a y 0 ≤ y ≤ b. El alfabeto son las seis acciones:

| Símbolo | Acción | Símbolo | Acción |
|---|---|---|---|
| `A` | llenar A | `a` | vaciar A |
| `B` | llenar B | `b` | vaciar B |
| `>` | pasar de A a B | `<` | pasar de B a A |

δ es la función de transición de la física del problema y es determinista: cada acción tiene un único resultado. El estado inicial es (0, 0) y los finales son los estados con x = c. El resultado es un **AFD**. Su lenguaje es el conjunto de sucesiones de acciones que terminan con c litros en A, y la instancia pertenece a JARRONES si y sólo si ese lenguaje no es vacío. El vacío de un AFD es decidible: basta ver si algún estado final es alcanzable (Hopcroft et al., 2007, §4.3.2). El modelo es adecuado porque **lo que importa del pasado está en (x, y)**: el estado finito resume toda la historia, que es exactamente lo que define a un autómata finito.

Con a = 4 y b = 3 hay 14 estados alcanzables de los 20 posibles. La gráfica está dibujada en rejilla: x crece hacia la derecha y y hacia arriba. La solución más corta va en guinda, y los dobles círculos son los estados finales, (2, 0) y (2, 3):

![Gráfica de estados de los jarrones de 4 y 3 litros (AFD).](../../evidencias/practica10/diagramas/jarrones-4-3.png)

| Paso | Acción | A (4 L) | B (3 L) |
|---|---|---|---|
| 0 | inicio | 0 | 0 |
| 1 | `A` llenar el jarrón A | 4 | 0 |
| 2 | `>` pasar de A a B | 1 | 3 |
| 3 | `b` vaciar el jarrón B | 1 | 0 |
| 4 | `>` pasar de A a B | 0 | 1 |
| 5 | `A` llenar el jarrón A | 4 | 1 |
| 6 | `>` pasar de A a B | 2 | 3 |

La palabra `A>b>A>` es aceptada por el AFD. En el software, la sección *Biblioteca* abre este AFD (`automatas/practica10/jarrones-4-3-2.jff`) y el *Simulador* lo recorre símbolo por símbolo.

**Modelo 2: el anillo de los enteros.** Toda cantidad que se puede tener en un jarrón es de la forma i·a + j·b con i, j enteros. Esas combinaciones forman el **ideal** aℤ + bℤ del anillo ℤ, y como ℤ es un dominio de ideales principales, aℤ + bℤ = gℤ con g = mcd(a, b) (identidad de Bézout). De ahí sale un criterio que decide la instancia sin buscar:

> c es alcanzable ⟺ c cabe en el jarrón pedido y g divide a c.

- **⇒** Las seis acciones conservan la propiedad «g divide a x y a y»: llenar y vaciar dan a, b o 0, y pasar suma y resta la misma cantidad. Como (0, 0) la cumple, todo estado alcanzable también.
- **⇐** Si se repite «llenar B y pasarlo a A; cuando A se llene, vaciar A y seguir pasando», el contenido de A recorre los valores k·b mód a para k = 1, 2, … Como b/g es invertible módulo a/g, esos valores son todos los múltiplos de g menores que a; c = a se obtiene llenando A. Es el algoritmo de Euclides hecho con agua.

La prueba `test_bezout_decide_lo_mismo_que_la_busqueda` compara el criterio con la búsqueda en las 1 323 instancias con 1 ≤ a, b ≤ 7, 0 ≤ c ≤ 8 y los tres jarrones posibles, y coinciden en todas. Algunas instancias:

| a | b | c | jarrón | mcd(a, b) | Bézout | BFS (movimientos) | Estados alcanzables |
|---|---|---|---|---|---|---|---|
| 4 | 3 | 2 | a | 1 | sí | 6 | 14 |
| 5 | 3 | 4 | a | 1 | sí | 6 | 16 |
| 8 | 5 | 3 | cualquiera | 1 | sí | 2 | 26 |
| 6 | 4 | 3 | cualquiera | 2 | no | no hay | 10 |
| 6 | 4 | 2 | b | 2 | sí | 4 | 10 |
| 9 | 4 | 6 | a | 1 | sí | 8 | 26 |
| 7 | 5 | 6 | b | 1 | no | no hay | 24 |
| 12 | 8 | 2 | a | 4 | no | no hay | 10 |

**Decidibilidad y eficiencia.** El problema es decidible por dos vías:

- **La búsqueda en anchura** termina siempre, porque hay a lo más (a + 1)(b + 1) estados. Sin embargo, a y b se escriben con log a y log b dígitos, así que esa búsqueda es **exponencial en el tamaño de la entrada**.
- **El criterio de Bézout** sólo necesita mcd(a, b). Con el algoritmo de Euclides, eso toma O(log min(a, b)) divisiones: es **polinomial**.

Es un ejemplo de que un buen modelo, aquí el algebraico, puede convertir un problema decidible pero costoso en uno eficiente. La búsqueda sigue siendo necesaria si se quiere la sucesión de acciones más corta.

---

## 2. Hobbits y ogros

**Problema.** n hobbits y n ogros deben cruzar un río en una barca de capacidad c, que necesita al menos un tripulante. En ninguna orilla puede haber más ogros que hobbits si hay al menos un hobbit, porque se los comerían. ¿Pueden cruzar todos? Es la variante de los misioneros y caníbales (Amarel, 1968; Russell y Norvig, 2021, §3.2); la instancia clásica es n = 3, c = 2.

**Como lenguaje.** HO = { ⟨n, c⟩ : existe una sucesión de cruces seguros que pasa a todos a la otra orilla }. La codificación es `1ⁿ 0 1ᶜ` (unario; véase la eficiencia).

**Modelo: gráfica de estados y AFD.** Un estado es (h, o, lado): los hobbits y ogros de la orilla izquierda y el lado de la barca. Sólo se admiten los estados seguros. Hay a lo más 2(n + 1)² estados. Una acción es la carga de la barca:

| Símbolo | Carga |
|---|---|
| `h` | un hobbit |
| `o` | un ogro |
| `H` | dos hobbits |
| `O` | dos ogros |
| `x` | un hobbit y un ogro |

El sentido del cruce no hace falta en el alfabeto, porque lo da el lado de la barca, que es parte del estado. El estado inicial es (n, n, izquierda) y el final es (0, 0, derecha). En el diagrama, `33i` significa 3 hobbits y 3 ogros a la izquierda con la barca a la izquierda.

![Gráfica de estados de hobbits y ogros (3 y 3, barca de 2); en guinda, la solución de 11 cruces.](../../evidencias/practica10/diagramas/hobbits-3-2.png)

La gráfica tiene sólo 16 estados seguros alcanzables. Además es casi una línea: en la parte central (de `30d` a `03i`) cada estado tiene un único estado nuevo al cual avanzar. Por eso el problema parece difícil a mano, pero la búsqueda es inmediata.

| Paso | Cruzan | Orilla izquierda | Barca | Orilla derecha |
|---|---|---|---|---|
| 0 | — | 3 H, 3 O | izquierda | — |
| 1 | OO→ | 3 H, 1 O | derecha | 0 H, 2 O |
| 2 | O← | 3 H, 2 O | izquierda | 0 H, 1 O |
| 3 | OO→ | 3 H, 0 O | derecha | 0 H, 3 O |
| 4 | O← | 3 H, 1 O | izquierda | 0 H, 2 O |
| 5 | HH→ | 1 H, 1 O | derecha | 2 H, 2 O |
| 6 | HO← | 2 H, 2 O | izquierda | 1 H, 1 O |
| 7 | HH→ | 0 H, 2 O | derecha | 3 H, 1 O |
| 8 | O← | 0 H, 3 O | izquierda | 3 H, 0 O |
| 9 | OO→ | 0 H, 1 O | derecha | 3 H, 2 O |
| 10 | O← | 0 H, 2 O | izquierda | 3 H, 1 O |
| 11 | OO→ | — | derecha | 3 H, 3 O |

La palabra del AFD es `OoOoHxHoOoO`. Otras instancias:

| n | Capacidad c | Estados seguros alcanzables | Cruces de la solución más corta |
|---|---|---|---|
| 1 | 1 | 3 | no hay solución |
| 2 | 2 | 12 | 5 |
| 3 | 2 | 16 | 11 |
| 4 | 2 | 11 | no hay solución |
| 4 | 3 | 22 | 9 |
| 5 | 3 | 28 | 11 |
| 6 | 3 | 17 | no hay solución |
| 6 | 4 | 34 | 9 |
| 10 | 4 | 58 | 17 |

La tabla coincide con los resultados conocidos para este problema: con barca de 2 sólo hay solución hasta n = 3, con barca de 3 hasta n = 5, y con barca de 4 la hay en todos los casos probados. Las pruebas comprueban (3, 2) → 11, (4, 2) → sin solución, (4, 3) → 9, (5, 3) → 11 y (6, 3) → sin solución.

**Decidibilidad y eficiencia.** Es decidible: la búsqueda en anchura recorre a lo más 2(n + 1)² estados, con a lo más c² cargas por estado, y siempre termina. El tiempo es polinomial en n, pero hay que fijarse en la codificación:

- con n en **unario**, la entrada mide n y la búsqueda es polinomial en la entrada;
- con n en **binario**, la entrada mide log n y la misma búsqueda es exponencial en ella.

La eficiencia depende de cómo se escribe la instancia, no sólo del algoritmo. Ésa es la razón de la convención de Sipser (2012, §7.1): codificaciones «razonables», en las que los números van en una base mayor que 1.

---

## 3. Rompecabezas de 8 piezas

**Problema.** Un tablero de 3 × 3 tiene las fichas 1 a 8 y un hueco. Una ficha adyacente al hueco puede deslizarse a él. ¿Se puede llegar desde el tablero t al tablero ordenado 123 / 456 / 78\_?

**Como lenguaje.** OCHO = { ⟨t⟩ : t lleva a la meta }. La codificación son las nueve casillas por renglones, con `_` para el hueco; por ejemplo, `1234_5678`.

**Modelo 1: gráfica.** Los vértices son los 9! = 362 880 tableros, y hay una arista por cada deslizamiento. Las acciones U, D, L y R dicen hacia dónde se mueve la ficha que entra al hueco. La gráfica es no dirigida (cada movimiento se deshace con el contrario) y cada vértice tiene 2, 3 o 4 vecinos, según dónde esté el hueco. Los dos primeros niveles de la búsqueda desde `1234_5678` (· es el hueco):

![Dos niveles de la búsqueda en anchura desde 123 4·5 678.](../../evidencias/practica10/diagramas/ocho-vecindad.png)

**Modelo 2: el grupo simétrico.** Un tablero es una permutación de las 9 casillas (con el hueco como la ficha 0), y un movimiento es una **transposición** (intercambia el hueco con una ficha). Si se colorean las casillas como un tablero de ajedrez, cada movimiento cambia de color al hueco. Para que el hueco termine en su esquina, el número de movimientos tiene que ser par, así que la permutación compuesta es **par**. En consecuencia, los tableros alcanzables desde la meta (con el hueco abajo a la derecha) forman, como mucho, la mitad: las permutaciones pares, el grupo alternante. En términos de las fichas, con el lado impar:

> t es resoluble ⟺ el número de **inversiones** (pares de fichas i < j con la mayor antes que la menor, sin contar el hueco) es par.

La necesidad sale del argumento anterior. La suficiencia es el resultado de Johnson y Story (1879) para el de 15 piezas, que vale también para 3 × 3. La búsqueda en anchura completa desde la meta la confirma: alcanza exactamente 181 440 tableros, que es 9!/2, todos de permutación par (`test_rompecabezas_la_mitad_es_alcanzable`). Su distribución por distancia es:

| Distancia a la meta | Tableros |   | Distancia | Tableros |
|---|---|---|---|---|
| 0 | 1 |   | 16 | 4 485 |
| 1 | 2 |   | 17 | 5 638 |
| 2 | 4 |   | 18 | 9 529 |
| 3 | 8 |   | 19 | 10 878 |
| 4 | 16 |   | 20 | 16 993 |
| 5 | 20 |   | 21 | 17 110 |
| 6 | 39 |   | 22 | 23 952 |
| 7 | 62 |   | 23 | 20 224 |
| 8 | 116 |   | 24 | 24 047 |
| 9 | 152 |   | 25 | 15 578 |
| 10 | 286 |   | 26 | 14 560 |
| 11 | 396 |   | 27 | 6 274 |
| 12 | 748 |   | 28 | 3 910 |
| 13 | 1 024 |   | 29 | 760 |
| 14 | 1 893 |   | 30 | 221 |
| 15 | 2 512 |   | 31 | 2 |

El tablero más lejano está a 31 movimientos y sólo hay dos así (`867 254 3_1` es uno); coincide con Reinefeld (1993). El ejemplo de la figura tiene 0 inversiones (es par) y su solución más corta es de 14 movimientos:

```text
0: inicio   1: L        2: U        3: R        4: R        5: D     
1 2 3       1 2 3       1 2 3       1 2 3       1 2 3       1 2 3    
4 _ 5       4 5 _       4 5 8       4 5 8       4 5 8       _ 5 8    
6 7 8       6 7 8       6 7 _       6 _ 7       _ 6 7       4 6 7    

6: L        7: U        8: L        9: D        10: R       11: R    
1 2 3       1 2 3       1 2 3       1 2 3       1 2 3       1 2 3    
5 _ 8       5 6 8       5 6 8       5 6 _       5 _ 6       _ 5 6    
4 6 7       4 _ 7       4 7 _       4 7 8       4 7 8       4 7 8    

12: U       13: L       14: L    
1 2 3       1 2 3       1 2 3    
4 5 6       4 5 6       4 5 6    
_ 7 8       7 _ 8       7 8 _
```

En cambio, `123 456 87_` tiene una inversión (8 antes de 7): ningún número de movimientos lo ordena, y el software lo dice sin buscar.

**Decidibilidad y eficiencia.** Hay que distinguir tres preguntas:

- **¿Tiene solución?** Es decidible por dos caminos. La búsqueda termina, porque la gráfica es finita, pero puede recorrer 181 440 estados. La paridad decide en O(k²) para un tablero de k casillas, comparando pares de fichas: es eficiente.
- **¿Tiene solución de a lo más m movimientos?** También es decidible: basta una búsqueda con profundidad m. Para el tablero general de n × n, este problema es **NP-completo** (Ratner y Warmuth, 1990), así que no se conoce un algoritmo polinomial.
- **Encontrar alguna solución, aunque no sea la más corta,** se puede hacer en tiempo polinomial para el tablero n × n, colocando las fichas una por una.

El mismo juego da un problema decidible y eficiente, uno decidible y NP-difícil, y un problema de construcción polinomial.

---

## 4. Mochila

**Problema.** Hay n objetos con pesos pᵢ y valores vᵢ, y una mochila que soporta un peso W. En la versión de optimización se busca el subconjunto de mayor valor que quepa. Para tener un problema de decisión se agrega una **cota** V.

**Como lenguaje.** MOCHILA = { ⟨p₁…pₙ, v₁…vₙ, W, V⟩ : existe S ⊆ {1, …, n} cuyos pesos suman a lo más W y cuyos valores suman al menos V }. La codificación es `p₁#…#pₙ;v₁#…#vₙ;W;V` en binario. La versión de optimización se reduce a la de decisión: se busca el mayor V que da «sí» con una búsqueda binaria entre 0 y Σvᵢ, con O(log Σvᵢ) preguntas.

**Modelo: máquinas de Turing.**

- *Determinista, por enumeración.* Una cinta lleva un contador binario de n bits; cada valor es un subconjunto S. Para cada uno, la máquina suma pesos y valores de los objetos con bit 1, compara con W y V, y acepta si cumple; si no, incrementa el contador. Rechaza cuando el contador se desborda. Siempre se detiene, porque hay 2ⁿ subconjuntos y cada revisión es finita.
- *No determinista.* La máquina *adivina* S escribiendo un bit por objeto y después lo verifica en tiempo polinomial. Ésa es exactamente la definición de NP: los «sí» tienen un **certificado** corto (el propio S) que se comprueba rápido (Sipser, 2012, §7.3).

```text
MOCHILA-DECISIÓN(p, v, W, V):                      (enumeración)
    para cada S ⊆ {1..n}:
        si Σ_{i∈S} pᵢ ≤ W y Σ_{i∈S} vᵢ ≥ V: aceptar     (S es el certificado)
    rechazar

VERIFICAR(S):  sumar pesos y valores de S y comparar con W y V    — O(n log W)
```

```text
MOCHILA-PD(p, v, W, V):                            (programación dinámica)
    mejor[0][c] ← 0 para todo c
    para i ← 1..n, para c ← 0..W:
        mejor[i][c] ← mejor[i−1][c]
        si pᵢ ≤ c: mejor[i][c] ← máx(mejor[i][c], mejor[i−1][c−pᵢ] + vᵢ)
    aceptar ⟺ mejor[n][W] ≥ V
```

**Ejemplo.** Cinco objetos para una excursión, W = 11, V = 11:

| i | Objeto | Peso pᵢ | Valor vᵢ |
|---|---|---|---|
| 1 | linterna | 3 | 3 |
| 2 | agua | 4 | 4 |
| 3 | comida | 5 | 4 |
| 4 | tienda | 9 | 10 |
| 5 | botiquín | 4 | 4 |

- Codificación de la instancia: `11#100#101#1001#100;11#100#100#1010#100;1011;1011`.
- Valor máximo con peso ≤ 11: **11**. Con la cota V = 11 la respuesta es **sí**; el certificado que encuentra la programación dinámica es {linterna, agua, botiquín} (peso 11, valor 11).
- La fuerza bruta, que prueba los subconjuntos por tamaño, encontró {linterna, agua, botiquín} tras probar 19 de los 32 subconjuntos.
- La programación dinámica llenó (n + 1)(W + 1) = 72 celdas.
- Con V = 12 la respuesta es **no**: para contestar «no», la fuerza bruta tuvo que probar los 32 subconjuntos; un «sí» se comprueba con un certificado, un «no» no tiene un certificado corto conocido.

La tabla de la programación dinámica: el renglón i usa los primeros i objetos de la tabla anterior y la columna c es la capacidad; la celda es el mejor valor posible.

| i \ c | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 0 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| 2 | 0 | 0 | 0 | 3 | 4 | 4 | 4 | 7 | 7 | 7 | 7 | 7 |
| 3 | 0 | 0 | 0 | 3 | 4 | 4 | 4 | 7 | 7 | 8 | 8 | 8 |
| 4 | 0 | 0 | 0 | 3 | 4 | 4 | 4 | 7 | 7 | 10 | 10 | 10 |
| 5 | 0 | 0 | 0 | 3 | 4 | 4 | 4 | 7 | 8 | 10 | 10 | 11 |

La prueba `test_mochila_dp_coincide_con_fuerza_bruta` compara las dos respuestas en 200 instancias al azar, y cada certificado se verifica.

**Decidibilidad y eficiencia.** MOCHILA es **decidible**: la enumeración siempre termina. No se conoce un algoritmo eficiente:

- La enumeración prueba 2ⁿ subconjuntos.
- La programación dinámica usa n·W celdas. Eso parece polinomial, pero W se escribe con log W dígitos, así que n·W es exponencial en el tamaño de la entrada: el algoritmo es **pseudopolinomial**. Es rápido si los pesos son pequeños e inútil si son de 12 cifras.
- MOCHILA es **NP-completo** (Karp, 1972; Garey y Johnson, 1979): un algoritmo polinomial para él daría uno para todo NP, es decir, P = NP.

| n objetos | Subconjuntos 2ⁿ | Celdas n·W con W = 1 000 | Celdas n·W con W = 10¹² (12 dígitos más) |
|---|---|---|---|
| 10 | 1.024e+03 | 10 000 | 1.0e+13 |
| 20 | 1.049e+06 | 20 000 | 2.0e+13 |
| 40 | 1.100e+12 | 40 000 | 4.0e+13 |
| 60 | 1.153e+18 | 60 000 | 6.0e+13 |
| 100 | 1.268e+30 | 100 000 | 1.0e+14 |

Con el agente viajero en su versión de decisión (¿hay un recorrido de costo ≤ k?) pasa lo mismo: es decidible enumerando las (n − 1)!/2 rutas, y NP-completo.

---

## 5. Torres de Hanói

**Problema.** Hay n discos de tamaños distintos en el poste A, del mayor abajo al menor arriba. Hay que pasarlos al poste C moviendo un disco a la vez, sin poner nunca uno mayor sobre uno menor.

**Como lenguaje.** HANÓI = { ⟨n, s⟩ : s es una sucesión de movimientos legales que pasa los n discos de A a C }. Un movimiento es un par (origen, destino). La versión «¿la mejor solución tiene a lo más k movimientos?» se responde con la fórmula 2ⁿ − 1.

**Modelo 1: gramática.** La solución recursiva dice: para pasar k discos de X a Y, se pasan k − 1 de X a Z, se mueve el mayor de X a Y y se pasan los k − 1 de Z a Y. Esa frase ya es una regla de gramática independiente del contexto. Con una variable [Hk XY] por cada número de discos y par de postes, y un terminal por movimiento:

> [Hk XY] → [Hk−1 XZ] m_XY [Hk−1 ZY],  [H1 XY] → m_XY

Los terminales son `a` = A→B, `b` = A→C, `c` = B→A, `d` = B→C, `e` = C→A, `f` = C→B. Para n = 3, sólo con las variables alcanzables:

```text
[H3AC] -> [H2AB]b[H2BC]
[H2AB] -> [H1AC]a[H1CB]
[H2BC] -> [H1BA]d[H1AC]
[H1AC] -> b
[H1CB] -> f
[H1BA] -> c
```

Esta gramática genera **una sola palabra**, la solución, porque cada variable tiene una sola producción. La derivación más a la izquierda, obtenida con el analizador de gramáticas del software (CYK, Práctica 7):

| Paso | Forma sentencial | Producción aplicada |
|---|---|---|
| 0 | `[H3AC]` | — |
| 1 | `[H2AB] b [H2BC]` | `[H3AC] → [H2AB] b [H2BC]` |
| 2 | `[H1AC] a [H1CB] b [H2BC]` | `[H2AB] → [H1AC] a [H1CB]` |
| 3 | `b a [H1CB] b [H2BC]` | `[H1AC] → b` |
| 4 | `b a f b [H2BC]` | `[H1CB] → f` |
| 5 | `b a f b [H1BA] d [H1AC]` | `[H2BC] → [H1BA] d [H1AC]` |
| 6 | `b a f b c d [H1AC]` | `[H1BA] → c` |
| 7 | `bafbcdb` | `[H1AC] → b` |

![Árbol de derivación de la solución con 3 discos.](../../evidencias/practica10/diagramas/arbol-hanoi-3.png)

La palabra `bafbcdb` se lee movimiento por movimiento:

| # | Disco | Movimiento | Terminal |
|---|---|---|---|
| 1 | 1 | A → C | `b` |
| 2 | 2 | A → B | `a` |
| 3 | 1 | C → B | `f` |
| 4 | 3 | A → C | `b` |
| 5 | 1 | B → A | `c` |
| 6 | 2 | B → C | `d` |
| 7 | 1 | A → C | `b` |

La gramática representa bien el problema porque su árbol de derivación **es** el árbol de llamadas de la recursión: cada nodo interno es «pasar k discos», y sus hojas, leídas de izquierda a derecha, son los movimientos. Además es compacta: con 3(n − 1) reglas (para n ≥ 2) describe una palabra de 2ⁿ − 1 símbolos.

Hay un límite. Una sola gramática con [H XY] → [H XZ] m_XY [H ZY] | m_XY, sin el número de discos, genera también palabras con subárboles de alturas distintas, que no son soluciones. Fijar n en el nombre de las variables es lo que sincroniza las dos mitades. Por eso hay una gramática para cada n y no una para todas.

**Modelo 2: gráfica de configuraciones.** Una configuración dice en qué poste está cada disco (el orden dentro de cada poste está forzado), así que hay 3ⁿ. Con 2 discos (en `AB`, el disco 1 está en A y el 2 en B):

![Gráfica de configuraciones con 2 discos.](../../evidencias/practica10/diagramas/hanoi-2.png)

La búsqueda en anchura encuentra 2ⁿ − 1 movimientos, igual que la gramática, para n = 1 a 4 (`test_grafica_de_hanoi`).

| n | Movimientos 2ⁿ − 1 | Configuraciones 3ⁿ | Reglas de la gramática |
|---|---|---|---|
| 1 | 1 | 3 | 1 |
| 2 | 3 | 9 | 3 |
| 3 | 7 | 27 | 6 |
| 4 | 15 | 81 | 9 |
| 5 | 31 | 243 | 12 |
| 8 | 255 | 6 561 | 21 |
| 10 | 1 023 | 59 049 | 27 |
| 20 | 1 048 575 | 3 486 784 401 | 57 |

**Decidibilidad y eficiencia.** HANÓI es decidible y eficiente de verificar: una máquina simula s sobre tres pilas, revisa cada movimiento y comprueba el estado final, en tiempo lineal en |s|. Generar la solución, en cambio, requiere 2ⁿ − 1 movimientos, y ninguna solución es más corta. El costo exponencial está en el tamaño de la **respuesta**, no en una búsqueda: es una cota inferior trivial, no una cuestión abierta como en la mochila. La gramática muestra el otro lado de esa misma observación: aunque la palabra es exponencial, su descripción mide O(n).
