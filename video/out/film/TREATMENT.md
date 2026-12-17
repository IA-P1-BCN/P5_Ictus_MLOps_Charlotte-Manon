# Tratamiento v3: "Las decisiones detrás del modelo" (clasificación de ictus, hospital F5)

Estilo: Stick-figure Explainer (`styles/stick-explainer`). Estado: **borrador para revisión; nada está construido ni renderizado** (salvo los 9 fotogramas clave de `storyboard/`, que siguen la v2 y hay que ponerlos al día, ver §10).
Idioma: **español** (voz y subtítulos, una sola línea de subtítulo, sin pila chino/inglés).
Duración objetivo: **≈ 10 min** de vídeo, para dejar ≈ 5 min a la **demo de Streamlit en directo** y a las preguntas dentro de los 15 min.
Las cifras vienen de `README.md` y `docs/DECISIONS.md` a 16/12/2026. **Las marcadas ⚠ dependen de trabajo aún no cerrado.**

## 1. Cambios respecto a la v2 (revisión de Charlotte, PR #136)

| Punto | Qué cambia en esta versión |
|---|---|
| #143 | Cap. 0: pasado ("tuvieron"), no futuro. Cap. 4: la voz lee las cifras de la pantalla (0,206 y 0,181) |
| #142 | **La demo de Streamlit va en directo, después del vídeo.** Se elimina la grabación del cap. de la app (esto sustituye la decisión anterior de grabarla dentro del vídeo). El presupuesto de tiempo se rehace |
| #138 | Capítulo nuevo "Regularizar y ajustar la red": arquitectura, curvas de pérdida, Optuna mostrado (no solo nombrado) |
| #139 | El cap. del test planifica F1, AUC-ROC, matriz de confusión e importancia de variables (huecos ⚠ hasta T23/T24); la tabla T16 se enseña tras las barras |
| #141 | Capítulo nuevo "Cómo trabajamos" (tablero, ramas, PRs, CI, Docker, Render ⚠) |
| #140 | Un fotograma de ≈ 20 s sobre qué variables se relacionan con el ictus, con la mención "solo sobre train" |
| Tiempo | Se funden los antiguos caps. 3 y 4 (desequilibrio + ondulación del umbral) y el cap. de otras decisiones del EDA queda en 3 viñetas |

## 2. Estructuras candidatas y elegida

**A. Un expediente, varias decisiones (tarjetas de decisión en orden cronológico)** · **B. Un viaje del dato** ·
**C. Un juicio.** Elegida, como en la v2: **A con el recurso de B.** La *tarjeta de decisión* (**problema → opciones →
evidencia → decisión**) es lo que pide el jurado, y el hilo de B (los mismos 100 pacientes que cambian de sitio según
cada decisión) evita la monotonía. Los capítulos de MLOps y trabajo en equipo usan la cadena en lugar de la tarjeta.

## 3. Logline y arco

*Un modelo que siempre dice "no" acierta el 95 % y no sirve para nada; esta es la historia de las decisiones que
tomamos para que sirva, y de las pruebas que hicimos antes de tomarlas.*

- **Planteamiento (0:00–0:55):** 100 pacientes, 5 con ictus. "Siempre no" = 95 % y 0 detectados. Cambiamos la métrica.
- **Nudo (0:55–7:35):** split sin fugas, desequilibrio y umbral, BMI faltante, EDA, la red y su ajuste, qué modelo, MLflow.
- **Desenlace (7:35–10:00):** regla de selección, test mirado una vez, de modelo a app, cómo trabajamos, límites honestos.
  Después del vídeo: **demo en directo**.

**Acento (un solo significado): "paciente que tuvo un ictus / el que el modelo no debe perder".** Nunca se usa para
resaltar otra cosa. Para señalar elementos en las capturas se usan corchetes y subrayados **de tinta**, no de acento.

## 4. Referencia (benchmark)

- **Aprender:** la gramática del estilo (una idea por pantalla, el guion lleva la lógica, el pulso a lo largo del
  suelo); "la multitud es el gráfico" para el desequilibrio; capturas enmarcadas como un panel papel pálido, con la
  persona de palitos apuntando, como en un tutorial hablado.
- **No tomar:** personajes, diseños, tipografías o música de ningún canal concreto (el estilo prohíbe nombrarlos).

## 5. Movimientos nativos

