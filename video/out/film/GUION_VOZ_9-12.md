# Guion, capítulos 9 a 12 (texto de los subtítulos)


## Capítulo 9

- **c9_1** Última decisión: con qué modelo nos quedamos. La regla, escrita: el mejor recall en validation entre los modelos con precision mínima del 15 %, y el AUC-PR como desempate.
- **c9_2** Gana la regresión logística, con class weight y umbral 0,54: recall 80 % en validation, por solo 2 pacientes de ventaja.
- **c9_3** Solo entonces abrimos el test, una sola vez.
- **c9_4** Resultado: recall 72 %, precision 13,7 %, F1 0,231, AUC-ROC 0,808.
- **c9_5** La precision queda por debajo de nuestro suelo del 15 %: unas 6 de cada 7 alertas son falsas.
- **c9_6** De los 50 ictus del test, detectamos 36 y se nos escapan 14. Y 226 personas sanas reciben una falsa alarma.
- **c9_7** La brecha entre train y test es de 11,2 puntos, más de 5, y lo decimos en voz alta. Entre train y validation era de 3, y con 50 ictus el intervalo del recall va de 58 a 83 %. No tocamos ni el modelo ni el umbral.
- **c9_8** ¿Qué variables pesan más? La edad, de lejos. Después el BMI, sobre todo por si falta o no, y el tipo de trabajo, probablemente por la edad.
- **c9_9** La hipertensión y la cardiopatía, que antes sí se relacionaban, aquí no aportan: la edad lleva gran parte de esa información, y con 50 ictus no concluimos que no importen.

## Capítulo 10

- **c10_1** Del modelo a la app. Un solo camino de preprocessing para entrenar y para servir, para que la app nunca transforme los datos de otra manera.
- **c10_2** La API, hecha con FastAPI, carga el mismo modelo que registramos en MLflow, guarda cada predicción en PostgreSQL, y todo corre en Docker.
- **c10_3** La aplicación la veréis después, en directo.

## Capítulo 11

- **c11_1** Cómo trabajamos. Un tablero Kanban, una rama por tarea, y un pull request hacia dev que revisa la otra persona.
- **c11_2** Los hallazgos de la revisión vuelven como incidencias. Commits convencionales, una especificación por tarea, y los tests primero.
- **c11_3** Antes de fusionar, el CI ejecuta pytest y ruff, y es obligatorio.
- **c11_4** Docker Compose levanta 4 servicios: Postgres, MLflow, la API y Streamlit, con las migraciones al arrancar.
- **c11_5** Y la API y la aplicación están desplegadas en Render.

## Capítulo 12

- **c12_1** Esto clasifica a quién tuvo un ictus en este conjunto de datos. No demuestra quién lo tendrá.
