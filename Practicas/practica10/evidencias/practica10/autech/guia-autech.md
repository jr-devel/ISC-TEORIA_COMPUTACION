---
title: "Práctica 10 · Guía de capturas en AUTECH"
geometry: margin=1.8cm
mainfont: DejaVu Sans
monofont: DejaVu Sans Mono
fontsize: 10pt
---

En AUTECH: **Herramientas → Máquina de Turing** (pestañas *Definición*, *Simulación* y *Grafo*). En todas las máquinas el blanco es □ (en algunas pantallas de AUTECH aparece como `_`), el estado inicial es **q0** y el de aceptación es **qa**. Las tres máquinas ya están probadas en el simulador del software: con estas reglas, los resultados deben ser los de las tablas. Si AUTECH da otro resultado o pide un formato distinto, mándame la captura y lo ajusto. «Pasos» son transiciones; el reproductor de AUTECH muestra dos cuadros más (el inicio y el veredicto), como en la lámina 40.

**Cómo mandarlas:** adjúntalas en el chat con el nombre que indica cada tabla (o en el orden de la lista). Las capturas de pantalla completas del teléfono están bien.

# 1. M1: cadenas binarias con tantos 0 como 1 (ejercicio 393)

Estados: q0, q1, q2, q3, qa. Σ = {0, 1}. Γ = {0, 1, X, □}. Inicial q0. Final qa.

| # | Regla |
|---|---|
| 1 | q0, X → q0, X, R |
| 2 | q0, 0 → q1, X, R |
| 3 | q0, 1 → q2, X, R |
| 4 | q0, □ → qa, □, R |
| 5 | q1, 0 → q1, 0, R |
| 6 | q1, X → q1, X, R |
| 7 | q1, 1 → q3, X, L |
| 8 | q2, 1 → q2, 1, R |
| 9 | q2, X → q2, X, R |
| 10 | q2, 0 → q3, X, L |
| 11 | q3, 0 → q3, 0, L |
| 12 | q3, 1 → q3, 1, L |
| 13 | q3, X → q3, X, L |
| 14 | q3, □ → q0, □, R |

| Cadena | Resultado esperado | Pasos | Captura |
|---|---|---|---|
| λ (vacía) | acepta en qa | 1 | `m1-vacia.png` (pantalla del veredicto) |
| 01 | acepta en qa | 7 | `m1-01.png` |
| 10 | acepta en qa | 7 | `m1-10.png` |
| **0110** | acepta en qa | 17 | **`m1-0110-simulacion.png` y `m1-0110-grafo.png`** |
| 1100 | acepta en qa | 19 | `m1-1100.png` |
| 0 | rechaza en q1 | 1 | `m1-0.png` |
| 1 | rechaza en q2 | 1 | `m1-1.png` |
| 00 | rechaza en q1 | 2 | `m1-00.png` |
| **011** | rechaza en q2 | 7 | **`m1-011-simulacion.png` y `m1-011-grafo.png`** |
| 1101 | rechaza en q2 | 10 | `m1-1101.png` |

**Captura de la pestaña Definición:** `m1-definicion.png` (las que quepan; si son varias pantallas, `m1-definicion-1.png`, `-2`…).

# 2. M2: aⁿbⁿcⁿ (ejercicio 395)

> Nota posterior: en M2, las dos pestañas (*Simulación* y *Grafo*) se capturaron con `aaabbbccc` (aceptada) y `cba` (rechazada); `aabbcc` y `aabbc` quedaron como corridas sencillas.

Estados: q0, q1, q2, q3, q4, q5, qa. Σ = {a, b, c}. Γ = {a, b, c, X, Y, Z, □}. Inicial q0. Final qa.

