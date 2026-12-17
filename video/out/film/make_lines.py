"""Single source of the narration: writes voice/lines.json.
Each entry: id, text (sent to the voice, numbers as words), sub (subtitle segments, numbers as digits).
"""
import json, os

L = []
def line(i, text, *sub, asr=None):
    d = {'id': i, 'text': text, 'sub': list(sub) or [text]}
    if asr: d['asr'] = asr
    L.append(d)

# chapter 0
line('c0_i1', 'El hospital efe cinco ha recogido datos de salud de sus pacientes, y sabe cuáles han sufrido un ictus.',
     'El hospital F5 ha recogido datos de salud de sus pacientes,', 'y sabe cuáles han sufrido un ictus.')
line('c0_i2', 'Quiere un prototipo que, antes de la consulta con el médico, reciba los datos de un paciente y lo clasifique: ¿se parece a quienes han tenido un ictus?',
     'Quiere un prototipo que, antes de la consulta con el médico,', 'reciba los datos de un paciente y lo clasifique:', '¿se parece a quienes han tenido un ictus?')
line('c0_i3', 'Para construirlo tenemos un conjunto de datos público, de Káguel, con cinco mil ciento diez pacientes.',
     'Para construirlo tenemos un conjunto de datos público, de Kaggle,', 'con 5110 pacientes.')
line('c0_i4', 'De cada uno sabemos la edad, el género, la hipertensión, la cardiopatía, la glucosa, el índice de masa corporal, el tabaco, el trabajo, la residencia y si ha estado casado.',
     'De cada uno sabemos la edad, el género, la hipertensión, la cardiopatía,', 'la glucosa, el índice de masa corporal, el tabaco,', 'el trabajo, la residencia y si ha estado casado.')
line('c0_i5', 'No diagnostica, ni predice quién tendrá un ictus. Y para darlo por bueno, hay que medir bien su rendimiento.',
     'No diagnostica, ni predice quién tendrá un ictus.', 'Y para darlo por bueno, hay que medir bien su rendimiento.')
line('c0_1', 'Cien pacientes. Cinco tuvieron un ictus.', 'Cien pacientes. Cinco tuvieron un ictus.')
line('c0_2', "Un modelo que responde siempre 'no' acierta el noventa y cinco por ciento de las veces… y no detecta a ninguno de los cinco.",
     'Un modelo que responde siempre «no» acierta el 95 % de las veces…', 'y no detecta a ninguno de los cinco.')
line('c0_3', 'Con ese problema empezamos, y estas son las decisiones que teníamos que tomar para resolverlo.',
     'Con ese problema empezamos, y estas son las decisiones', 'que teníamos que tomar para resolverlo.')
# chapter 1 (validated by Charlotte)
line('c1_1', 'Primera decisión: elegir bien la métrica, porque el ákiurasi, engaña.', 'Primera decisión: elegir bien la métrica, porque el accuracy engaña.')
line('c1_2', 'Nuestra métrica es el ri-cól de la clase positiva: de los que tuvieron un ictus, ¿a cuántos detectamos?',
     'Nuestra métrica es el recall de la clase positiva: de los que tuvieron un ictus, ¿a cuántos detectamos?',
     asr='Nuestra métrica es el recal de la clase positiva: de los que tuvieron un ictus, ¿a cuántos detectamos?')
line('c1_3', 'Con una condición: que la prisíshon no se hunda.', 'Con una condición: que la precision no se hunda.')
# chapter 2
line('c2_1', 'Segunda decisión: separar antes de mirar nada.')
line('c2_2', 'Sesenta, veinte, veinte, estrátifaid, sid cuarenta y dos.', '60 / 20 / 20, stratified, seed 42.')
line('c2_3', 'En validéishon quedan unos cincuenta ictus: cada paciente mueve el ri-cól dos puntos, así que desconfiamos de diferencias pequeñas.',
     'En validation quedan unos 50 ictus: cada paciente mueve el recall 2 puntos,', 'así que desconfiamos de diferencias pequeñas.')
