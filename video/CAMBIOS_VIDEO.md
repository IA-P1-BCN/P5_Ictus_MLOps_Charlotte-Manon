# Cambios a hacer en el vídeo (versión del 16/12, 14:24)

Para Charlotte, que hace la producción. Los tiempos (mm:ss) son los de esa versión (6:18). El texto de la voz ya está actualizado en `guion_voz.md`: esta lista dice qué cambiar en la imagen, en la voz y en los subtítulos.

Las frases marcadas **PROPUESTA** las he redactado yo; hay que validarlas.

## 1. Texto y voz

| # | Dónde | Cambio |
|---|---|---|
| 1 | Inicio, c0_3 (0:12; diapo «Las decisiones detrás del modelo») | Quitar «y esta es la historia de las decisiones que tomamos». Nueva frase: «Con ese problema empezamos, y estas son las decisiones que teníamos que tomar para resolverlo.» |
| 2 | c1_1 (0:18) | «no usar el accuracy como titular» no se entiende. **PROPUESTA:** «Primera decisión: elegir bien la métrica, porque el accuracy engaña.» |
| 3 | c4_4 a c4_6 (2:12 a 2:48) y la diapo «Cuatro formas de rellenar» | Cambiar «indicador» por «BMI missing flag», en la voz, en los subtítulos y en las etiquetas de las filas («mediana + BMI missing flag», «KNN sin BMI missing flag»…). c4_6 pasa a «El BMI missing flag sí: …». Etiquetas largas: comprobar que caben. |
| 4 | c5_6, género «Other» (3:42) | Reescribir como la del tabaco. **PROPUESTA:** «Y el género: un solo paciente figura como «Other». Con una sola fila el modelo no puede aprender nada de esa categoría, así que lo apartamos del entrenamiento, y la app sigue funcionando si llega un caso así.» En la diapo, añadir un subtítulo del tipo «con una fila no se puede aprender: lo apartamos». |
| 5 | Capítulos 6 y 7 | «red» pasa a «red neuronal» (c6_1, c6_6, c7_1 «3 redes neuronales», c7_3). Se queda «red» donde no hay ambigüedad solo si el texto de la diapo no cabe. |
| 6 | Pronunciación de «BMI» y «recall» | Hoy la voz española los lee mal. Probar una pronunciación inglesa: «BMI» como «bi-em-ai» y «recall» como «ri-cól». Si la voz `es-ES-XimenaNeural` no lo hace con SSML, escribirlo fonético solo en el texto que va a la voz (la pantalla y los subtítulos se quedan con «BMI» y «recall»). Escuchar el resultado antes de dar por bueno. |

## 2. Orden de las diapos (capítulo 4)

La diapo **«El BMI vacío probablemente habla del registro, no de la medicina»** (3:00, con el muñeco y el «?») va **antes** de «Cuatro formas de rellenar» (2:12). Orden nuevo:

1. «40 de los 249 ictus» (c4_3)
2. «El BMI vacío probablemente habla del registro…» (c4_9, movida aquí)
3. «Cuatro formas de rellenar» (c4_4 a c4_8)

En `guion_voz.md`, c4_9 ya está en su sitio nuevo. Revisar que la frase siguiente, «Había que rellenar…», siga enlazando bien con ella al oírla.

## 3. MLflow (capítulo 8, de 5:42 al final)

### 3.1 Captura nueva: vista de gráficos

- Archivo: `assets/mlflow/06_runs_charts_dark.png` (vista Runs en gráficos de barras: train_val_gap, val_auc_pr, val_auc_roc, val_f1, val_precision, val_recall).
- Está en modo oscuro y las otras capturas están en modo claro. **Volver a hacerla en modo claro** («day view») si se puede.
- Hay que comentarla en la voz. **PROPUESTA** (en `guion_voz.md`, tras c8_c): «Y aquí, en gráficos, cada métrica compara los 5 modelos de un vistazo.»

### 3.2 Quitar la captura de keras-optuna / model_package

- Es la última (6:12 a 6:18, pestaña «Artifacts» con `model_package`, c8_e). Se quita y la sustituye la captura de gráficos del punto 3.1 (decidido).
- La frase c8_e («Cada run guarda su package…») se borra (decidido). Así el capítulo 8 termina en Optuna (c8_d).

### 3.3 Cabezas en lugar del muñeco

En las escenas donde el muñeco aparece sobre las capturas de MLflow (c8_a a c8_e), sustituir **la cabeza del muñeco** por una foto de cabeza, **sin fondo y solo la cabeza**, una cabeza por escena.

- `assets/heads/head_1_gafas_arbol.png`
- `assets/heads/head_2_gafas_reno.png`

Con c8_e borrada y la captura de gráficos añadida, siguen siendo 5 escenas (c8_a, c8_b, c8_c, gráficos, c8_d) y 2 fotos. Reparto decidido: alternarlas (1, 2, 1, 2, 1). Las fotos están con fondo: recortarlas antes (es parte de la producción).

Estas fotos son de personas: no hay que subirlas a un sitio público sin su acuerdo.