| Movimiento | Dónde |
|---|---|
| La gráfica de barras de personas | 100 pacientes (cap. 0), variantes del BMI como cadenas de longitud AUC-PR (cap. 4), cinco modelos (cap. 7) |
| La ondulación (ripple) | el umbral que se desliza y el pulso que alcanza a los enfermos (cap. 3) |
| Soltar la mano | el BMI descartado, el test que no se toca, la fuga entre train y app (caps. 2, 4, 10) |
| La cadena | pipeline compartido datos → preproceso → modelo → API → base de datos → Streamlit (cap. 10); tablero → rama → PR → revisión → CI → merge (cap. 11) |
| Atravesar una forma | zambullirse en la captura de MLflow (cap. 8) |

## 6. Capítulos, guion y planos

Los tiempos son aproximados; se fijan con la voz real. Medido el 16/12 con la voz elegida (3 líneas del cap. 1:
35 palabras en 11,8 s): ≈ 3 palabras/s, no las 2,3 estimadas antes. A ese ritmo cada locución cabe en su hueco
(los más justos: cap. 5 ≈ 40 s de 45, cap. 6 ≈ 49 s de 60, cap. 4 ≈ 60 s de 95), así que la tabla no cambia.
Volver a comprobarlo cuando estén generadas todas las líneas.

| Cap. | Título | Inicio | Duración |
|---|---|---|---|
| 0 | Gancho | 0:00 | 0:30 |
| 1 | La métrica | 0:30 | 0:25 |
| 2 | Dividir sin hacer trampas | 0:55 | 0:35 |
| 3 | Pocos positivos y el umbral | 1:30 | 1:25 |
| 4 | El BMI que faltaba | 2:55 | 1:35 |
| 5 | EDA: qué variables pesan y tres decisiones más | 4:30 | 0:45 |
| 6 | Regularizar y ajustar la red | 5:15 | 1:00 |
| 7 | Qué modelo | 6:15 | 0:55 |
| 8 | MLflow, con la captura de pantalla | 7:10 | 0:45 |
| 9 | Elegir y mirar el test ⚠ | 7:55 | 0:45 |
| 10 | De modelo a app ⚠ | 8:40 | 0:30 |
| 11 | Cómo trabajamos ⚠ | 9:10 | 0:45 |
| 12 | Cierre | 9:55 | 0:15 |
| | **Total** | | **≈ 10:10** |

Si la voz real se pasa: recortes previstos, en este orden, hasta 9:30: (1) el cap. 7 pasa a mostrar solo las barras,
sin la tabla T16 más de 3 s; (2) el cap. 5 baja a dos viñetas; (3) el cap. 8 señala 3 elementos en lugar de 5.

### Cap. 0. Gancho (0:00–0:30)
*Plano general fijo, 100 personas en el suelo; 5 se vuelven acento; un guardián dice "no" a toda la fila.*
> "Cien pacientes. Cinco tuvieron un ictus. Un modelo que responde siempre 'no' acierta el noventa y cinco por ciento
> de las veces… y no detecta a ninguno de los cinco. Con ese problema empezamos, y esta es la historia de las
> decisiones que tomamos para resolverlo."

*(Plano: "5 se vuelven acento" = "5 aparecen en acento", sin verbo de futuro; el conjunto de datos dice quién tuvo un ictus, no quién lo tendrá.)*

### Cap. 1. La métrica (0:30–0:55)
*Dos pancartas: "exactitud 95 %" (gris, tachada, con "0 detectados" en acento) y "recall".*
> "Primera decisión: no usar el accuracy como titular. Nuestra métrica es el recall de la clase positiva: de los que
> tuvieron un ictus, ¿a cuántos detectamos? Con una condición: que la precision no se hunda."

### Cap. 2. Dividir sin hacer trampas (0:55–1:30)
*La fila se parte en tres grupos 60/20/20; el grupo "test" queda tras una línea, una mano lo suelta y no lo vuelve a coger.*
> "Segunda decisión: separar antes de mirar nada. Sesenta, veinte, veinte, stratified, seed cuarenta y dos. En validation
> quedan unos cincuenta ictus: cada paciente mueve el recall dos puntos, así que desconfiamos de diferencias
> pequeñas. El test se mira una vez, y el preprocessing se ajusta solo con train."