line('c2_4', 'El test se mira una vez, y el priprósesin se ajusta solo con train.', 'El test se mira una vez, y el preprocessing se ajusta solo con train.')
# chapter 3
line('c3_1', 'Con un cinco por ciento de positivos, probamos cuatro cosas.', 'Con un 5 % de positivos, probamos cuatro cosas.')
line('c3_2', 'Sin tratar nada: ri-cól cero, el modelo nunca dice ictus.', 'Sin tratar nada: recall 0, el modelo nunca dice «ictus».')
line('c3_3', 'Con clas uéit: ri-cól ochenta, prisíshon catorce.', 'Con class weight: recall 80 %, precision 14 %.')
line('c3_4', 'Solo moviendo el umbral: setenta y ocho.', 'Solo moviendo el umbral: 78 %.')
line('c3_5', 'Clas uéit más umbral elegido en validéishon: ri-cól ochenta, prisíshon quince coma seis. Nos quedamos con la combinación.',
     'Class weight más umbral elegido en validation: recall 80 %, precision 15,6 %.', 'Nos quedamos con la combinación.')
line('c3_6', 'El coste: para detectar a cuatro de cada cinco, damos un fols pósitiv a unas veinte personas sanas por cada cuatro detectadas.',
     'El coste: para detectar a 4 de cada 5, damos un false positive', 'a unas 20 personas sanas por cada 4 detectadas.')
line('c3_7', 'El suelo de prisíshon del quince por ciento es una decisión del equipo, no médica, y es sensible: subirlo unas centésimas baja el ri-cól de ochenta a setenta y dos.',
     'El suelo de precision del 15 % es una decisión del equipo, no médica,', 'y es sensible: subirlo unas centésimas baja el recall de 80 a 72.')
line('c3_8', 'Es una herramienta de apoyo, no un sustituto.')
# chapter 4
line('c4_1', 'Doscientos un pacientes no tenían bi-em-ai, el cuatro por ciento.', '201 pacientes no tenían BMI, el 4 %.')
line('c4_2', 'Lo fácil era descartarlos. Pero miramos: su tasa de ictus es del diecinueve coma nueve por ciento, contra cuatro coma tres en el resto.',
     'Lo fácil era descartarlos. Pero miramos:', 'su tasa de ictus es del 19,9 %, contra 4,3 % en el resto.')
line('c4_3', 'Guardan cuarenta de los doscientos cuarenta y nueve ictus: descartarlos era perder el dieciséis por ciento de los casos.',
     'Guardan 40 de los 249 ictus:', 'descartarlos era perder el 16 % de los casos.')
line('c4_9', 'Una advertencia honesta: el bi-em-ai vacío probablemente dice más de cómo se recogió el dato que de la medicina.',
     'Una advertencia honesta: el BMI vacío probablemente dice más', 'de cómo se recogió el dato que de la medicina.')
line('c4_4', 'Había que rellenar. Probamos cuatro formas, con cros validéishon solo sobre train: mediana con bi-em-ai míssing flag, ka ene ene con bi-em-ai míssing flag, ka ene ene sin bi-em-ai míssing flag, mediana sin bi-em-ai míssing flag.',
     'Había que rellenar. Probamos 4 formas, con cross-validation solo sobre train:', 'mediana con BMI missing flag, KNN con BMI missing flag,', 'KNN sin BMI missing flag, mediana sin BMI missing flag.')
line('c4_5', 'En a u ce pe erre: mediana con bi-em-ai míssing flag, cero coma doscientos seis; ka ene ene con bi-em-ai míssing flag, cero coma doscientos cinco; las dos sin bi-em-ai míssing flag, cero coma ciento ochenta y uno.',
     'En AUC-PR: mediana con BMI missing flag, 0,206;', 'KNN con BMI missing flag, 0,205;', 'las dos sin BMI missing flag, 0,181.')
line('c4_6', 'El ka ene ene no aporta nada sobre la mediana. El bi-em-ai míssing flag, sí: suma dos centésimas y media, y mejora en los cinco fouls, con margen pequeño.',
     'El KNN no aporta nada sobre la mediana. El BMI missing flag sí:', 'suma 2,5 centésimas y mejora en los 5 folds, con margen pequeño.')
line('c4_7', 'La regla estaba fijada antes de correr nada: la opción compleja solo gana si su mejora media supera la estándar diviéishon.',
     'La regla estaba fijada antes de correr nada: la opción compleja', 'solo gana si su mejora media supera la standard deviation.')
line('c4_8', 'Ganó la mediana más la columna bi-em-ai, mísin.', 'Ganó la mediana más la columna «BMI missing».')
# chapter 5
line('c5_1', 'Antes, qué variables se relacionan con el ictus. Lo miramos solo sobre train, para no filtrar nada al test.',
     'Antes, qué variables se relacionan con el ictus.', 'Lo miramos solo sobre train, para no filtrar nada al test.')
