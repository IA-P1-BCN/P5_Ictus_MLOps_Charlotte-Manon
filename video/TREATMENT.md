# Tratamiento v2: "Las decisiones detrás del modelo" (clasificación de ictus, hospital F5)

Estilo: Stick-figure Explainer (`styles/stick-explainer`). Estado: **borrador para revisión; nada está construido ni renderizado.**
Idioma: **español** (voz y subtítulos, una sola línea de subtítulo, sin pila chino/inglés).
Duración objetivo: **≈ 9 min 30 s** de vídeo, para dejar ≈ 5 min a la demo en vivo y a las preguntas dentro de los 15 min.
Las cifras vienen de `README.md` y `docs/DECISIONS.md` a 16/12/2026. **Las marcadas ⚠ dependen de trabajo aún no cerrado.**

## 1. Cambio de enfoque respecto a la v1

La v1 contaba "el modelo que atrapa a los cinco". Ahora la película cuenta **qué decisiones tomamos y por qué**. Cada
capítulo repite la misma forma, la *tarjeta de decisión*: **problema → opciones que probamos → evidencia → decisión**.
El hilo que une todo sigue siendo la línea de 100 pacientes con 5 en acento: es la misma gente del capítulo 1 al 10.

## 2. Tres estructuras candidatas

**A. Un expediente, diez decisiones (tarjetas de decisión en orden cronológico).** Cada capítulo abre y cierra con
la misma fórmula visual (pregunta a la izquierda, veredicto a la derecha). Previsible, pero clara para un jurado que
evalúa "elección del modelo justificada". Riesgo: monotonía a los 9 min.

**B. Un viaje del dato.** Un paciente avanza por el pipeline (limpieza → split → modelo → app) y en cada estación se
bifurca el camino. Más cinematográfico, pero las comparaciones (4 variantes de BMI, 5 runs) quedan como decorado.

**C. Un juicio.** Cada decisión es un acusado que defiende su caso con pruebas; el veredicto cae en acento. Divertido,
pero el estilo no tiene caras ni objetos y el simbolismo sería forzado.

**Elegida: A con el recurso de B.** La tarjeta de decisión es lo que pide el jurado, y el hilo de B (los mismos 100
pacientes que cambian de sitio según cada decisión) evita la monotonía. Capítulos de 40 s a 2 min según su peso: el
BMI es el más largo.

## 3. Logline y arco

*Un modelo que siempre dice "no" acierta el 95 % y no sirve para nada; esta es la historia de las decisiones que
tomamos para que sirva, y de las pruebas que hicimos antes de tomarlas.*

- **Planteamiento (0:00–1:20):** 100 pacientes, 5 con ictus. "Siempre no" = 95 % y 0 detectados. Cambiamos la métrica.
- **Nudo (1:20–7:50):** split sin fugas, desequilibrio, BMI faltante, otros datos, modelos y MLflow.
- **Desenlace (7:50–9:30):** regla de selección, test mirado una vez, app, límites honestos.

**Acento (un solo significado): "paciente que tuvo un ictus / el que el modelo no debe perder".** Nunca se usa para
resaltar otra cosa. Para señalar elementos en las capturas de pantalla (MLflow, Streamlit) se usan corchetes y
subrayados **de tinta**, no de acento.

## 4. Referencia (benchmark)

- **Aprender:** la gramática del estilo (una idea por pantalla, el guion lleva la lógica, el pulso a lo largo del
  suelo); la idea de "la multitud es el gráfico" para el desequilibrio; capturas de pantalla enmarcadas como un panel
  papel pálido, con la persona de palitos apuntando, como en un tutorial hablado.
- **No tomar:** personajes, diseños, tipografías o música de ningún canal concreto (el estilo prohíbe nombrarlos).

## 5. Movimientos nativos

| Movimiento | Dónde |
|---|---|
| La gráfica de barras de personas | 100 pacientes (cap. 1), las 4 variantes del BMI como cadenas de longitud AUC-PR (cap. 5) |
| La ondulación (ripple) | el umbral que se desliza y el pulso que alcanza a los enfermos (cap. 4) |
| Soltar la mano | el BMI descartado, el test que no se toca, la fuga entre train y app (caps. 2, 5, 9) |
| La cadena | pipeline compartido: datos → preproceso → modelo → API → app (cap. 9) |
| Atravesar una forma | zambullirse en la captura de MLflow (cap. 8) |

