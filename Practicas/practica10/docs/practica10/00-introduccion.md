<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# Introducción: problemas decidibles e indecidibles

Un **problema de decisión** es una pregunta cuya respuesta es «sí» o «no» para cada instancia: ¿esta cadena binaria tiene tantos ceros como unos?, ¿se puede medir dos litros con jarrones de cuatro y tres?, ¿este programa se detiene? Para que una máquina de Turing lo resuelva, cada instancia se **codifica** como una cadena sobre un alfabeto finito y el problema se identifica con el **lenguaje** de las codificaciones cuya respuesta es «sí» (Sipser, 2012, §3.3; Hopcroft et al., 2007, §9.1). Así, «resolver un problema» y «reconocer o decidir un lenguaje» son la misma tarea.

Una máquina de Turing M con una entrada w puede terminar de tres maneras: se detiene en un estado de aceptación, se detiene en otro estado sin aceptar, o no se detiene nunca. De ahí salen las dos clases que estudia esta práctica:

- M **reconoce** el lenguaje L si acepta exactamente las cadenas de L. Con las cadenas que no están en L puede rechazar o puede no detenerse. Los lenguajes que tienen un reconocedor se llaman **Turing-reconocibles** (recursivamente enumerables).
- M **decide** L si lo reconoce y además **se detiene con toda entrada**. Un lenguaje es **decidible** (recursivo) si alguna máquina lo decide (Sipser, 2012, §3.1).

La diferencia no es de forma. Con un decidor, la ausencia de respuesta nunca ocurre: tarde o temprano se sabe si w ∈ L. Con un reconocedor que no se ha detenido, el observador no puede saber si la máquina está a punto de aceptar o si no se detendrá nunca. Un simulador muestra esto como un límite de pasos alcanzado, que **no es un rechazo**.

Todo lenguaje decidible es reconocible, pero no al revés. El ejemplo central es el **problema de la detención**: HALT = { ⟨M, w⟩ : M se detiene con w }. Es reconocible, porque una máquina universal puede simular M con w y aceptar si la simulación termina. Sin embargo, es indecidible (Turing, 1937; Sipser, 2012, §4.2). Si existiera un decidor H para HALT, se podría construir una máquina D que, con la entrada ⟨M⟩, preguntara a H si M se detiene con ⟨M⟩ y entonces hiciera lo contrario. Con la entrada ⟨D⟩, D se detendría si y sólo si no se detiene, lo cual es una contradicción. Su complemento ni siquiera es reconocible: si HALT y su complemento fueran reconocibles, correr los dos reconocedores alternando pasos daría un decidor.

El **teorema de Rice** generaliza el resultado: toda propiedad no trivial del lenguaje que reconoce una máquina (de lo que hace el programa, no de cómo está escrito) es indecidible (Rice, 1953; Hopcroft et al., 2007, §9.3.3). Es el límite que encuentran los compiladores en el Ejercicio 3.

Que un problema sea decidible no significa que se pueda resolver en la práctica. La **decidibilidad** pregunta si existe un algoritmo que siempre termine. La **complejidad** pregunta cuánto tarda: un problema decidible puede requerir tiempo exponencial en el peor caso con todos los algoritmos que se conocen, como la versión de decisión de la mochila, que es NP-completa (Karp, 1972; Sipser, 2012, cap. 7). El Ejercicio 2 hace explícita esa distinción en cada problema.

La práctica tiene tres partes:

1. [**Detención en problemas decidibles**](01-detencion.md): dos máquinas de Turing que deciden lenguajes definidos por una propiedad (tantos 0 como 1, y aⁿbⁿcⁿ), simuladas en AUTECH. Para cada una se da un argumento de que se detiene con toda entrada. También se construye una variante que reconoce el mismo lenguaje sin decidirlo.
2. [**Modelado de problemas computacionales**](02-modelado.md): jarrones, hobbits y ogros, rompecabezas de 8 piezas, mochila y Torres de Hanói, cada uno como lenguaje. Se modelan con autómatas finitos, gráficas, grupos, anillos, gramáticas y máquinas de Turing, y se decide cada uno con un algoritmo que siempre termina.
3. [**Teoría de la Computación y compiladores**](03-compiladores.md): qué modelo sustenta cada fase, con una expresión regular y su AFD, una gramática de expresiones con una derivación y una propiedad indecidible de los programas.
