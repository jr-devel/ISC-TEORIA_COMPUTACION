# Conclusiones

**Diseño.** La mayoría de los autómatas de la Lista 5 usan la pila como contador: se apila un símbolo por cada unidad que hay que recordar y se retira uno por cada unidad que la compensa. Donde no basta un contador simple aparecen dos recursos. Uno es el no determinismo: en 346 hay que adivinar qué igualdad se va a comprobar y en 350b dónde está la mitad. El otro es codificar información en el símbolo apilado: en 347, $P$ o $N$ indican el signo de la diferencia entre ceros y unos. El lenguaje de 346 no lo reconoce ningún autómata determinista, y la clasificación APD/APND del software lo muestra.

**Criterios de aceptación.** Pasar de estado final a pila vacía (357 frente a 360, 361b frente a 361c) cambia una sola transición: la que llega al fondo vacía la pila en lugar de ir a un estado final. Las pruebas muestran que el criterio forma parte del autómata. El autómata del Anexo, con el criterio de pila vacía, no acepta ninguna palabra, porque nunca retira el fondo.

**JFLAP y el software.** Las 130 cadenas de *Multiple Run* (diez por autómata) y las 26 ejecuciones paso a paso dieron en el software lo mismo que en JFLAP, hasta la configuración exacta en la que termina cada paso a paso. JFLAP no guarda el criterio en el `.jff`, sino que lo pregunta al simular. Por eso el software lo pide aparte, lo deduce al abrir un archivo y lo muestra en cada veredicto.

**Transiciones λ.** Son las que hacen que la simulación pueda no terminar. Descartar las configuraciones repetidas resuelve los ciclos que regresan a la misma configuración, pero no los que apilan sin fin. Para esos se dejó un límite y un resultado explícito, *inconcluso*, en lugar de un rechazo que podría ser falso. JFLAP tiene el mismo problema y lo resuelve preguntando si continuar después de cierto número de configuraciones.

**Visualización.** Reutilizar el dibujo de la Práctica 5 funcionó sin cambios, porque el autómata de pila expone los mismos nombres que los finitos. El modo *Todas las ramas* resultó necesario y no sólo un agregado: con un solo recorrido no se ve por qué un APND acepta, porque la rama que acepta puede separarse de las demás desde el primer paso (como en 346).

**Limitaciones.** Con etiquetas largas, como varias transiciones sobre la misma flecha, los diagramas de más de seis u ocho estados todavía requieren arrastrar algunos estados para leerse bien. La simulación por ramas recorta a 400 configuraciones activas por paso.