## 6. Capítulos, guion y planos

Locución ≈ 2,3 palabras/s. Los tiempos son aproximados; se fijan con la voz real.

### Cap. 0. Gancho (0:00–0:40)
*Plano general fijo, 100 personas en el suelo; 5 se vuelven acento; un guardián dice "no" a toda la fila.*
> "Cien pacientes. Cinco tendrán un ictus. Un modelo que responde siempre 'no' acierta el noventa y cinco por ciento
> de las veces… y no detecta a ninguno de los cinco. Este es el problema con el que empezamos. Y esta es la historia
> de las decisiones que tomamos para resolverlo."

### Cap. 1. La métrica (0:40–1:20)
*Dos pancartas: "exactitud 95 %" (gris, tachada con el recuento "0 detectados" en acento) y "recall".*
> "Primera decisión: no usar la exactitud como titular. Nuestra métrica principal es el recall de la clase positiva:
> de los que tuvieron un ictus, ¿a cuántos detectamos? Con una condición: sin que la precisión se hunda."

### Cap. 2. Dividir sin hacer trampas (1:20–2:10)
*La fila se parte en tres grupos 60/20/20; el grupo "test" queda tras una línea, una mano lo suelta y no lo vuelve a coger.*
> "Segunda decisión: separar los datos antes de mirar nada. Sesenta, veinte, veinte, estratificado, semilla cuarenta
> y dos. En validación quedan unos cincuenta ictus: cada paciente mueve el recall dos puntos, así que desconfiamos de
> diferencias pequeñas. El test se mira una sola vez, al final. Y todo el preproceso se ajusta solo con train."

### Cap. 3. Pocos positivos: el desequilibrio (2:10–3:40)
*Cuatro filas de 100 personas, una por opción; en cada una el umbral se mueve y el pulso alcanza a más o menos enfermos.*
> "Con un cinco por ciento de positivos, probamos cuatro cosas. Sin tratar nada: recall cero, el modelo nunca dice
> ictus. Con pesos de clase: recall ochenta y precisión catorce. Solo moviendo el umbral: recall setenta y ocho.
> Pesos más umbral elegido en validación: recall ochenta, precisión quince coma seis. Nos quedamos con la combinación."
> "El umbral exige un suelo de precisión de quince por ciento, y esa cifra es una decisión del equipo, no médica.
> Es sensible: subir ese suelo unas centésimas ya baja el recall de ochenta a setenta y dos."

⚠ Si el T38 (SMOTE) está cerrado, añadir aquí la fila 5 con su resultado; si no, no mencionarlo.

### Cap. 4. El ripple del umbral (3:40–4:10)
*Plano fijo largo: el marcador de umbral se desliza, el pulso recorre la fila, 4 de 5 acentos dan un paso; unos 20 sanos también.*
> "Así se ve el coste: para detectar a cuatro de cada cinco, damos falsa alarma a unas veinte personas sanas por cada
> cuatro detectadas. Es una herramienta para apoyar una decisión, no para sustituirla."

### Cap. 5. El BMI que faltaba (4:10–6:10), el capítulo largo
*Plano medio: 201 personas con un "?" sobre la cabeza (tinta). Empuje a una; luego cuatro filas, una por prueba.*
> "Doscientos un pacientes no tenían BMI: el cuatro por ciento de los datos. Lo fácil era descartarlos. Pero miramos."
> "Su tasa de ictus es del diecinueve coma nueve por ciento, contra cuatro coma tres en el resto. Son mayores, con más
> hipertensión, y las otras variables adivinan quién tiene el BMI vacío con un AUC de cero setenta. Esas doscientas una
> personas guardan cuarenta de los doscientos cuarenta y nueve ictus. Descartarlas era perder el dieciséis por ciento
> de los casos."
> "Había que rellenar el hueco. ¿Con qué? Probamos cuatro formas, con validación cruzada de cinco pliegues solo
> sobre train: mediana con indicador, KNN con indicador, KNN sin indicador, mediana sin indicador."
> "Resultado, medido en AUC-PR: mediana con indicador, cero veinte seis; KNN con indicador, lo mismo; sin indicador,
> cero dieciocho. El KNN no aporta nada sobre la mediana. El indicador sí: sube cero coma cero veinticinco, y mejora
> en los cinco pliegues, aunque con un margen pequeño."
> "Regla fijada antes de correr nada: la opción más compleja solo gana si su mejora media supera la desviación
> típica de las mejoras. La mediana más la columna 'bmi faltante' es la ganadora."
> "Una advertencia honesta: probablemente el BMI vacío dice más de cómo se recogió el dato que de la medicina. En la
> app, dejar el campo vacío puede subir el riesgo, y lo decimos en el README."