line('c5_2', 'La edad, la primera: ciento cuarenta y dos de los ciento cuarenta y nueve ictus de train tienen cincuenta años o más.',
     'La edad, la primera: 142 de los 149 ictus de train', 'tienen 50 años o más.')
line('c5_3', 'Después, la cardiopatía: diecisiete por ciento de ictus, frente a cuatro sin ella.', 'Después, la cardiopatía: 17 % de ictus, frente a 4 sin ella.')
line('c5_4', 'La hipertensión: catorce frente a cuatro. Y la glucosa, más débil.', 'La hipertensión: 14 frente a 4. Y la glucosa, más débil.')
line('c5_5', 'Tres decisiones más. La glucosa tiene tu píiks: añadimos una marca desde ciento veintiséis, umbral clínico fijo.',
     'Tres decisiones más. La glucosa tiene two peaks:', 'añadimos una marca desde 126, umbral clínico fijo.')
line('c5_6', "Y el género: un solo paciente figura como áder. Con una sola fila el modelo no puede aprender nada de esa categoría, así que lo apartamos del entrenamiento, y la app sigue funcionando si llega un caso así.",
     'Y el género: un solo paciente figura como «Other».', 'Con una sola fila el modelo no puede aprender nada de esa categoría,', 'así que lo apartamos del entrenamiento,', 'y la app sigue funcionando si llega un caso así.')
line('c5_7', 'Y el tabaco: un treinta por ciento de los pacientes figura como annóun, es decir, no sabemos si fuman. Lo dejamos como una categoría más, porque no significa nunca fumó.',
     'Y el tabaco: un 30 % de los pacientes figura como «Unknown»,', 'es decir, no sabemos si fuman. Lo dejamos como una categoría más,', 'porque no significa «nunca fumó».')
# chapter 6
line('c6_1', 'La red neuronal tiene dos dens léiers, sesenta y cuatro y treinta y dos, con Dropout, regularización ele dos y érli estópin, que restaura los mejores pesos.',
     'La red neuronal tiene dos dense layers, 64 y 32, con Dropout, regularización L2', 'y early stopping, que restaura los mejores pesos.')
line('c6_2', 'Las learning curves muestran el problema que queremos controlar: en train la a u ce pe erre sigue subiendo y en validéishon se aplana.',
     'Las learning curves muestran el problema que queremos controlar:', 'en train la AUC-PR sigue subiendo y en validation se aplana.')
line('c6_3', 'Dropout y ele dos dan la mejor validéishon, cero coma doscientos cuarenta y cuatro frente a cero coma doscientos quince sin ellos, pero no cierran el gap: sigue por encima de cinco puntos, y lo decimos.',
     'Dropout y L2 dan la mejor validation, 0,244 frente a 0,215 sin ellos,', 'pero no cierran el gap: sigue por encima de 5 puntos, y lo decimos.')
line('c6_4', 'Luego buscamos con Optuna: iúnits, dropout, ele dos, tasa de aprendizaje y clas uéit.',
     'Luego buscamos con Optuna: units, dropout, L2,', 'tasa de aprendizaje y class weight.')
line('c6_5', 'Treinta tráials, diecisiete terminadas, trece prund por la mediana.', '30 trials, 17 terminadas, 13 pruned por la mediana.')
line('c6_6', 'La mejor llegó a cero coma doscientos cuarenta y siete de a u ce pe erre; la red neuronal sin ajustar, cero coma doscientos cuarenta y cuatro, con el mismo ri-cól.',
     'La mejor llegó a 0,247 de AUC-PR; la red neuronal sin ajustar, 0,244,', 'con el mismo recall.')
line('c6_7', 'No hay ganancia más allá del ruido. Lo contamos así, y no ajustamos contra el test.')
# chapter 7
line('c7_1', 'Entrenamos cinco modelos con las mismas métricas: regresión logística, nuestro béislain, rándom fórest y tres redes neuronales que cambian una sola cosa cada vez.',
     'Entrenamos 5 modelos con las mismas métricas:', 'regresión logística, nuestro baseline,', 'random forest y 3 redes neuronales que cambian una sola cosa cada vez.')
line('c7_2', 'El rándom fórest hace ouverfítin: su ri-cól es veinticuatro puntos mayor en train que en validéishon; nuestro límite es cinco.',
     'El random forest hace overfitting: su recall es 24 puntos mayor en train', 'que en validation; nuestro límite es 5.')
