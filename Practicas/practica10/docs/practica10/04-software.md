<!-- Generado por herramientas/p10_documentos.py a partir de docs/practica10/plantillas; no editar aquí. -->
# El software en la Práctica 10

La práctica se hizo con AUTECH, como pide el enunciado. El software de las prácticas anteriores sirvió para tres cosas:

1. comprobar las máquinas antes de capturarlas en AUTECH;
2. medir la cota de detención con miles de entradas;
3. decidir y recorrer las instancias del Ejercicio 2.

## Lo nuevo

| Archivo | Qué hace |
|---|---|
| `src/nucleo/problemas.py` | Búsqueda en anchura genérica, gráfica alcanzable y su AFD. Los cinco problemas: `Jarrones` (con el criterio de Bézout), `HobbitsOgros`, `Rompecabezas` (paridad), `Mochila` (fuerza bruta, programación dinámica, verificador) y Hanói (recursión, gramática y gráfica). |
| `src/interfaz/vistas/problemas.py` | Sección **Modelado de problemas**. |
| `herramientas/p10_maquinas.py` | M1, M2, V1 y el AFD de identificadores; las cotas de pasos; `es_identificador`. |
| `herramientas/p10_documentos.py` | Genera los `.jff` de `automatas/practica10/`, los diagramas de `evidencias/practica10/diagramas/` y los documentos de esta carpeta desde `plantillas/`. Inserta las capturas de AUTECH que estén en `evidencias/practica10/autech/` y marca las que falten. |
| `tests/test_practica10.py` | 74 pruebas: pasos y estado final de las 20 corridas de la guía de AUTECH, y lo que AUTECH mostró en las capturas; detención y cota con todas las cadenas cortas y con cadenas largas al azar; V1 frente a M1; AFD frente a la expresión regular; los cinco modelos contra resultados conocidos y entre sí (Bézout contra búsqueda, paridad contra búsqueda, programación dinámica contra fuerza bruta). |

Las máquinas del Ejercicio 1 se pueden abrir en la sección *Máquinas de Turing* (lista de archivos `.jff`) y simular paso a paso, con la cinta y las descripciones instantáneas. Con un límite de pasos, V1 y la cadena `0` dan **inconcluso**, no rechazo. Los AFD de identificadores, jarrones y hobbits se abren en *Biblioteca*.

## Sección «Modelado de problemas»

Se elige un problema y se escribe una instancia; el campo trae un ejemplo y el formato. **Decidir** hace lo siguiente:

- contesta **Sí** o **No** y dice por qué: Bézout para los jarrones, paridad para el rompecabezas y una búsqueda completa o la programación dinámica para los demás;
- muestra la instancia codificada y los datos del modelo: estados explorados, tamaño de la gráfica, la gramática de Hanói con la palabra que genera y la verificación del certificado de la mochila;
- si hay solución, lista la más corta. Con ◀ ▶ se recorre y el estado actual se resalta en la gráfica, que se dibuja cuando tiene 20 estados o menos.

![Jarrones 4 y 3: Bézout, la solución de 6 movimientos y el AFD con el estado del paso 3 resaltado.](../../evidencias/practica10/app/01-jarrones.png)

![Hobbits y ogros: 11 cruces; el paso 5 resaltado en la gráfica de 16 estados seguros.](../../evidencias/practica10/app/02-hobbits.png)

![Rompecabezas: la permutación impar se rechaza sin buscar.](../../evidencias/practica10/app/03-ocho-impar.png)

![Rompecabezas: solución de 14 movimientos recorrida paso a paso.](../../evidencias/practica10/app/06-ocho-solucion.png)

![Mochila: programación dinámica, fuerza bruta y verificación del certificado.](../../evidencias/practica10/app/04-mochila.png)

![Hanói con 2 discos: la gramática, la palabra generada y la gráfica de 9 configuraciones.](../../evidencias/practica10/app/05-hanoi.png)

Los errores de la instancia se muestran como aviso rojo, sin cerrar la aplicación. Ejemplos: una mochila sin las cuatro partes, un tablero con fichas repetidas o una barca de capacidad 0.

## Reproducir

```bash
python3 herramientas/p10_documentos.py     # .jff, diagramas y documentos (necesita Graphviz)
pytest -q tests/test_practica10.py         # las pruebas de esta práctica
TC_SECCION=problemas python src/app.py     # abre la interfaz en la sección nueva
```

Las capturas de la interfaz se tomaron con `TC_DEMO`, que fija el problema, la instancia y el paso: `TC_DEMO="problema=hanoi;instancia=2;paso=2"`.