*Visual:* las cuatro variantes son cadenas de personas cuya longitud es el AUC-PR (la gráfica de barras de personas);
la ganadora se une con la columna "indicador" como una mano extra.
⚠ Mostrar solo lo medido: descartar filas se razona (se pierden 40 ictus), no se corrió como experimento.

### Cap. 6. Otras decisiones del EDA (6:10–6:50)
*Cuatro viñetas rápidas, una persona cada una, sin más de 8 s por viñeta.*
> "Cuatro decisiones más cortas. La glucosa tiene dos jorobas: no la recortamos, añadimos una marca de glucosa alta
> desde ciento veintiséis, un umbral clínico fijo. Un paciente con género 'Other': una sola fila no se puede
> aprender; lo apartamos y la app no se rompe si llega. 'Never worked': veintidós filas, ningún ictus, sin columna
> propia. Y el tabaco 'Unknown', un treinta por ciento, se queda como categoría: no es 'nunca fumó'."

### Cap. 7. Qué modelo (6:50–8:00)
*Cinco personas, una por run, cada una con una barra AUC-PR; cuatro con una alarma de brecha (tinta); solo la regresión logística sin alarma.*
> "Entrenamos cinco modelos con las mismas métricas. Regresión logística, bosque aleatorio, y tres redes en Keras
> que cambian una sola cosa cada vez."
> "El bosque memoriza: su recall es veinticuatro puntos mayor en train que en validación; nuestro límite es cinco.
> Hacerlo más simple cierra la brecha, pero solo porque aprende peor. Los pesos de clase empeoran la red. Dropout y
> L2 la mejoran. Ajustarla con Optuna, treinta pruebas, tampoco la mejora más allá del ruido: la meseta es la misma."
> "Hay otro dato incómodo: el recall se mueve entre ocho y nueve puntos de un pliegue a otro. Con cincuenta ictus
> no podemos declarar un campeón solo por una décima."

### Cap. 8. MLflow, con la captura de pantalla (8:00–9:00)
*Una captura real de nuestro MLflow (`localhost:5001`) entra como panel papel pálido; la persona de palitos camina
hasta él y señala con corchetes de tinta, mientras la voz comenta. Zambullida final en un run.*
Orden de los elementos que se señalan (≈ 8–10 s cada uno):
1. La lista de runs del experimento `ictus` (nombre, etiqueta `evaluation`).
2. Las columnas de métricas: **siempre los mismos nombres** (`val_recall`, `val_precision`, `val_auc_pr`, `train_val_gap`).
3. La vista de comparar: cinco runs lado a lado.
4. Un run de Optuna: el run padre y sus hijos (30 pruebas, 17 terminadas, 13 podadas).
5. Los artefactos de un run: el paquete del modelo (modelo + preproceso + configuración).
> "Todo esto está en MLflow. Cada run guarda las mismas métricas, con los mismos nombres, y su paquete: el modelo,
> el preproceso y la configuración. Lo importante: la app carga exactamente el artefacto que MLflow registró, no una
> copia reentrenada."

### Cap. 9. Elegir y mirar el test (9:00–9:30) ⚠
> "Regla escrita: el mejor recall en validación entre los modelos con precisión mínima de quince por ciento, y el
> AUC-PR como desempate. [⚠ modelo elegido: TBD (T21)]. Solo entonces abrimos el test, una vez: recall [⚠ TBD],
> precisión [⚠ TBD], brecha train-test [⚠ TBD]."