| # | Regla | # | Regla |
|---|---|---|---|
| 1 | q0, a → q1, X, R | 11 | q3, b → q3, b, L |
| 2 | q0, Y → q4, Y, R | 12 | q3, Y → q3, Y, L |
| 3 | q0, □ → qa, □, R | 13 | q3, Z → q3, Z, L |
| 4 | q1, a → q1, a, R | 14 | q3, X → q0, X, R |
| 5 | q1, Y → q1, Y, R | 15 | q4, Y → q4, Y, R |
| 6 | q1, b → q2, Y, R | 16 | q4, Z → q5, Z, R |
| 7 | q2, b → q2, b, R | 17 | q4, □ → qa, □, R |
| 8 | q2, Z → q2, Z, R | 18 | q5, Z → q5, Z, R |
| 9 | q2, c → q3, Z, L | 19 | q5, □ → qa, □, R |
| 10 | q3, a → q3, a, L | | |

| Cadena | Resultado esperado | Pasos | Captura |
|---|---|---|---|
| λ (vacía) | acepta en qa | 1 | `m2-vacia.png` |
| abc | acepta en qa | 8 | `m2-abc.png` |
| **aabbcc** | acepta en qa | 23 | **`m2-aabbcc-simulacion.png` y `m2-aabbcc-grafo.png`** |
| aaabbbccc | acepta en qa | 46 | `m2-aaabbbccc.png` |
| aaaabbbbcccc | acepta en qa | 77 | `m2-aaaabbbbcccc.png` |
| a | rechaza en q1 | 1 | `m2-a.png` |
| abcc | rechaza en q5 | 7 | `m2-abcc.png` |
| **aabbc** | rechaza en q2 | 13 | **`m2-aabbc-simulacion.png` y `m2-aabbc-grafo.png`** |
| acb | rechaza en q1 | 1 | `m2-acb.png` |
| cba | rechaza en q0 | 0 | `m2-cba.png` |

**Definición:** `m2-definicion.png`.

# 3. V1: variante de M1 que reconoce el mismo lenguaje pero no siempre se detiene

Son las 14 reglas de M1 **más** estas dos (agrega el estado **qn**, que no es final):

| # | Regla |
|---|---|
| 15 | q1, □ → qn, □, R |
| 16 | qn, □ → qn, □, R |

Con la cadena **0**, la máquina se va a la derecha para siempre. Quiero ver qué hace AUTECH: si sigue corriendo, si tiene un límite de pasos, si avisa algo.

| Cadena | Qué debe pasar | Captura |
|---|---|---|
| **0** | no se detiene (avanza a la derecha sin fin) | `v1-0-simulacion.png` tras varios pasos, `v1-0-grafo.png`, y la pantalla de lo que muestre AUTECH al correrla completa (`v1-0-final.png`) |
| 1 | rechaza en q2 (1 paso), como M1 | `v1-1.png` |
| 01 | acepta en qa (7 pasos), como M1 | `v1-01.png` |

Dime también, en texto: ¿AUTECH tiene un límite de pasos? ¿Cuál? ¿Qué mensaje da?

# 4. Ejercicio 3: autómata finito de los identificadores

En AUTECH, el simulador de **autómatas finitos** (AFD). Para no meter 63 símbolos, el alfabeto usa clases: **l** = letra, **d** = dígito, **_** = guion bajo. La expresión regular es (l | _)(l | d | _)\*.

Estados: q0 (inicial), q1 (final), q2 (sumidero, no final). Σ = {l, d, _}.

| Estado | l | d | _ |
|---|---|---|---|
| → q0 | q1 | q2 | q1 |
| \* q1 | q1 | q1 | q1 |
| q2 | q2 | q2 | q2 |

| Cadena | Resultado esperado | Captura |
|---|---|---|
| **l_d** | acepta | **`afd-l_d.png`** (y `afd-grafo.png` con el diagrama) |
| _ | acepta | `afd-_.png` |
| ldl | acepta | `afd-ldl.png` |
| **dl** | rechaza (termina en q2) | **`afd-dl.png`** |
| λ (vacía) | rechaza (termina en q0) | `afd-vacia.png` |

Si el simulador de AFD de AUTECH admite letras y dígitos reales en lugar de clases, puedes usar a, b, 0, 1 y _ (dime cuál usaste).

# 5. Datos del teléfono

Para las referencias: modelo del teléfono y la versión de AUTECH (Ajustes → Acerca de, si existe).
