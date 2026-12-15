<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# Conclusiones

**Una simulación no demuestra la detención; un argumento sí.** Las veinte corridas de AUTECH muestran que M1 y M2 se detienen con esas veinte cadenas. El argumento de las pasadas lo asegura para todas: una cantidad que no es negativa (los símbolos sin marcar) baja en cada pasada, y cada pasada es acotada. Además da una cota explícita, (⌊n/2⌋ + 1)(2n + 2) pasos para M1. Las pruebas automáticas se usaron después para revisar el argumento: con todas las cadenas de hasta 12 símbolos, ninguna corrida pasó la cota. El orden importa. Si las pruebas hubieran ido primero, sólo habrían mostrado más casos, no que el argumento fuera cierto.

**Decidir es una propiedad del lenguaje; detenerse, de la máquina.** V1 reconoce el mismo lenguaje que M1 y sólo tiene dos reglas más, pero ya no es un decidor. El ejemplo muestra lo que significa «decidible»: que *existe* una máquina que siempre se detiene, no que toda máquina para el lenguaje lo haga. También muestra el límite de cualquier simulador. AUTECH y el software sólo pueden decir «se alcanzó el límite»; ninguno puede decir «no se detendrá», porque eso sería decidir el problema de la detención.

**El modelo determina el costo.** En el Ejercicio 2, los cinco problemas son decidibles por el mismo motivo: sus espacios de búsqueda son finitos, así que una búsqueda en anchura termina. Lo interesante fue cuánto cambia el costo según el modelo:

- en los jarrones, ver las cantidades como un ideal del anillo ℤ reduce una búsqueda sobre (a + 1)(b + 1) estados a un mcd;
- en el rompecabezas, ver los tableros como permutaciones reduce una búsqueda sobre 181 440 estados a contar inversiones;
- en la mochila no se conoce un modelo así, y la NP-completitud sugiere que no existe;
- en Hanói, la gramática describe con O(n) reglas una solución que mide 2ⁿ − 1: el costo está en la respuesta, no en buscarla.

**La codificación es parte del problema.** El mismo algoritmo para hobbits y ogros es polinomial si n se escribe en unario y exponencial si se escribe en binario. La programación dinámica de la mochila es rápida o inútil según el número de dígitos de W. «Eficiente» siempre se mide contra el tamaño de la entrada escrita, y por eso hay que fijar la codificación antes de discutir la complejidad.

**Los compiladores usan la teoría en dos sentidos.** En las dos primeras fases, la teoría es una herramienta: el analizador léxico es el AFD mínimo de una expresión regular, y el sintáctico es un autómata de pila determinista construido a partir de una gramática. En las fases que dependen de lo que *hace* el programa, la teoría marca un límite: por el teorema de Rice, ninguna optimización exacta es posible, y todo análisis útil es una aproximación conservadora. Conocer ese límite evita intentar construir analizadores exactos de comportamiento, que no pueden existir.

**Retos.**

- Elegir problemas que mostraran conceptos distintos: un AFD (jarrones, hobbits), un grupo (rompecabezas), un anillo (Bézout), una gramática (Hanói) y una máquina de Turing no determinista (mochila).
- Formular cada uno como lenguaje sin perder lo que lo hace interesante. Por ejemplo, la mochila sólo se convierte en un problema de decisión al agregarle una cota.
- Dibujar gráficas de estados legibles: la de los jarrones tiene 50 aristas en 14 estados, y la del rompecabezas, 181 440 vértices, sólo se describe por niveles.

**Aplicaciones.**

- Los mismos modelos aparecen en planificación (búsquedas en espacios de estados, como en Russell y Norvig, 2021).
- En criptografía y teoría de números, el criterio de Bézout es el algoritmo de Euclides extendido.
- La verificación de software usa autómatas sobre las acciones de un sistema, como el AFD de los jarrones.
- En los compiladores, las herramientas como `flex`, `bison` y ANTLR son la teoría de las Unidades I y II convertida en programas.

**Limitaciones.**

- Las corridas de AUTECH se tomaron a mano; el software sólo reproduce sus números.
- La suficiencia del criterio de Bézout y la del de paridad se argumentaron y se comprobaron exhaustivamente en instancias pequeñas, pero no se demostraron formalmente aquí.
- Los ejemplos de compiladores usan clases de caracteres (l, d, \_) en lugar del alfabeto completo, para que el AFD se pueda capturar en el teléfono.
