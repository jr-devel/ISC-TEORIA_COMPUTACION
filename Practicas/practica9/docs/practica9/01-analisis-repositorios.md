# Ejercicio 1. Análisis de implementaciones existentes

Los dos repositorios del enunciado son entregas del mismo proyecto del curso CS 154 de San José State University. Cada uno es una máquina de Turing de JFLAP que recibe en su cinta un AFD codificado y una cadena, y escribe A si el AFD acepta la cadena o R si la rechaza. Las dos se probaron en JFLAP 7.1, sin abrir la ventana, con `herramientas/capturas-jflap/CorrerTM.java`, usando los casos de prueba que trae cada repositorio.

## 1.1. Cómo representan el AFD y su entrada

Los dos usan el formato del proyecto, todo en unario y en una sola cadena:

| Parte | Cómo se escribe | Ejemplo |
|---|---|---|
| Entrada w | Cada símbolo en unario (a = 1, b = 11, c = 111, …), con un 0 entre símbolos. Si w = λ, no se escribe nada. | w = bba → `1101101` |
| Una transición δ(qᵢ, x) = qⱼ | La marca D y tres campos separados por 0: estado actual, símbolo y estado siguiente, cada uno en unario. El estado inicial es 1. | δ(q₁, a) = q₂ → `D11010111` (q₀ = 1, q₁ = 11, q₂ = 111) |
| Estados de aceptación | La marca F y los estados separados por 0. F va aunque no haya ninguno. | F = {q₀, q₁} → `F1011` |

La cadena completa es w, después todas las transiciones y al final F. Por ejemplo, el AFD de $b^n a^m$ ($m \le 1$) del primer repositorio, con w = bba, es

```text
1101101D101101D101011D110110111D11010111D1110110111D111010111F1011
```

Q y Σ no se escriben: basta con sus códigos dentro de las reglas, de w y de F. El orden de las transiciones no importa, y las máquinas no revisan el formato: suponen que la cadena está bien escrita.

## 1.2. Cómo la procesan

**HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA.** `block_machine_new.jff` es una máquina con bloques de construcción: un bloque con `input.jff` (41 estados, 229 transiciones) que simula el AFD y un bloque con `output_new.jff` (17 estados) que escribe la respuesta. Una traza con la entrada `11D10101…F11` muestra el procedimiento:

1. Al final de la cinta agrega `C1T`: C y el estado actual (1 = q₀), y T como marca de fin.
2. Para cada símbolo de w, recorre las reglas de derecha a izquierda. A la regla que revisa le cambia la D por A, y compara su estado actual con el que sigue a C, marcando los unos con *x* y *z*.
3. Si la regla no coincide en el estado o en el símbolo, la marca con N y pasa a la anterior. Con la que coincide, escribe el estado siguiente después de C y borra de la cinta el símbolo de w que acaba de leer.
4. Cuando w se acaba, el segundo bloque compara el estado de C con la lista de F y escribe A o R.

**dankolesnikov/DFAtoTuringMachine.** `FinalRelease.jff` (48 estados, 18 de ellos bloques de construcción guardados en `blocks/`, y 138 transiciones) hace lo mismo con otras marcas (*x*, *y*, *z*, *d*, *X*): marca el símbolo actual de w, busca la regla del estado y el símbolo, actualiza el estado y, al terminar w, revisa F. Usa además la negación de JFLAP (`!x`, `!□`). El README advierte: «There are bugs in this machine».

**Resultados en JFLAP 7.1** con los casos de cada repositorio:

| Repositorio | Casos | Respuesta correcta | Errores |
|---|---:|---:|---|
| HaiTrieuNg (`block_machine_new.jff`) | 142 (96 de aceptación y 46 de rechazo, de `Accept_input.txt`, `Accept_input_not_inorder.txt` y `Reject_input.txt`) | 142 | Ninguno |
| dankolesnikov (`FinalRelease.jff`) | 20 (11 de aceptación y 9 de rechazo, de `test data/AYF17TestData.txt`) | 13 | 9 de 9 rechazos bien. De las 11 aceptaciones, sólo 4 escriben A; 4 escriben R y 3 se detienen sin escribir nada. |

## 1.3. ¿Son máquinas de Turing universales?

