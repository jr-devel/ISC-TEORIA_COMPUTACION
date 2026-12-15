# Ejercicio 3. Visualización de autómatas en el software interactivo

El dibujo se programa directamente sobre el lienzo de Flet (`flet.canvas`): no se usa ninguna biblioteca que dibuje autómatas ni Graphviz. El trabajo está repartido en dos capas, como pide la práctica:

| Capa | Archivo | Qué hace |
|---|---|---|
| Cálculo | `src/nucleo/visual.py` | Posición de los estados (`Disposicion`), trazo de las transiciones y lugar de las etiquetas (`Geometria`), cuadros de la simulación (`Animacion`). Sólo produce números; no importa Flet. |
| Dibujo | `src/interfaz/lienzo.py` | `Lienzo` convierte la geometría en figuras del lienzo y atiende el arrastre de los estados. |
| Sección | `src/interfaz/vistas/visualizador.py` | Sección **Visualizador**: elige qué dibujar, muestra el original y el resultado de una conversión y controla la simulación. |

## 3.1. Dibujo del autómata

### Posición inicial: procedimiento propio

`Disposicion.calcular` coloca los estados en cuatro pasos:

1. **Capas.** Un recorrido en anchura desde el estado inicial asigna a cada estado su distancia (número mínimo de transiciones). Los estados de la misma distancia forman una columna; los inaccesibles van en una columna al final.
2. **Orden dentro de cada capa (baricentro).** En cuatro barridos, alternando de izquierda a derecha y de derecha a izquierda, cada capa se ordena por el promedio de la posición de sus vecinos en la capa anterior. Las transiciones quedan más horizontales y se cruzan menos.
3. **Coordenadas.** Las capas se separan 170 unidades y los estados de una capa 120, centrados verticalmente. Ningún par de estados comparte posición.
4. **Bandas.** Si hay muchas capas, la secuencia se dobla en bandas, de ida y de regreso, como al escribir en zigzag. `para_lienzo` prueba cuántas columnas por banda aprovechan mejor el tamaño del lienzo y elige la que da la escala más grande.

### Trazo de las transiciones

`Geometria.de` agrupa en una sola flecha todas las transiciones entre el mismo par de estados; la etiqueta se compacta (`0, 1, …, 9` se escribe `0–9`, y λ va al final). Cada flecha es de uno de tres tipos:

- **Lazo**: una curva cúbica sobre el estado, con la etiqueta arriba.
- **Curva**: si también existe la transición en sentido contrario, las dos se curvan hacia lados opuestos (el punto de control se desplaza sobre la normal izquierda del sentido de avance, que es distinta para cada sentido). También se curva una recta que atravesaría otro estado.
- **Recta**: en los demás casos.

Si dos etiquetas se enciman, la segunda se desliza a lo largo de su flecha (o al otro lado) hasta encontrar un lugar libre. El estado inicial lleva una flecha de entrada y los estados de aceptación un doble círculo.

### Arrastrar estados

El lienzo está dentro de un `GestureDetector`. Al empezar a arrastrar, `Geometria.estado_en` devuelve el estado bajo el puntero; mientras se arrastra, sólo cambia la posición de ese estado y la geometría se vuelve a calcular con las posiciones nuevas, así que las curvas y las etiquetas siguen al estado.

![Visualizador con el AFN de la Práctica 4: el estado q1 se arrastró hacia abajo y las transiciones se recalcularon.](../../evidencias/practica5/app/05-arrastre.png)

### Resultados de las Prácticas 3 y 4

La lista *Qué dibujar* aplica al autómata activo una conversión de las prácticas anteriores y muestra los dos autómatas, uno arriba del otro: quitar transiciones λ, construcción de subconjuntos, AFD mínimo, o una expresión regular convertida con Thompson en AFN-λ junto con su AFD mínimo. Cada diagrama se puede reacomodar por separado.

![Construcción de subconjuntos del AFN 195 de la Lista 3: arriba el original, abajo el AFD de 12 estados, simulando 0110 en el resultado.](../../evidencias/practica5/app/02-conversion-subconjuntos.png)

![Eliminación de transiciones λ del AFN-λ 199 de la Lista 3.](../../evidencias/practica5/app/04-quitar-lambda.png)

![Expresión (a + b)*abb: el AFN-λ de Thompson y el AFD mínimo, con la simulación de aabb en el AFN-λ.](../../evidencias/practica5/app/03-thompson.png)

## 3.2. Simulación gráfica

Se escribe una palabra y se pulsa *Preparar*. `Animacion` llama al mismo simulador de la Práctica 2 (`Automata.recorrer`) y guarda un cuadro por símbolo: lo leído, lo pendiente, el conjunto de estados activos y las transiciones usadas al leer ese símbolo, incluidas las λ de la cerradura. Los botones permiten ir al inicio, retroceder un símbolo, avanzar uno o ir al final. La cinta muestra en gris lo leído y en guinda el último símbolo; el diagrama resalta el estado activo (en un AFN o AFN-λ, el conjunto de estados activos) y las transiciones usadas. Al terminar la palabra aparece si se acepta o se rechaza y por qué.

![AFN de la Práctica 4 con la palabra 0101 después de tres símbolos: se resaltan los dos estados activos.](../../evidencias/practica5/app/01-visualizador-afn.png)

## 3.3. Pruebas automatizadas

El cálculo está separado del dibujo, así que las pruebas (`tests/test_visual.py`, 114 casos) no abren ninguna ventana:

| Prueba | Qué comprueba |
|---|---|
| `test_cada_estado_tiene_una_posicion_unica` | Para cada uno de los 33 `.jff` de la carpeta `automatas/`, cada estado recibe una posición y no hay dos iguales. |
| `test_los_estados_no_se_enciman_ni_al_escalar` | Los círculos no se tocan y las posiciones siguen siendo únicas al ajustarlas al lienzo. |
| `test_lo_resaltado_coincide_con_el_recorrido_del_simulador` | En los 33 autómatas y hasta 60 palabras por autómata, la sucesión de estados resaltados es exactamente la del simulador, y las transiciones resaltadas salen de los estados activos del cuadro anterior con el símbolo leído. |
| `test_el_resultado_coincide_con_las_practicas_anteriores` | El veredicto de la animación coincide con el del AFD mínimo de las Prácticas 3 y 4 en todas las palabras de longitud ≤ 6 de cuatro expresiones. |
| Trazo | Las transiciones de ida y vuelta se curvan a lados opuestos, el lazo queda sobre el estado, una recta que cruzaría un estado se curva y las etiquetas de los autómatas pequeños no se enciman. |
| Animación | Avanzar, retroceder, ir al inicio o al final, la palabra vacía y la cerradura λ del inicio en un AFN-λ. |
| Interfaz | La sección se construye, dibuja, permite mover un estado, anima, cambia de conversión y simula en el resultado. |

Las pruebas pasan en Python 3.11, 3.12 y 3.13 en la integración continua (`.github/workflows/pruebas.yml`).