### Cap. 3. Pocos positivos y el umbral (1:30–2:55)
*Cuatro filas de 100 personas, una por opción; en cada una el umbral se desliza y el pulso alcanza a más o menos enfermos.
Al final, plano fijo de la fila elegida: 4 de 5 acentos dan un paso; unos veinte sanos también.*
> "Con un cinco por ciento de positivos, probamos cuatro cosas. Sin tratar nada: recall cero, el modelo nunca dice
> ictus. Con class weight: recall ochenta, precision catorce. Solo moviendo el umbral: setenta y ocho. Class weight más umbral elegido en validation: recall ochenta, precision
> quince coma seis. Nos quedamos con la combinación."
> "El coste: para detectar a cuatro de cada cinco, damos un false positive a unas veinte personas sanas por cada cuatro
> detectadas. El suelo de precision del quince por ciento es una decisión del equipo, no médica, y es sensible: subirlo
> unas centésimas baja el recall de ochenta a setenta y dos. Es una herramienta de apoyo, no un sustituto."

⚠ Si T38 (SMOTE) está cerrado, añadir la fila 5 con su resultado; si no, no mencionarlo.
*Aviso:* la fila de 100 personas del cap. 3 es ilustrativa (ver README del vídeo); el recuento exacto de "unas veinte" sale de
precisión ≈ 0,16 con recall 0,80 y debe recalcularse con los números finales.

### Cap. 4. El BMI que faltaba (2:55–4:30), el capítulo largo
*Plano medio: 201 personas con un "?" (tinta). Empuje a una; luego cuatro filas, una por prueba.*
> "Doscientos un pacientes no tenían BMI, el cuatro por ciento. Lo fácil era descartarlos. Pero miramos: su tasa de
> ictus es del diecinueve coma nueve por ciento, contra cuatro coma tres en el resto. Guardan cuarenta de los doscientos
> cuarenta y nueve ictus: descartarlos era perder el dieciséis por ciento de los casos."
> "Había que rellenar. Probamos cuatro formas, con cross-validation solo sobre train: mediana con indicador, KNN con
> indicador, KNN sin indicador, mediana sin indicador. En AUC-PR: mediana con indicador, cero coma doscientos seis;
> KNN con indicador, cero coma doscientos cinco; las dos sin indicador, cero coma ciento ochenta y uno."
> "El KNN no aporta nada sobre la mediana. El indicador sí: suma dos centésimas y media, y mejora en los cinco folds,
> aunque con margen pequeño. La regla estaba fijada antes de correr nada: la opción compleja solo gana si su
> mejora media supera la standard deviation. Ganó la mediana más la columna 'BMI missing'."
> "Una advertencia honesta: el BMI vacío probablemente dice más de cómo se recogió el dato que de la medicina."

*Visual:* las cuatro variantes son cadenas de personas cuya longitud es el AUC-PR (la gráfica de barras de personas);
la ganadora se une con la columna "indicador" como una mano extra. **La pantalla muestra los mismos valores que dice la
voz, con tres decimales (0,206 · 0,205 · 0,181 · 0,181).**
⚠ Mostrar solo lo medido: descartar filas se razona (se pierden 40 ictus), no se corrió como experimento.

### Cap. 5. EDA: qué variables pesan y tres decisiones más (4:30–5:15)
*Fotograma 1 (≈ 20 s): cuatro barras de personas ordenadas por relación con el ictus; rótulo pequeño "solo sobre train".
Fotograma 2 (≈ 25 s): tres viñetas rápidas, una persona cada una, ≤ 8 s por viñeta.*
> "Antes, qué variables se relacionan con el ictus. Lo miramos solo sobre train, para no filtrar nada al test. La
> edad, la primera: ciento cuarenta y dos de los ciento cuarenta y nueve ictus de train tienen cincuenta años o más.
> Después, la cardiopatía: diecisiete por ciento de ictus, frente a cuatro sin ella. La hipertensión: catorce frente a
> cuatro. Y la glucosa, más débil."
> "Tres decisiones más. La glucosa tiene two peaks: añadimos una marca desde ciento veintiséis, umbral clínico fijo.
> Un paciente con género 'Other': una fila no se aprende, lo apartamos y la app no se rompe si llega. Y el tabaco: un treinta por ciento de los pacientes figura como 'Unknown', es decir, no sabemos si fuman. Lo dejamos como una categoría más, porque no significa 'nunca fumó'."

