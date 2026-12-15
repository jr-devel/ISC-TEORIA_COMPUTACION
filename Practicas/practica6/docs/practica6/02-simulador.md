# Ejercicio 2. Simulación gráfica de autómatas de pila en el software interactivo

La sección nueva **Autómatas de pila** reutiliza el dibujo y los controles de la simulación gráfica de la Práctica 5. Se respeta la separación en capas de las prácticas anteriores:

| Capa | Archivo | Qué hace |
|---|---|---|
| Lógica | `src/nucleo/pila.py` | Definición del autómata (`AutomataPila`), configuraciones, transiciones aplicables, búsqueda de un recorrido que acepta (`explorar`), simulación de todas las ramas (`SimulacionAP`) y cuadros de la animación (`AnimacionAP`). No importa Flet. |
| Dibujo | `src/nucleo/visual.py`, `src/interfaz/lienzo.py` | Los mismos de la Práctica 5: colocación de los estados, trazo de las transiciones, etiquetas y arrastre. `AutomataPila` expone `estados`, `aristas`, `inicial` y `finales` con los mismos nombres que los autómatas finitos, así que no hubo que cambiar el dibujo. |
| Sección | `src/interfaz/vistas/pila.py` | Definición, diagrama, controles de la simulación, cinta, pila y lista de configuraciones. |

## 2.1. Definición del autómata

Un autómata de pila es $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ (Hopcroft et al., 2007, §6.1.2). En la sección se escribe una transición por renglón:

```text
origen, lee, retira ; destino, apila
q0, a, Z ; q0, YZ        # lee a con Z en el tope y deja YZ (Y queda en el tope)
q1, λ, Z ; q2, Z         # transición λ: no lee nada
```

$Q$, $\Sigma$ y $\Gamma$ se deducen de las transiciones. Aparte se indican el estado inicial, los estados finales, el símbolo inicial de la pila (por omisión `Z`, el de JFLAP) y el **criterio de aceptación**: *Estado final* o *Pila vacía*. *Aplicar* valida la definición: estados, símbolos de $\Sigma$ y de $\Gamma$, que no se lea más de un símbolo y que el criterio exista. Los errores se muestran con el renglón o la transición culpable, y el programa no se cierra.

También se puede abrir cualquier `.jff` de autómata de pila de JFLAP desde la lista *Autómatas de pila en la biblioteca*. Un `.jff` no guarda el criterio, porque JFLAP lo pregunta al simular. Por eso, si el autómata no tiene estados finales se supone pila vacía, y si no, estado final; se puede cambiar con el selector. *Guardar .jff* escribe el autómata con las posiciones del diagrama, y ese archivo se abre en JFLAP.

Junto a la definición se muestran la tupla, el número de estados y transiciones y si es determinista (APD) o no (APND). La prueba de determinismo es la de Hopcroft et al. (2007, §6.4.1): dos transiciones del mismo estado chocan si sus retiros pueden coincidir en el tope y leen el mismo símbolo, o si una de las dos es λ.

## 2.2. Procesamiento

Una **configuración** es la terna (estado, entrada pendiente, contenido de la pila). La pila se escribe con el tope a la **izquierda**, igual que en JFLAP y en la Tarea 5. Una transición `a, X/γ` se puede aplicar si el estado coincide, la entrada pendiente empieza con `a` (o `a` es λ) y la pila empieza con `X` (o `X` es λ). Al aplicarla se consume `a`, se quita `X` del tope y se pone `γ`, con su primer símbolo como tope nuevo.

- **Estado final**: se acepta si alguna configuración consumió toda la palabra y está en un estado de $F$, con cualquier contenido de la pila.
- **Pila vacía**: se acepta si alguna configuración consumió toda la palabra y dejó la pila vacía, en cualquier estado.

El autómata es no determinista, así que la búsqueda (`explorar`) recorre en anchura todas las configuraciones alcanzables, sin repetir ninguna. Si encuentra una de aceptación, devuelve el recorrido que lleva a ella; al ser una búsqueda en anchura, es el más corto. Si no encuentra ninguna, devuelve el recorrido que más avanzó en la entrada, que muestra dónde se atora el autómata.

**Transiciones λ que no terminan.** Un ciclo de transiciones λ que regresa a la misma configuración no es problema, porque las configuraciones repetidas se descartan. Lo que sí puede no terminar es un ciclo λ que **apila**: cada vuelta produce una configuración nueva, con una pila más larga. Para eso la búsqueda tiene un límite de configuraciones (20 000 por omisión). Si se alcanza sin haber aceptado, el resultado es **inconcluso** y no rechazo, porque no se exploró todo. `tests/test_pila.py` incluye un autómata con `λ, Z/XZ` y `λ, X/XX` que comprueba este caso.

## 2.3. Simulación gráfica

Se escribe la palabra y se pulsa *Preparar*. Los botones ⏮ ◀ ▶ ⏭ van al inicio, retroceden **una transición**, avanzan una o van al final. Hay dos modos:

