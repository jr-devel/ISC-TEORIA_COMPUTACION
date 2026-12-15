# Conclusiones

**Una MTU es un intérprete, y su corrección depende de los bordes.** La parte central de la MTU de Copstein y Melo, buscar la regla, comparar el símbolo y reescribirlo, funciona bien y no hubo que tocarla. Los siete errores estaban en los bordes:

- el final y el principio de la cinta;
- la entrada vacía;
- el blanco, que no tenía código;
- el movimiento S;
- el criterio de aceptación.

Con las pocas pruebas de su informe, todos esos bordes pasan inadvertidos: el ejemplo 1 «acepta» porque M se sale de la cinta por la derecha, aunque M no tenga estado de aceptación. Que la original falle en 878 de 2000 máquinas al azar muestra la diferencia entre probar con ejemplos y probar contra una referencia. La máquina ordinaria simulada directamente es una referencia que no depende de la MTU, y la comparación tiene que incluir el veredicto y la cinta final.

**El formato es parte del diseño.** Las tres decisiones del esquema (□ = $X_3$, S = 000 y $q_2$ de aceptación) no son detalles. Sin código para el blanco, M no puede reconocer exactamente $0^+1$, como señala la lámina 225. Sin una convención para el estado de aceptación, ninguna MTU puede coincidir con la máquina ordinaria a partir de la cadena del informe: hay que renumerar los estados. Elegir $X_3$ para el blanco, como Hopcroft, tiene una ventaja adicional: con Σ = {0, 1}, las cadenas del informe original se escriben igual.

**Universal no es lo mismo que «recibe la máquina como dato».** Los dos simuladores de AFD del Ejercicio 1 también reciben su máquina en la cinta, y uno de ellos acierta en sus 142 casos. No son universales porque la clase de máquinas que admiten es la de los AFD: sin escritura, sin movimiento a la izquierda y con un número de pasos acotado por $\lvert w\rvert$. Por eso siempre se detienen y deciden su lenguaje (ejercicio 461). Una MTU no puede prometer eso: si M no se detiene, U tampoco. En el software esto se ve como el resultado inconcluso.

**El costo de la universalidad es enorme, pero sólo es un factor constante por paso.** En las 893 corridas de la Lista 7, la MTU dio unos 670 pasos por cada paso de M; en la suma 10 + 11, 46 203 contra 49. La MTU de una cinta de lyhng dio unas 23 veces más pasos que la de cuatro cintas con las mismas 18 entradas, porque en una sola cinta cada consulta obliga a recorrerla completa. Es la diferencia entre máquinas de una y varias cintas de Hopcroft et al. (2007, §8.4.3) en un caso concreto.

**Importar la MTU en lugar de reescribirla.** En la Práctica 8, la «MTU» del software era un programa en Python que simulaba M. En esta práctica, el software importa la misma máquina de JFLAP (50 estados, 4 cintas) y la corre con el simulador de máquinas de Turing; sólo hubo que agregarle el comodín `~`. La consecuencia es que el software y JFLAP dan el mismo número de pasos en las 18 simulaciones, y una prueba lo verifica. No hay una segunda implementación de la MTU que pueda diferir de la de JFLAP.

**Las Listas 7 y 8 lo confirman.** Las 14 máquinas de una cinta de la Lista 7 y la 409 de la Lista 8, codificadas para la MTU corregida, dieron el mismo veredicto y la misma cinta final que M en las 84 corridas, con el software y con JFLAP 7.1. Las máquinas de cálculo no tienen entradas que rechazar, y los generadores no se detienen: con ellos no se compara un veredicto sino la cinta después de N pasos de M. Las dos multicinta (407 y 408) no caben en el esquema de cinco campos; habría que convertirlas antes a una cinta.

**Limitaciones.**

- La MTU no revisa el formato de ⟨M, w⟩: una cadena mal formada da un resultado sin sentido. El software sí la valida antes.
- Sólo codifica máquinas deterministas de una cinta.
- En *Step* de JFLAP, recorrer decenas de miles de pasos a mano no es práctico; las capturas se tomaron con la ventana real, pero pulsando *Step* desde un programa.
