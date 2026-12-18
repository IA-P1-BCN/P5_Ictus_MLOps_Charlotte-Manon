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


---

# Versión del 17/12 (ronda 2 hecha) y últimos cambios para Charlotte

Las secciones 1 a 3 de arriba (16/12) ya están aplicadas en la película. **La ronda 2 también está hecha** en `out/film/` (`make_lines.py`, `film.js`): título «Las reglas para elegir el modelo», frases en orden, sin «2 pacientes de ventaja», muñeco ganador con confeti, explicación de la brecha train–test, «Cómo trabajamos» al principio con la captura real del Kanban, escena de las tecnologías, y la conclusión nueva (resultado en palabras simples, el BMI como síntoma del desequilibrio, la lección de los datos sintéticos). El cierre es ahora «Gracias por vuestra atención. ¡Feliz Navidad!»: ya no repite que no es un diagnóstico.

Lo que queda es la demo. El capítulo 10 termina con «Y ahora, veamos la aplicación en acción.»: **la demo va justo ahí, entre el capítulo 10 y la conclusión.**

## 8. La demo dentro del vídeo

Ya no se hace en directo: se graba, se monta en la película y la voz la comenta.

### 8.1 Cómo grabarla

- **Qué grabar:** la app pública, https://ictus-app-663i.onrender.com (Streamlit). Render duerme la app si nadie la usa: ábrela 1-2 minutos antes y comprueba que responde, para que la primera grabación no sea una pantalla de espera.
- **Formato:** pantalla completa 1920×1080, a 24 fps como la película. Navegador con zoom 125 % (se lee mejor al reducirlo), una sola pestaña, sin marcadores, sin extensiones, sin notificaciones. Modo claro, como las demás capturas.
- **Un vídeo por caso**, de 20 a 30 s cada uno, con 3 s de margen antes y después (para poder cortar). El ratón se mueve despacio y va a cada campo en el orden del formulario. No hace falta grabar el sonido.
- **Datos:** solo los casos inventados de abajo. Cada consulta se guarda en la base de datos pública, así que no uses datos de personas reales.
- **Qué debe verse:** los datos introducidos, el botón «Classify profile» y el resultado (clase, probabilidad y umbral), en pantalla el tiempo suficiente para leerlo.

### 8.2 Los dos casos

Los valores son una **PROPUESTA** y **no están probados con el modelo**: no pude ejecutarlo aquí (Windows bloquea scikit-learn). Pruébalos en la app antes de grabar. Si el resultado no es el esperado, cambia la edad o la glucosa hasta que lo sea, pero **no fuerces el resultado**: lo que se enseña es lo que el modelo responde de verdad. El umbral es 0,54.

| | Caso A · sin ictus | Caso B · con ictus |
|---|---|---|
| Género | Female | Male |
| Edad | 28 | 78 |
| Hipertensión | No | Sí |
| Cardiopatía | No | Sí |
| Casado/a | No | Sí |
| Trabajo | Private | Self-employed |
| Residencia | Urban | Rural |
| Glucosa | 88 | 205 |
| BMI | 23,5 | 33,0 |
| Tabaco | never smoked | formerly smoked |
| Resultado esperado | por debajo de 0,54: «sin ictus» | por encima de 0,54: «ictus» |

Si el caso B no sale como «ictus», prueba el ejemplo de la documentación de la API (mujer de 67 años, cardiopatía, glucosa 228,69, BMI 36,6, «formerly smoked»).

**Opcional (un tercer plano corto, recomendado):** el caso A con la casilla «BMI unknown» marcada: la app sigue funcionando. Enlaza con la historia del BMI del capítulo 4.

### 8.3 La voz comenta la demo

**PROPUESTA** de texto. Añadir las líneas en `make_lines.py` (ids `d_1`…, con `text` fonético y `sub` bien escrito, como las demás) y ajustar la duración a lo grabado. Las cifras de los casos A y B hay que confirmarlas con el resultado real.

| id | Cuándo | Voz |
|---|---|---|
| `d_1` | Pantalla de la app, antes de rellenar | «Esta es la aplicación, desplegada en Render. Rellenamos los datos de un paciente.» |
| `d_2` | Caso A | «Primer caso: una mujer de 28 años, sin hipertensión ni cardiopatía, con la glucosa normal y un BMI de 23,5. La probabilidad queda por debajo del umbral, y el modelo la clasifica como «sin ictus».» |
| `d_3` | Caso B | «Segundo caso: un hombre de 78 años, con hipertensión y cardiopatía y la glucosa alta. Aquí la probabilidad supera el umbral de 0,54, y el modelo lo clasifica como «ictus»: una alerta para que el médico lo mire.» |
| `d_4` | Plano opcional del BMI | «Y si no tenemos el BMI, marcamos «BMI unknown» y la aplicación sigue funcionando.» |
| `d_5` | Final de la demo | «Cada consulta queda guardada en la base de datos, con su predicción.» |

Tono: **sin triunfalismo**. Recuerda que 6 de cada 7 alertas son falsas: en el caso B no se celebra, se avisa. No repitas la frase de «no es un diagnóstico» (ya se dice en los capítulos 0 y 9).

### 8.4 Ritmo: el muñeco y el ratón

Una grabación de pantalla de 20 s sin nada más se hace larga. Ideas, a decidir al montar (el motor ya tiene las piezas, en `film.js`):

- **Marco como en las capturas de MLflow:** la grabación dentro de `panel(...)` (borde blanco), con el título del capítulo arriba («LA APLICACIÓN»), no a pantalla completa.
- **Seguir el ratón:** un anillo de acento (`C.sig`) alrededor del cursor, y un círculo que se expande al hacer clic. Así se ve adónde mirar.
- **Zoom al resultado:** al aparecer la clase y la probabilidad, acercar el plano (sin cortar el texto) unos 2 s, y volver.
- **El muñeco:** en la esquina inferior derecha, de pie como en el capítulo 9 (`mate`, `pointing(...)`), señalando el campo que se rellena. En el caso A asiente; en el caso B levanta la mano con calma (no el gesto de ganador de la regla del modelo). Aparece solo en esas pausas, no durante todo el plano.
- **Cortes:** si un caso dura más de 25 s, recorta los tiempos muertos (esperas del Streamlit) en lugar de acelerar el vídeo.
- **Sonido:** el mismo tap suave por cada campo rellenado (`type: 'land'` en `mix.py`) y una nota al mostrar el resultado; la música baja bajo la voz como en el resto.

### 8.5 Checklist

- [ ] Los dos casos probados en la app y los valores corregidos en 8.2 y 8.3.
- [ ] Grabaciones (A, B y, opcional, BMI) guardadas en `video/assets/demo/` (si pesan más de 20 MB cada una, recomprimir con `ffmpeg`, como en `CLAUDE.md`).
- [ ] Líneas `d_*` en `make_lines.py`; `python3 make_lines.py` y render.
- [ ] Escuchar las líneas nuevas: en esta versión **no** se pudo pasar el control de voz automático (falta `faster-whisper`); revisar a oído «sái-kit lern», «Kéras» y «páizon» del capítulo de tecnologías.
- [ ] El control de lectura (`render/film.readcheck.txt`) sin líneas `BAD`.
- [ ] Refrescar `film_share.mp4` (comando en `CLAUDE.md`).