Cifras comprobadas el 16/12 sobre `data/splits/train.csv` (3 065 pacientes, 149 ictus): ≥ 50 años 142/149;
cardiopatía 17,5 % vs 4,1 %; hipertensión 13,8 % vs 3,9 %; glucosa ≥ 126 10,1 % vs 3,7 %; orden por Spearman: edad 0,257,
cardiopatía 0,143, hipertensión 0,135, glucosa 0,066. (229/249 de `docs/DECISIONS.md` es el dataset completo: no
decirlo junto a "solo sobre train".) Este fotograma prepara la importancia de variables del cap. 9: ¿coinciden las del
modelo con las del EDA?
`Never_worked` (22 filas) sale de las viñetas por tiempo; sigue en el README.

### Cap. 6. Regularizar y ajustar la red (5:15–6:15)
*Tarjeta de decisión. Fotograma 1 (≈ 30 s): la red como dos columnas de personas (64 → 32) con un "apagón" aleatorio
(Dropout), y a su lado, en panel pálido, `reports/figures/keras_training_curves.png` (curvas de pérdida train/validación).
Fotograma 2 (≈ 30 s): el espacio de búsqueda como cinco perillas; 30 pruebas en fila: 17 de pie, 13 sentadas
(podadas); la mejor, a la altura de la red sin ajustar.*
> "La red tiene dos dense layers, sesenta y cuatro y treinta y dos, con Dropout, regularización L2 y early stopping, que restaura
> los mejores pesos. Las learning curves muestran el problema que queremos controlar: en train la AUC-PR sigue
> subiendo y en validation se aplana. Dropout y L2 dan la mejor validation, cero coma doscientos cuarenta y cuatro
> frente a cero coma doscientos quince sin ellos, pero no cierran el gap: sigue por encima de cinco puntos, y lo
> decimos."
> "Luego buscamos con Optuna: units, dropout, L2, tasa de aprendizaje y class weight. Treinta trials, diecisiete terminadas, trece pruned
> por la mediana. La mejor llegó a cero coma doscientos cuarenta y siete de AUC-PR; la red sin
> ajustar, cero coma doscientos cuarenta y cuatro, con el mismo recall. No hay ganancia más allá del ruido. Lo
> contamos así, y no ajustamos contra el test."

Comprobado el 16/12: `keras_training_curves.png` tiene una columna por run Keras (`keras-base`, `keras-class-weight`,
`keras-dropout-l2`); enseñar la primera y la última. Brecha de recall train-validación: 0,072 sin Dropout/L2 y 0,099 con
ellos, así que **no** se dice que la reducen (README T15 y MLflow).
Cifras: `docs/DECISIONS.md` §7 y README "Tuning the Keras network with Optuna" (mejor prueba n.º 3; recall 0,76 vs 0,76).
`03_optuna_run.png` ya existe y se reutiliza en el cap. 8.

### Cap. 7. Qué modelo (6:15–7:10)
*Cinco personas, una por run, cada una con una barra AUC-PR; cuatro con una alarma de brecha (tinta); solo la regresión
logística sin alarma. Tras las barras, la tabla T16 del README en un panel pálido, 3-4 s.*
> "Entrenamos cinco modelos con las mismas métricas: regresión logística, random forest y tres redes que cambian una
> sola cosa cada vez. El random forest hace overfitting: su recall es veinticuatro puntos mayor en train que en validation; nuestro
> límite es cinco. El class weight empeora la red; Dropout y L2 la mejoran."
> "Otro dato incómodo: el recall se mueve ocho o nueve puntos de un fold a otro. Con cincuenta ictus no declaramos
> un campeón por una décima."

### Cap. 8. MLflow, con la captura de pantalla (7:10–7:55)
*La captura real de MLflow **es el decorado**: ocupa toda la pantalla (velo de papel al 18 % para que entre en el estilo).
La persona de palitos entra por la izquierda y **camina por la página**, en la zona vacía bajo la tabla, sin tapar
ninguna cifra; se para bajo el elemento que nombra la voz y **lo señala con el brazo**; un corchete de tinta (nunca de
acento) lo rodea. Una frase de voz por elemento ("aquí veis…"), ≈ 8 s cada uno; un ligero acercamiento de cámara hacia
lo señalado (las capturas son 4K, se pueden ampliar sin perder nitidez). Entre capturas, corte en el primer tiempo del
compás: la persona sale por la derecha y vuelve a entrar en la página siguiente, como si navegara por la app.
No es una grabación de pantalla: todo son capturas fijas.*