line('c7_3', 'El clas uéit empeora la red neuronal; Dropout y ele dos la mejoran.', 'El class weight empeora la red neuronal; Dropout y L2 la mejoran.')
line('c7_4', 'Otro dato incómodo: el ri-cól se mueve ocho o nueve puntos de un fould a otro. Con cincuenta ictus no declaramos un campeón por una décima.',
     'Otro dato incómodo: el recall se mueve 8 o 9 puntos de un fold a otro.', 'Con 50 ictus no declaramos un campeón por una décima.')
# chapter 8 (c8_g is the charts shot; 8e was removed)
line('c8_a', 'Aquí veis todos nuestros rans, en el experimento ictus.', 'Aquí veis todos nuestros runs, en el experimento ictus.')
line('c8_b', 'Aquí, las mismas métricas, con los mismos nombres, en cada ran.', 'Aquí, las mismas métricas, con los mismos nombres, en cada run.')
line('c8_c', 'Aquí comparamos los cinco modelos lado a lado.', 'Aquí comparamos los 5 modelos lado a lado.')
line('c8_g', 'Y aquí, en gráficos, cada métrica compara los cinco modelos de un vistazo.', 'Y aquí, en gráficos, cada métrica compara los 5 modelos de un vistazo.')
line('c8_d', 'Y aquí, Optuna, treinta tráials, cada uno es un ran.', 'Y aquí, Optuna: 30 trials, cada uno es un run.')

# chapter 9 (figures: reports/final_test.md, README "Choosing the final model", reports/feature_importance.md on PR #160)
line('c9_1', 'Última decisión: con qué modelo nos quedamos. Para ganar, la prisíshon tiene que ser de al menos el quince por ciento; después, gana el mejor ri-cól; y como desempate, el a u ce pe erre.',
     'Última decisión: con qué modelo nos quedamos.', 'Para ganar, la precision tiene que ser de al menos el 15 %;', 'después, gana el mejor recall;', 'y como desempate, el AUC-PR.')
line('c9_2', 'Gana la regresión logística, con clas uéit y umbral cero coma cincuenta y cuatro: ri-cól ochenta por ciento en validéishon.',
     'Gana la regresión logística, con class weight y umbral 0,54:', 'recall 80 % en validation.')
line('c9_3', 'Solo entonces abrimos el test, una sola vez.')
line('c9_4', 'Resultado: ri-cól setenta y dos por ciento, prisíshon trece coma siete, efe uno cero coma doscientos treinta y uno, a u ce roc cero coma ochocientos ocho.',
     'Resultado: recall 72 %, precision 13,7 %,', 'F1 0,231, AUC-ROC 0,808.')
line('c9_5', 'La prisíshon queda por debajo de nuestro suelo del quince: unas seis de cada siete alertas son falsas.',
     'La precision queda por debajo de nuestro suelo del 15 %:', 'unas 6 de cada 7 alertas son falsas.')
line('c9_6', 'De los cincuenta ictus del test, detectamos treinta y seis y se nos escapan catorce. Y doscientas veintiséis personas sanas reciben una falsa alarma.',
     'De los 50 ictus del test, detectamos 36 y se nos escapan 14.', 'Y 226 personas sanas reciben una falsa alarma.')
line('c9_7', 'La brecha entre train y test es de once coma dos puntos, más de cinco, así que lo decimos en voz alta. Entre train y validéishon era de tres.',
     'La brecha entre train y test es de 11,2 puntos, más de 5, y lo decimos en voz alta.', 'Entre train y validation era de 3.')
line('c9_7b', '¿Por qué baja? Primero, son solo cincuenta ictus: cada paciente mueve el ri-cól dos puntos, y el intervalo, de cincuenta y ocho a ochenta y tres, todavía incluye el ochenta de validéishon. Segundo, elegimos el modelo y el umbral en validéishon, así que esas cifras eran algo optimistas. No tocamos ni el modelo ni el umbral.',
     '¿Por qué baja? Primero, son solo 50 ictus: cada paciente mueve el recall 2 puntos,', 'y el intervalo, de 58 a 83 %, todavía incluye el 80 de validation.', 'Segundo, elegimos el modelo y el umbral en validation, así que esas cifras eran algo optimistas.', 'No tocamos ni el modelo ni el umbral.')
line('c9_8', '¿Qué variables pesan más? La edad, de lejos. Después el bi-em-ai, sobre todo por si falta o no, y el tipo de trabajo, probablemente por la edad.',
     '¿Qué variables pesan más? La edad, de lejos.', 'Después el BMI, sobre todo por si falta o no,', 'y el tipo de trabajo, probablemente por la edad.')
