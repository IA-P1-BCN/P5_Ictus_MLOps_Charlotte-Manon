# Guion de la voz (capítulos 0 a 8)

Cómo corregir:
- Cambia solo el texto de las líneas. No toques los códigos (`c1_2`…): sirven para colocar cada frase sobre su dibujo.
- Escribe las cifras con números; yo las paso a letras para la voz.
- Para quitar una frase, escribe `BORRAR`. Para añadir una, pon una línea nueva debajo sin código.
- Si el problema es de pronunciación o del dibujo, escríbelo debajo con `>`.


## Capítulo 0 · El problema

**c0_1** Cien pacientes. Cinco tuvieron un ictus.

**c0_2** Un modelo que responde siempre «no» acierta el 95 % de las veces… y no detecta a ninguno de los cinco.

**c0_3** Con ese problema empezamos, y estas son las decisiones que teníamos que tomar para resolverlo.


## Capítulo 1 · La métrica

**c1_1** Primera decisión: elegir bien la métrica, porque el accuracy engaña.

**c1_2** Nuestra métrica es el recall de la clase positiva: de los que tuvieron un ictus, ¿a cuántos detectamos?

**c1_3** Con una condición: que la precision no se hunda.


## Capítulo 2 · El split

**c2_1** Segunda decisión: separar antes de mirar nada.

**c2_2** 60 / 20 / 20, stratified, seed 42.

**c2_3** En validation quedan unos 50 ictus: cada paciente mueve el recall 2 puntos, así que desconfiamos de diferencias pequeñas.

**c2_4** El test se mira una vez, y el preprocessing se ajusta solo con train.


## Capítulo 3 · Los pocos positivos

**c3_1** Con un 5 % de positivos, probamos cuatro cosas.

**c3_2** Sin tratar nada: recall 0, el modelo nunca dice «ictus».

**c3_3** Con class weight: recall 80 %, precision 14 %.

**c3_4** Solo moviendo el umbral: 78 %.

**c3_5** Class weight más umbral elegido en validation: recall 80 %, precision 15,6 %. Nos quedamos con la combinación.

**c3_6** El coste: para detectar a 4 de cada 5, damos un false positive a unas 20 personas sanas por cada 4 detectadas.

**c3_7** El suelo de precision del 15 % es una decisión del equipo, no médica, y es sensible: subirlo unas centésimas baja el recall de 80 a 72.

**c3_8** Es una herramienta de apoyo, no un sustituto.


## Capítulo 4 · El BMI

**c4_1** 201 pacientes no tenían BMI, el 4 %.

**c4_2** Lo fácil era descartarlos. Pero miramos: su tasa de ictus es del 19,9 %, contra 4,3 % en el resto.

**c4_3** Guardan 40 de los 249 ictus: descartarlos era perder el 16 % de los casos.

**c4_9** Una advertencia honesta: el BMI vacío probablemente dice más de cómo se recogió el dato que de la medicina.

> Movida: esta frase y su diapo van aquí, antes de «Cuatro formas de rellenar».

**c4_4** Había que rellenar. Probamos 4 formas, con cross-validation solo sobre train: mediana con BMI missing flag, KNN con BMI missing flag, KNN sin BMI missing flag, mediana sin BMI missing flag.

**c4_5** En AUC-PR: mediana con BMI missing flag, 0,206; KNN con BMI missing flag, 0,205; las dos sin BMI missing flag, 0,181.

**c4_6** El KNN no aporta nada sobre la mediana. El BMI missing flag sí: suma 2,5 centésimas y mejora en los 5 folds, con margen pequeño.

**c4_7** La regla estaba fijada antes de correr nada: la opción compleja solo gana si su mejora media supera la standard deviation.

**c4_8** Ganó la mediana más la columna «BMI missing».


## Capítulo 5 · Qué variables se relacionan con el ictus

**c5_1** Antes, qué variables se relacionan con el ictus. Lo miramos solo sobre train, para no filtrar nada al test.

**c5_2** La edad, la primera: 142 de los 149 ictus de train tienen 50 años o más.

**c5_3** Después, la cardiopatía: 17 % de ictus, frente a 4 sin ella.

**c5_4** La hipertensión: 14 frente a 4. Y la glucosa, más débil.

**c5_5** Tres decisiones más. La glucosa tiene two peaks: añadimos una marca desde 126, umbral clínico fijo.

**c5_6** PROPUESTA: Y el género: un solo paciente figura como «Other». Con una sola fila el modelo no puede aprender nada de esa categoría, así que lo apartamos del entrenamiento, y la app sigue funcionando si llega un caso así.

**c5_7** Y el tabaco: un 30 % de los pacientes figura como «Unknown», es decir, no sabemos si fuman. Lo dejamos como una categoría más, porque no significa «nunca fumó».


## Capítulo 6 · Regularizar y ajustar

**c6_1** La red neuronal tiene dos dense layers, 64 y 32, con Dropout, regularización L2 y early stopping, que restaura los mejores pesos.

**c6_2** Las learning curves muestran el problema que queremos controlar: en train la AUC-PR sigue subiendo y en validation se aplana.

**c6_3** Dropout y L2 dan la mejor validation, 0,244 frente a 0,215 sin ellos, pero no cierran el gap: sigue por encima de 5 puntos, y lo decimos.

**c6_4** Luego buscamos con Optuna: units, dropout, L2, tasa de aprendizaje y class weight.

**c6_5** 30 trials, 17 terminadas, 13 pruned por la mediana.

**c6_6** La mejor llegó a 0,247 de AUC-PR; la red neuronal sin ajustar, 0,244, con el mismo recall.

**c6_7** No hay ganancia más allá del ruido. Lo contamos así, y no ajustamos contra el test.


## Capítulo 7 · Qué modelo

**c7_1** Entrenamos 5 modelos con las mismas métricas: regresión logística, random forest y 3 redes neuronales que cambian una sola cosa cada vez.

**c7_2** El random forest hace overfitting: su recall es 24 puntos mayor en train que en validation; nuestro límite es 5.

**c7_3** El class weight empeora la red neuronal; Dropout y L2 la mejoran.

**c7_4** Otro dato incómodo: el recall se mueve 8 o 9 puntos de un fold a otro. Con 50 ictus no declaramos un campeón por una décima.


## Capítulo 8 · MLflow

**c8_a** Aquí veis todos nuestros runs, en el experimento ictus.

**c8_b** Aquí, las mismas métricas, con los mismos nombres, en cada run.

**c8_c** Aquí comparamos los 5 modelos lado a lado.

Captura nueva (vista de gráficos, sustituye a la de keras-optuna / model_package) · PROPUESTA de texto: Y aquí, en gráficos, cada métrica compara los 5 modelos de un vistazo.

**c8_d** Y aquí, Optuna: 30 trials, cada uno es un run.

**c8_e** BORRAR