- **Un recorrido**: sigue un solo camino, una transición por paso. Si la palabra se acepta es el recorrido de aceptación más corto; si se rechaza, el que llega más lejos.
- **Todas las ramas**: en cada paso aplica a cada configuración activa todas sus transiciones aplicables, como el *Step by State* de JFLAP. Se listan las configuraciones activas de ese paso (en verde la que acepta) y las que se detuvieron porque no tenían movimiento. Así se distinguen las configuraciones cuando hay varias transiciones posibles.

En cada paso se muestran:

- en el diagrama, el estado o los estados activos y las transiciones usadas, en guinda;
- la **cinta**, con lo leído en gris y lo pendiente en negro;
- la **pila** dibujada como columna, con el tope arriba y resaltado (si tiene más de 12 símbolos se indica cuántos faltan);
- el estado, la entrada pendiente, el símbolo del tope, la pila completa como texto y la transición aplicada.

Al llegar al final aparece *Aceptada* o *Rechazada* con la razón y el criterio usado, o *Inconcluso* si se alcanzó el límite.

![Ejercicio 346 (a^i b^j c^k con i = j o j = k), un recorrido de aabbc después de 4 transiciones: el autómata eligió la rama i = j, está en q2 con A en el tope y la transición usada b, A/λ resaltada.](../../evidencias/practica6/app/01-recorrido-346.png)

![El mismo autómata en modo «Todas las ramas», paso 3: cuatro configuraciones activas, una por cada rama no determinista, y la que se detuvo.](../../evidencias/practica6/app/02-ramas-346.png)

![Ejercicio 357 (a^n b^m a^n) por pila vacía: aabbaa se acepta al vaciar la pila con λ, Z/λ.](../../evidencias/practica6/app/03-aceptada-pila-vacia-357.png)

![Ejercicio 345 (0^n 1^n) con 0000111 en modo «Todas las ramas»: ya no queda ninguna configuración activa; se muestra la que más leyó, (q1, λ, XZ), que no puede llegar a q2 porque queda una X.](../../evidencias/practica6/app/04-rechazada-345.png)

La sección se abre con el autómata del Anexo 1 de la práctica ($a^nb^n$, $n \ge 1$, con $X$ como fondo de la pila). El recorrido de `aabb` pasa por las mismas seis configuraciones del Anexo: (q0, aabb, X), (q0, abb, YX), (q0, bb, YYX), (q1, b, YX), (q1, λ, X) y (q2, λ, X).

![El autómata del Anexo 1 con aabb aceptada.](../../evidencias/practica6/app/05-anexo-anbn.png)

Hay dos diferencias de notación con el Anexo. La primera: el Anexo escribe la pila con el tope a la derecha (`XYY`), y el software y JFLAP la escriben con el tope a la izquierda (`YYX`); es la misma pila leída en el otro sentido. La segunda: el código de Graphviz del Anexo 2 tiene además una transición λ, X de 2 a 0. Esa transición haría aceptar también `abab`, de modo que el lenguaje sería $(a^nb^n)^+$ y no $a^nb^n$; por eso no se incluyó.

## 2.4. Pruebas automatizadas

`tests/test_pila.py` tiene 75 casos y no abre ninguna ventana; `tests/test_interfaz.py` agrega uno que maneja la sección como lo haría un usuario. En total el repositorio pasa 513 pruebas en Python 3.11, 3.12 y 3.13.

| Grupo | Qué comprueba |
|---|---|
| Operaciones de pila | La configuración inicial es (q₀, w, Z). Apilar deja el primer símbolo en el tope; retirar una cadena exige que esté completa en el tope; retirar λ no toca la pila; con la pila vacía sólo se aplican transiciones que no retiran. |
| Transiciones λ | No consumen entrada. Un ciclo λ que no crece termina en rechazo; un ciclo λ que apila sin fin da *inconcluso*. |
| Criterios | $a^nb^n$ por estado final y por pila vacía, con todas las palabras sobre $\{a, b\}$ de longitud ≤ 10. El mismo autómata cambia de lenguaje al cambiar de criterio. |
| Definición | Errores de formato, estados o símbolos fuera de $Q$, $\Sigma$ o $\Gamma$, criterio inválido, determinismo, ida y vuelta `.jff` y diccionario. |
| Simulación | Las ramas del ejemplo paso por paso, avanzar y retroceder, no avanzar después de terminar, y que la simulación por ramas y la búsqueda den el mismo veredicto en los 13 autómatas. |
| Comparación con JFLAP | Para los 13 autómatas del Ejercicio 1, las diez cadenas de *Multiple Run* dan el mismo veredicto que JFLAP. Además, la configuración final del paso a paso (estado, entrada pendiente, pila y número de pasos) es la misma que dejó *Step by State*. Los resultados de JFLAP están en `tests/datos/jflap_p6.json`, escritos por `herramientas/p6_pilas.py` al tomar las capturas. |
| Animación | Un recorrido avanza una transición por cuadro y resalta la transición correcta. Los estados resaltados en modo ramas coinciden con la simulación. Un rechazo muestra la configuración detenida. |