| Plano | Captura | Lo que señala | Voz |
|---|---|---|---|
| 8a | `01_runs_list.png` | la lista de runs del experimento `ictus` | "Aquí veis todos nuestros runs, en el experimento ictus." |
| 8b | `01_runs_list.png` | las columnas `val_recall`, `val_precision`, `val_auc_pr`, `train_val_gap` (fotograma 8) | "Aquí, las mismas métricas, con los mismos nombres, en cada run." |
| 8c | `02_compare_metrics.png` | la comparación de los cinco runs | "Aquí comparamos los cinco modelos lado a lado." |
| 8d | `03_optuna_run.png` | el run padre de Optuna y sus hijos | "Y aquí, Optuna: treinta trials, cada uno es un run." |
| 8e | `04_optuna_artifacts.png` | `model_package` | "Cada run guarda su package: modelo, preprocessing y configuración. La app carga exactamente el artefacto que MLflow registró, no una copia reentrenada." |

Si falta tiempo, solo 8a, 8b y 8d.

⚠ El registro de modelos aparece **vacío**: la última frase de 8e ("La app carga exactamente…") solo se dice cuando T27 registre el modelo.

### Cap. 9. Elegir y mirar el test (7:55–8:40) ⚠
*Plano fijo: la regla escrita en un cartel; una mano abre el sobre "test" una sola vez. Después, tres paneles pálidos,
uno por pantalla: (a) matriz de confusión del test, con el formato de `reports/figures/baseline_confusion_matrix.png` y
`forest_confusion_matrix.png`; (b) tabla de métricas; (c) "qué variables pesan más".*
> "Regla escrita: el mejor recall en validación entre los modelos con precisión mínima del quince por ciento, y el
> AUC-PR como desempate. [⚠ modelo elegido: TBD (T21)]. Solo entonces abrimos el test, una vez."
> "Resultado: recall [⚠ TBD], precisión [⚠ TBD], F1 [⚠ TBD], AUC-ROC [⚠ TBD], y la brecha train-test [⚠ TBD], que si
> pasa de cinco puntos decimos en voz alta y explicamos, sin ajustarla. La matriz de confusión: [⚠ TBD (T23)]. Y las
> variables que más pesan: [⚠ TBD (T24)], ¿coinciden con las del EDA?"

⚠ Todas las cifras de este capítulo son TBD hasta T21/T23/T24. No se escribe ninguna a mano: se lee de `config.json`
y de los informes. Este capítulo lleva "visualización de resultados y métricas", que también se evalúa.

### Cap. 10. De modelo a app (8:40–9:10) ⚠
*La cadena: datos → preproceso → modelo → API → base de datos → Streamlit, con acento corriendo de punta a punta; una
mano se suelta (dos copias del preproceso) y se vuelve a unir (un solo camino). El último plano se queda fijo en el
nodo "Streamlit", sin grabación.*
> "Un solo camino de preproceso para entrenar y para servir, para evitar el sesgo entre entrenamiento y servicio. La
> API de FastAPI carga el modelo, guarda cada petición en PostgreSQL y todo corre en Docker. Y ahora, la aplicación,
> en directo."

**Demo en directo (fuera del vídeo, ≈ 3–4 min):** formulario → predecir → resultado → la fila en la base de datos; y, si
T33 está hecho, sobre la URL pública de Render. **Plan B** (no va en el vídeo): una grabación corta ya hecha, guardada
en local, por si falla la red durante la presentación. ⚠ Depende de T28 (hoy hay una página provisional).

### Cap. 11. Cómo trabajamos (9:10–9:55) ⚠
*La cadena de personas: tablero → rama → PR → revisión del otro → CI → merge, con 2-3 s de pantalla real por eslabón
(tablero Kanban, un PR con su revisión, el CI en verde). Cada una de las dos personas aparece en su parte.*
> "Cómo lo hicimos. Un tablero Kanban, una rama por tarea, un pull request hacia dev que revisa la otra persona, y los
> hallazgos de la revisión vuelven como incidencias. Commits convencionales y una especificación por tarea, con los
> tests primero."
> "Antes de fusionar, el CI ejecuta pytest y ruff, y es obligatorio. Docker Compose levanta cuatro servicios: Postgres,
> MLflow, la API y Streamlit, con las migraciones al arrancar. [⚠ Despliegue público en Render: TBD (T33)]."