**¿Qué hace universal a una máquina?** Una MTU es una sola máquina fija que recibe como dato la descripción ⟨M⟩ de **cualquier** máquina de Turing M, junto con una entrada w, y se comporta como M sobre w: acepta si M acepta, se detiene sin aceptar si M lo hace y no se detiene si M no se detiene (Hopcroft et al., 2007, §9.2.3; Sipser, 2012, §4.2). Sus transiciones son fijas, pero lo que simula no lo está: el comportamiento está en la cinta. Lo que la hace universal es la clase de máquinas que admite como dato. Si sólo admite AFD, es una máquina que simula AFD, aunque reciba la descripción en la cinta.

**Comparación con una MTU.**

| Lo que debe hacer una MTU | Estas máquinas |
|---|---|
| Recibir la descripción de otra máquina como entrada | Sí: el AFD llega en la cinta y no está en las transiciones. En este punto se parecen a una MTU. |
| Admitir cualquier máquina de Turing | No: sólo AFD. Una regla tiene tres campos (estado, símbolo, estado siguiente) y no hay dónde decir qué escribir ni hacia dónde moverse. |
| Escribir en la cinta de M | No: el AFD no escribe y su cadena no cambia. |
| Mover la cabeza de M hacia los dos lados | No: la cabeza simulada sólo avanza, un símbolo por paso. |
| Simular máquinas que no se detienen | No hace falta: un AFD da exactamente $\lvert w\rvert$ pasos, así que estas máquinas siempre se detienen. Una MTU no puede garantizarlo: si M no se detiene, U tampoco. |
| Leer o escribir el blanco y crecer la cinta | No: sólo recorren w. |

**Conclusión: no son máquinas de Turing universales.** Son simuladores universales de AFD: una máquina fija que ejecuta cualquier AFD descrito en su cinta. Como un AFD siempre se detiene, son *decisores* de $\{\langle M, x\rangle \mid M \text{ es un AFD y acepta } x\}$, un lenguaje recursivo (ver el ejercicio 461). Para que fueran universales, cada regla necesitaría dos campos más, el símbolo que se escribe y el movimiento, y la máquina tendría que poder reescribir la cinta simulada y mover su cabeza a la izquierda. Es justo lo que agrega la versión del mismo proyecto para máquinas de Turing (lyhng/universal-tm, sección 2.1): reglas de cinco campos «D origen 0 lee 0 destino 0 escribe 0 movimiento».

## 1.4. Ejercicio teórico (461 de la Lista 8)

**Enunciado.** Demuestre que es recursivo el lenguaje

$$L = \{\langle M, x\rangle \mid M \text{ es un AFD y } M \text{ se detiene al procesar } x\}.$$

**Observación clave.** Un AFD lee un símbolo en cada paso y no tiene transiciones λ. Con una entrada $x$ da a lo más $\lvert x\rvert$ pasos: exactamente $\lvert x\rvert$ si su δ está definida en todo el camino, y menos si falta alguna transición, porque entonces se detiene antes. Por lo tanto, **todo AFD se detiene con toda entrada**, y $L$ es el conjunto de las cadenas que son codificaciones bien formadas $\langle M, x\rangle$ con $M$ un AFD.

**Algoritmo $D$** con entrada $s$:

1. Verificar que $s$ tiene la forma $\langle M, x\rangle$: que $M$ codifica una quíntupla $(Q, \Sigma, \delta, q_0, F)$ con $q_0 \in Q$ y $F \subseteq Q$, que hay a lo más una transición para cada par $(q, a)$ y que $x \in \Sigma^*$. Si no, rechazar.
2. Simular $M$ sobre $x$ con un contador de pasos. En cada paso se busca en la codificación la transición del estado actual con el siguiente símbolo, como lo hacen las máquinas de la sección 1.2. Detenerse cuando $M$ se detenga, lo que ocurre a lo más tras $\lvert x\rvert$ pasos.
3. Aceptar.

**$D$ siempre se detiene.** El paso 1 recorre una cadena finita. El paso 2 da a lo más $\lvert x\rvert$ pasos, y cada uno consiste en buscar en una codificación finita. El contador acota la simulación aunque $M$ estuviera mal construida.

**$D$ es correcto.** Acepta exactamente las codificaciones bien formadas de un AFD con una cadena, y por la observación clave ésas son las de $L$. Las demás cadenas no codifican un AFD y $D$ las rechaza en el paso 1.

**Conclusión.** $L$ es recursivo: la máquina de Turing $D$ lo decide. La misma cota muestra que también es recursivo $\{\langle M, x\rangle \mid M \text{ es un AFD que acepta } x\}$: en el paso 3, se acepta sólo si $M$ terminó en un estado de $F$. Las dos máquinas de la sección 1.2 son, en esencia, implementaciones de ese decisor.