line('c9_9', 'La hipertensión y la cardiopatía, que antes sí se relacionaban, aquí no aportan: la edad lleva gran parte de esa información, y con cincuenta ictus no concluimos que no importen.',
     'La hipertensión y la cardiopatía, que antes sí se relacionaban, aquí no aportan:', 'la edad lleva gran parte de esa información,', 'y con 50 ictus no concluimos que no importen.')
# chapter 10
line('c10_1', 'Del modelo a la app. Un solo camino de priprósesin para entrenar y para servir, para que la app nunca transforme los datos de otra manera.',
     'Del modelo a la app. Un solo camino de preprocessing para entrenar y para servir,', 'para que la app nunca transforme los datos de otra manera.')
line('c10_2', 'La a pe i, hecha con fast a pe i, carga el mismo modelo que registramos en eme ele flou, guarda cada predicción en Postgres, y todo corre en dóker.',
     'La API, hecha con FastAPI, carga el mismo modelo que registramos en MLflow,', 'guarda cada predicción en PostgreSQL, y todo corre en Docker.')
line('c10_3', 'Y ahora, veamos la aplicación en acción.')
# chapter 11 (placed right after the project intro)
line('c11_1', 'Antes de entrar en el problema, cómo trabajamos. Un tablero Kanban, una rama por tarea, y un pul ricuést hacia dev que revisa la otra persona.',
     'Antes de entrar en el problema, cómo trabajamos.', 'Un tablero Kanban, una rama por tarea,', 'y un pull request hacia dev que revisa la otra persona.')
line('c11_2', 'Los hallazgos de la revisión vuelven como incidencias. Cómits convencionales, una especificación por tarea, y los tests primero.',
     'Los hallazgos de la revisión vuelven como incidencias.', 'Commits convencionales, una especificación por tarea, y los tests primero.')
line('c11_3', 'Antes de fusionar, el ce i ejecuta páitest y raf, y es obligatorio.', 'Antes de fusionar, el CI ejecuta pytest y ruff, y es obligatorio.')
# chapter 13: the stacks
line('c13_1', 'Y con qué lo hicimos. Para los modelos, páizon con sái-kit lern, Kéras y Optuna.', 'Y con qué lo hicimos. Para los modelos,', 'Python con scikit-learn, Keras y Optuna.')
line('c13_2', 'Los experimentos, en eme ele flou.', 'Los experimentos, en MLflow.')
line('c13_3', 'Detrás, la a pe i de fast a pe i y una base de datos Postgres; delante, la aplicación en strímlit.',
     'Detrás, la API de FastAPI y una base de datos PostgreSQL;', 'delante, la aplicación en Streamlit.')
line('c13_4', 'Todo corre con dóker cómpous, y está desplegado en rénder.', 'Todo corre con Docker Compose, y está desplegado en Render.')
# chapter 12: conclusion (result in plain words, biggest problem, lesson, closing)
line('c12_1', 'En resumen: de cada cincuenta pacientes que tuvieron un ictus, el modelo detecta a treinta y seis. A cambio, unas seis de cada siete alertas son falsas.',
     'En resumen: de cada 50 pacientes que tuvieron un ictus,', 'el modelo detecta a 36.', 'A cambio, unas 6 de cada 7 alertas son falsas.')
line('c12_2', 'Nuestro mayor problema fue el bi-em-ai que faltaba. Pero era solo uno de los muchos problemas que encontramos, y todos venían de uno solo: un conjunto de datos muy desequilibrado, con pocas muestras y muy pocos casos positivos.',
     'Nuestro mayor problema fue el BMI que faltaba.', 'Pero era solo uno de los muchos problemas que encontramos,', 'y todos venían de uno solo: un conjunto de datos muy desequilibrado,', 'con pocas muestras y muy pocos casos positivos.')
line('c12_3', 'Lo que aprendimos: creímos haberlo resuelto con clas uéit, pero debimos arreglarlo desde el principio con datos sintéticos. O sea… haber hecho caso al consejo del profesor, para trabajar con una muestra más grande y más equilibrada.',
     'Lo que aprendimos: creímos haberlo resuelto con class weight,', 'pero debimos arreglarlo desde el principio con datos sintéticos.', 'O sea… haber hecho caso al consejo del profesor,', 'para trabajar con una muestra más grande y más equilibrada.')
line('c12_4', 'Gracias por vuestra atención. ¡Feliz Navidad!', 'Gracias por vuestra atención.', '¡Feliz Navidad!')

os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice'), exist_ok=True)
json.dump(L, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(L), 'lines')