⚠ Pantallas reales por capturar al final (tablero, un PR revisado, el CI en verde) y la frase de Render solo cuando T33
esté hecho (hasta entonces, hueco marcado). Opcional, buen punto honesto: la misma versión del bosque da un AUC-PR
de 0,216 en una máquina y 0,207 en el README (#123), por eso el contenedor Docker es el entorno de referencia; solo
si se confirma y hay tiempo.

### Cap. 12. Cierre (9:55–10:10)
*Plano fijo, sonido ambiente, un texto. La cadena cerrada, los cinco dentro.*
> "Esto clasifica a quién tuvo un ictus en este conjunto de datos. No demuestra quién lo tendrá."

## 7. Mapa de cues y sonido (resumen)

- 92 BPM, compás 4/4; los cortes entre capítulos caen en el primer tiempo de un compás.
- Cap. 0–2: tono de sala y kalimba suave por cada acento; silencio para el veredicto "0 detectados".
- Cap. 3: barrido de ruido filtrado izquierda → derecha por el pulso; glockenspiel por cada nodo; marimba para el recuento.
- Cap. 4–5: celesta escasa; un blip ascendente por cada "?" que aparece; palmada suave cuando la mediana más el indicador se unen.
- Cap. 6–7: pizzicato por cada run o prueba de Optuna; un golpe grave y suave por cada alarma de brecha.
- Cap. 8–10: vibráfono y cuerdas suaves; el tap de cada mano al unirse en la cadena.
- Cap. 11: el mismo tap por cada eslabón de la cadena de trabajo.
- Cap. 12: tono de sala y silencio antes del texto final.
- Voz: sintética, cálida, lenta; −14 LUFS, pico real ≤ −1 dB; la música baja bajo cada línea.
  Voz elegida (16/12): **`es-ES-XimenaNeural`** (edge-tts), velocidad `-5%`. Cómo generarla: `video/README.md`, "Voice".

## 8. Títulos y subtítulos

Alineado a la izquierda, margen de 124 px. Un titular o cifra por pantalla ("95 %", "0 detectados", "19,9 % vs 4,3 %",
"recall 0,80"), una línea que dice qué significa, una línea pequeña de fuente ("validación, 50 ictus"). Subtítulos
abajo a la izquierda con la barra de acento, una línea en español, por encima de y ≈ 920. Comas decimales en pantalla.
**La voz y la pantalla dicen la misma cifra** (regla añadida tras #143): se comprueba cada número del guion contra el rótulo.

## 9. Material real que hay que preparar (no es dibujo en código)

| Pieza | Cómo se consigue | Estado |
|---|---|---|
| Capturas de MLflow (cap. 8) | PNG 3840×2160, tema claro, sin el panel "MLflow Assistant", en `video/assets/mlflow/` | **Hechas el 16/12**. Rehacer si cambian los runs |
| Curvas de pérdida (cap. 6) | `reports/figures/keras_training_curves.png` | Existe; una columna por run Keras (comprobado 16/12) |
| Tabla T16 (cap. 7) | Captura o recreación de la tabla del README | Existe en el README |
| Matriz de confusión, métricas e importancia de variables del test (cap. 9) | Informes de T23/T24, con el formato de `reports/figures/*_confusion_matrix.png` | ⚠ Dependen de T21/T23/T24 |
| Figura del EDA (cap. 5) | De `notebooks/01_eda.ipynb` / `reports/eda.html` (solo train) | Cifras verificadas el 16/12 sobre train (cap. 5) |
| Pantallas de trabajo (cap. 11) | Tablero, un PR con su revisión, CI en verde | ⚠ Capturar al final |
| URL de Render (cap. 11 y demo) | Despliegue público | ⚠ Depende de T33 |
| Demo de Streamlit | **En directo, fuera del vídeo.** Plan B: grabación corta guardada en local | ⚠ Depende de T28 |

Capturas de MLflow hechas: `01_runs_list.png`, `02_compare_metrics.png`, `03_optuna_run.png`, `04_optuna_artifacts.png`.
Se pueden recortar y no se retocan las cifras.

**Desviación consciente del estilo:** el estilo es papel, tinta y figuras, sin capturas. Las capturas se enmarcan como
"un panel de tono papel pálido" (el estilo permite un panel relleno) y el resto del plano sigue siendo del estilo.

## 10. Estado de los fotogramas clave (`storyboard/`)

Los 9 fotogramas siguen la v2. En esta rama solo se corrige lo que es un **error** (#143): el subtítulo del fotograma 1.
Los demás (los capítulos nuevos 5, 6, 9 y 11) se dibujan en la producción; no hace falta rehacer la hoja para aprobar el guion.
