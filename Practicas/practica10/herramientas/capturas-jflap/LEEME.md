# Capturas automáticas de JFLAP

Programas con los que se generaron todas las capturas de JFLAP de las tareas y las prácticas. Usan las clases del propio JFLAP 7.1, así que lo que se ve es exactamente lo que dibuja JFLAP.

| Archivo | Para qué sirve |
|---|---|
| `Captura.java` | Abre cada `.jff`, ejecuta *Multiple Run* (autómatas) o *Multiple Brute Force Parse* (gramáticas, con *Multiple CYK Parse* si la fuerza bruta no termina) y guarda la ventana como PNG. |
| `Especial.java` | *Step with Closure* (paso a paso), *Convert FA to RE* (eliminando estados en un orden dado) y *Compare Equivalence*. |
| `Gramaticas.java` | *Transform Grammar* (captura cada etapa y exporta la FNC), *Test for Grammar Type* y *CYK Parse* con su árbol. |

## Requisitos

- Java 11 o superior.
- `JFLAP7.1.jar` en esta carpeta.
- En Linux sin pantalla, `xvfb-run`.

## Uso

```
javac -cp JFLAP7.1.jar -d build Captura.java Especial.java Gramaticas.java
java -cp JFLAP7.1.jar:build Captura lista.txt resultados.txt
java -cp JFLAP7.1.jar:build Especial ordenes.txt resultados.txt
```

En Windows, el separador de `-cp` es `;` en lugar de `:`.

`lista.txt` lleva una línea por archivo, con los campos separados por tabuladores: `ruta.jff`, `salida.png` y las cadenas separadas por el carácter U+001F. Una celda vacía equivale a λ; para una expresión regular, el tercer campo es `-`.

`ordenes.txt` lleva una orden por línea, con los campos separados por tabuladores:

- `paso  ruta.jff  salida.png  entrada  pasos`
- `fare  ruta.jff  salida.png  q1,q2,...  cuántos  si|no` (con `si` exporta y muestra la expresión)
- `equiv  ruta.jff  salida.png  otro.jff` (si `otro.jff` es una expresión regular, JFLAP la convierte antes a AFN)
- `pasotm  ruta.jff  salida.png  entrada  pasos` (máquina de Turing paso a paso)

`Gramaticas` lee órdenes del mismo modo:

- `transformar  ruta.jff  prefijo  salida-fnc.jff` (guarda `prefijo-1-lambda.png`, `-2-unit`, `-3-useless`, `-4-chomsky` según las etapas que muestre JFLAP)
- `tipo  ruta.jff  salida.png`
- `cyk  ruta.jff  salida.png  cadena`

- `pasoap  ruta.jff  salida.png  entrada  pasos` (autómata de pila: *Step by State* con el criterio de `-Daceptacion=final|vacia`; además guarda `salida-traza.png` con la ventana *Trace* de la configuración que acepta o de la que más avanzó)

En la Práctica 6 todo esto lo dispara `python3 herramientas/p6_pilas.py --capturar` desde la raíz del repositorio (con `TC_CAPTURAS` apuntando a la carpeta donde están `JFLAP7.1.jar` y las clases compiladas).

Cada programa escribe en `resultados.txt` lo que respondió JFLAP: Accept o Reject de cada cadena, la expresión obtenida o el veredicto de equivalencia. Así se pudo comparar cada captura con el resultado esperado.