### Cap. 10. De modelo a app (9:30–11:00 en esta versión; se recorta si hace falta) ⚠
*La cadena: datos → preproceso → modelo → API → base de datos → Streamlit, con acento corriendo de punta a punta; una
mano se suelta (dos copias del preproceso) y se vuelve a unir (un solo camino). Después, un panel con la **grabación
real de Streamlit** (≈ 40 s): se rellena el formulario, se pulsa "predecir", aparece el resultado y la fila en la base
de datos.*
> "Un solo camino de preproceso para entrenar y para servir, para evitar el sesgo entre entrenamiento y servicio. La
> API de FastAPI carga el modelo registrado, guarda cada petición en PostgreSQL, y todo corre en Docker. Veamos la
> aplicación."

### Cap. 11. Cierre (≈ 30 s)
*Plano fijo, sonido ambiente, un texto. La cadena cerrada, los cinco dentro.*
> "Esto clasifica a quién tuvo un ictus en este conjunto de datos. No demuestra quién lo tendrá."

**Presupuesto de tiempo:** los capítulos suman ≈ 11 min con la app; hay que recortar ≈ 1 min o dejar la demo de Streamlit
en vivo en lugar de en vídeo (ver preguntas).

## 7. Mapa de cues y sonido (resumen)

- 92 BPM, compás 4/4; los cortes entre capítulos caen en el primer tiempo de un compás.
- Cap. 0–2: tono de sala y kalimba suave por cada acento; silencio para el veredicto "0 detectados".
- Cap. 3–4: barrido de ruido filtrado izquierda → derecha por el pulso; glockenspiel por cada nodo; marimba para el recuento.
- Cap. 5: celesta escasa; un blip ascendente por cada "?" que aparece; palmada suave cuando la mediana más el indicador se unen.
- Cap. 7: pizzicato por cada run; un golpe grave y suave por cada alarma de brecha.
- Cap. 8–10: vibráfono y cuerdas suaves; el tap de cada mano al unirse en la cadena.
- Cap. 11: tono de sala y silencio antes del texto final.
- Voz: cálida, curiosa, lenta; −14 LUFS, pico real ≤ −1 dB; la música baja bajo cada línea.

## 8. Títulos y subtítulos

Alineado a la izquierda, margen de 124 px. Un titular o cifra por pantalla ("95 %", "0 detectados", "19,9 % vs 4,3 %",
"recall 0,80"), una línea que dice qué significa, una línea pequeña de fuente ("validación, 50 ictus"). Subtítulos
abajo a la izquierda con la barra de acento, una línea en español, por encima de y ≈ 920. Comas decimales en pantalla.

## 9. Material real que hay que preparar (no es dibujo en código)

| Pieza | Cómo se consigue | Estado |
|---|---|---|
| Capturas de MLflow (cap. 8) | PNG 3840×2160, tema claro, sin el panel "MLflow Assistant", en `video/assets/mlflow/` | **Hechas el 16/12** (ver abajo). Rehacer si cambian los runs |
| Grabación de Streamlit (≈ 40 s) | Grabación de pantalla de la app real, enmarcada en el panel (decidido: va dentro del vídeo, aunque pase de 10 min) | ⚠ Depende de T28 (hoy hay una página provisional) |

Capturas de MLflow hechas: `01_runs_list.png` (lista con `val_recall`, `val_precision`, `val_auc_pr`, `train_val_gap`),
`02_compare_metrics.png` (comparación de los 5 runs; coincide con la tabla del README), `03_optuna_run.png` (run padre
con 30 hijos y sus parámetros), `04_optuna_artifacts.png` (`model_package` y `trials.csv`). Se pueden recortar
(la barra lateral de MLflow sobra) y no se retocan las cifras. ⚠ El registro de modelos de MLflow aparece **vacío**
("Registered models: None"): la frase del cap. 8 sobre "el modelo registrado" solo se dice cuando T27 lo registre.
| Gráficas del README (`reports/figures/`) | Se pueden mostrar como paneles en los caps. 3, 7 | Ya existen |

**Desviación consciente del estilo:** el estilo es papel, tinta y figuras, sin capturas. Las capturas se enmarcan como
"un panel de tono papel pálido" (el estilo permite un panel relleno) y el resto del plano sigue siendo del estilo.
