const SCENES = {}; let SIM = {};
// ===== Storyboard key frames: "Las decisiones detrás del modelo". t = frame number 1..9 (window.render(t)).
// Figures, paper, line weight and type come from the style engine above; nothing here is a mock-up.
const SUB = (s) => { g.fillStyle = C.sig; g.fillRect(124, 946, 4, 46); text(s, 146, 982, { size: 36, w: 400 }); };
const LAB = (s, x, y, o = {}) => text(s, x, y, { size: 22, w: 500, col: C.mute, track: 3, ...o });
const hv = (i) => ((i * 2654435761) >>> 0) / 4294967296;
// a standing person with a little individual variation (a crowd is a texture, never a copy-paste)
function stand(i, o = {}) { const p = rest(); p.lean = (hv(i + 3) - .5) * .05; p.hx = (hv(i + 9) - .5) * .012; p.la -= (hv(i + 5) - .5) * .1; p.ra += (hv(i + 7) - .5) * .1; return Object.assign(p, o); }
const ARMS_UP = { la: -2.25, lb: -.5, ra: 2.25, rb: .5 };
const patient = { col: C.sig, fill: C.sig };
const fig = (x, gy, S, i, extra = {}, pose = {}) => figure({ x, gy, S, ...extra }, stand(i, pose));

// Common: a row of small people (the bar chart of people). `acc` = set of accent indices, `up` = set of indices with raised arms.
function crowdRow(x0, step, gy, S, n, acc = [], up = [], seed = 0) {
  for (let i = 0; i < n; i++) fig(x0 + i * step, gy, S, i + seed, acc.includes(i) ? patient : {}, up.includes(i) ? ARMS_UP : {});
}

const FRAMES = {};

// 1 · Cap. 0 — hook: 100 patients, 5 in accent
FRAMES[1] = () => {
  LAB('HOSPITAL F5  ·  CLASIFICACIÓN DE ICTUS', 124, 132);
  text('Cien pacientes.', 116, 252, { size: 96, w: 600, track: -2 });
  const rows = [400, 560, 720, 880], acc = { 0: [7], 1: [19], 2: [3, 21], 3: [12] };
  rows.forEach((gy, r) => {
    g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(96, gy + 20); g.lineTo(1830, gy + 20); g.stroke(); g.restore();
    crowdRow(124, 68, gy, 112, 25, acc[r] || [], [], r * 25);
  });
  text('5 / 100', 1490, 252, { size: 96, w: 600, track: -2, col: C.sig });
  SUB('Cien pacientes. Cinco tuvieron un ictus.');
};

// 2 · Cap. 1 — the metric: "always no" is 95 % right and catches nobody
FRAMES[2] = () => {
  LAB('PRIMERA DECISIÓN  ·  LA MÉTRICA', 124, 132);
  text('95 %', 116, 300, { size: 150, w: 600, track: -4 });
  text('de acierto si siempre dices «no»', 124, 356, { size: 34, w: 400, col: C.mute });
  text('0 detectados', 116, 500, { size: 84, w: 600, track: -2 });
  text('recall = 0 %', 124, 552, { size: 34, w: 400, col: C.mute });
  // the guard says "no" to the line
  const gy = 880; g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(96, gy + 30); g.lineTo(1830, gy + 30); g.stroke(); g.restore();
  figure({ x: 1040, gy, S: 330 }, stand(1, { ra: 1.55, rb: .1, head: -.05, lean: -.03 }));   // arm out: "no"
  text('NO', 1130, gy - 250, { size: 64, w: 600, col: C.ink });
  crowdRow(1330, 90, gy, 170, 6, [4]);
  crowdRow(110, 90, gy, 170, 8, [], []);
  SUB('Un modelo que siempre dice «no» acierta el 95 %… y no detecta a ninguno.');
};

// 3 · Cap. 2 — split 60/20/20; the test group stays behind the line and is looked at once
FRAMES[3] = () => {
  LAB('SEGUNDA DECISIÓN  ·  DIVIDIR SIN HACER TRAMPAS', 124, 132);
  text('60 / 20 / 20', 116, 262, { size: 104, w: 600, track: -2 });
  text('estratificado, semilla 42', 124, 316, { size: 32, w: 400, col: C.mute });
  const gy = 700, S = 190, st = 82, x0 = 150;
  g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(96, gy + 30); g.lineTo(1830, gy + 30); g.stroke(); g.restore();
  for (let i = 0; i < 20; i++) {
    const test = i >= 16;
    fig(x0 + i * st + (i >= 12 ? 36 : 0) + (i >= 16 ? 36 : 0), gy, S, i, i === 5 ? patient : test ? { col: C.mute, fill: C.paper } : {});
  }
  const bx = (a, b, lab, sub, dash) => {
    const xa = x0 + a * st + (a >= 12 ? 36 : 0) + (a >= 16 ? 36 : 0) - 46, xb = x0 + b * st + (b >= 12 ? 36 : 0) + (b >= 16 ? 36 : 0) + 46;
    g.save(); g.strokeStyle = dash ? C.mute : C.tint; g.lineWidth = GUIDE; g.setLineDash(dash ? [14, 12] : []); g.strokeRect(xa, gy - 270, xb - xa, 340); g.restore();
    text(lab, xa + 6, gy + 120, { size: 34, w: 600 }); text(sub, xa + 6, gy + 160, { size: 24, w: 400, col: C.mute });
  };
  bx(0, 11, 'train 60 %', 'aquí se ajusta todo el preproceso');
  bx(12, 15, 'validación 20 %', '≈ 50 ictus');
  bx(16, 19, 'test 20 %', 'una sola vez', true);
  SUB('El test se mira una sola vez, al final.');
};

// 4 · Cap. 3 — imbalance: four ways of treating it, with the real validation numbers
FRAMES[4] = () => {
  LAB('TERCERA DECISIÓN  ·  POCOS POSITIVOS', 124, 132);
  text('Cuatro maneras de tratar el 5 %', 116, 232, { size: 72, w: 600, track: -1.5 });
  const rows = [
    ['sin tratar', 0, 'recall 0,00', 'precisión —'],
    ['pesos de clase', 6, 'recall 0,80', 'precisión 0,141'],
    ['solo umbral', 5, 'recall 0,78', 'precisión 0,152'],
    ['pesos + umbral', 5, 'recall 0,80', 'precisión 0,156'],
  ];
  rows.forEach(([name, fp, rec, prec], r) => {
    const gy = 410 + r * 135, S = 92, x0 = 600, st = 51;
    g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(560, gy + 14); g.lineTo(1650, gy + 14); g.stroke(); g.restore();
    text(name, 124, gy - 14, { size: 32, w: r === 3 ? 600 : 500 });
    const up = []; if (r > 0) { up.push(17); for (let k = 0; k < fp; k++) up.push((k * 3 + 2) % 17); }
    crowdRow(x0, st, gy, S, 20, [17], up, r * 20);
    text(rec, 1690, gy - 24, { size: 28, w: 600, align: 'left' }); text(prec, 1690, gy + 10, { size: 22, w: 400, col: C.mute });
  });
  text('brazo en alto = «ictus» según el modelo   ·   ilustración sobre 20 pacientes   ·   validación, 50 ictus', 124, 935, { size: 22, w: 400, col: C.mute });
  SUB('Pesos de clase más un umbral elegido en validación.');
};

// 5 · Cap. 4 — the ripple of the threshold along the ground line
const RIP = { N: 10, s: 2, T0: 1.0, STEP: .15 };
FRAMES[5] = () => {
  const { N, s, T0, STEP } = RIP, tf = T0 + STEP * 2.6, xs = [...Array(N)].map((_, i) => 200 + i * 172), gy = 840, S = 300;
  if (!SIM.rip) SIM.rip = simulate(N, rowTarget(N, s, T0, STEP), -1.5, tf + .05);
  const P = SIM.rip.at(tf);
  LAB('CUARTA DECISIÓN  ·  EL UMBRAL', 124, 132);
  text('Detectamos a 4 de cada 5.', 116, 252, { size: 96, w: 600, track: -2 });
  text('…y damos falsa alarma a unas 20 personas sanas.', 124, 316, { size: 34, w: 400, col: C.mute });
  wire(xs, gy + 40, s, T0, STEP, tf, { ext: 120 });
  for (let i = 0; i < N; i++) figure({ x: xs[i], gy, S, col: i === s ? C.sig : C.ink, fill: i === s ? C.sig : C.paper }, P[i]);
  SUB('Es una herramienta de apoyo, no un sustituto de la decisión clínica.');
};

// 6 · Cap. 5 — missing BMI: four variants as chains of people (length = AUC-PR)
FRAMES[6] = () => {
  LAB('QUINTA DECISIÓN  ·  EL BMI QUE FALTABA', 124, 132);
  text('201 sin BMI', 116, 252, { size: 96, w: 600, track: -2 });
  text('19,9 % de ictus', 124, 330, { size: 52, w: 600, col: C.ink });
  text('frente a 4,3 % en el resto', 124, 376, { size: 30, w: 400, col: C.mute });
  // one patient with a gap above the head: the missing value
  const j = figure({ x: 330, gy: 900, S: 360 }, stand(2, { head: .04 }));
  text('?', j.Hd[0] - 22, j.Hd[1] - 90, { size: 96, w: 600 });
  const V = [['mediana + indicador', 21, '0,206', true], ['KNN + indicador', 21, '0,205'], ['KNN sin indicador', 18, '0,181'], ['mediana sin indicador', 18, '0,181']];
  LAB('AUC-PR, VALIDACIÓN CRUZADA EN TRAIN', 760, 212);
  V.forEach(([name, n, val, win], r) => {
    const gy = 430 + r * 135;
    text(name + (win ? '   ← elegida' : ''), 760, gy - 94, { size: 28, w: win ? 600 : 500, col: win ? C.ink : C.mute });
    g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(760, gy + 14); g.lineTo(1760, gy + 14); g.stroke(); g.restore();
    crowdRow(780, 40, gy, 80, n, [], [], r * 30);
    text(val, 780 + n * 40 + 20, gy - 10, { size: 40, w: 600 });
  });
  SUB('Descartarlas era perder 40 de los 249 ictus.');
};

// 7 · Cap. 7 — five models: people stand on bars (AUC-PR); the train–validation gap is flagged
FRAMES[7] = () => {
  LAB('SÉPTIMA DECISIÓN  ·  QUÉ MODELO', 124, 132);
  text('Cinco modelos, mismas métricas.', 116, 232, { size: 72, w: 600, track: -1.5 });
  const M = [['Keras dropout + L2', .244, '0,099', 1], ['Regresión logística', .232, '0,032', 0], ['Keras base', .215, '0,072', 1], ['Random forest', .207, '0,239', 1], ['Keras + class weight', .164, '0,533', 1]];
  const base = 800, cx = [250, 590, 930, 1270, 1610];
  g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(96, base); g.lineTo(1830, base); g.stroke(); g.restore();
  M.forEach(([name, v, gap, alarm], i) => {
    const h = (v - .10) * 2000;
    g.fillStyle = C.tint; g.fillRect(cx[i] - 80, base - h, 160, h);
    fig(cx[i], base - h, 180, i + 4);
    text(v.toFixed(3).replace('.', ','), cx[i], base - h / 2 + 12, { size: 40, w: 600, align: 'center' });
    text(name, cx[i], base + 38, { size: 25, w: 600, align: 'center' });
    text('brecha ' + gap + (alarm ? '  ⚠' : ''), cx[i], base + 70, { size: 23, w: 400, col: C.mute, align: 'center' });
  });
  text('AUC-PR en validación (barra)  ·  brecha train − validación en recall; el límite es 0,05', 124, 925, { size: 22, w: 400, col: C.mute });
  SUB('El bosque memoriza; Optuna no mejora más allá del ruido.');
};

// 8 · Cap. 8 — MLflow: the real screenshot IS the set (full frame); the narrator walks on it and points with his arm.
// Screenshot 3840x2160 drawn at 0.5 → 1920x1080 (screen = screenshot px / 2). He walks in the empty white below the table,
// so he never covers a number, and points up at the column the voice names.
let _ml = null; const ML = () => { if (!_ml) { _ml = new Image(); _ml.src = 'assets/mlflow/01_runs_list.png'; } return _ml; };
FRAMES[8] = () => {
  g.drawImage(ML(), 0, 0, W, H);
  g.fillStyle = C.paper; g.globalAlpha = .18; g.fillRect(0, 0, W, H); g.globalAlpha = 1;   // a little paper over the screen, so it sits in the style
  const gy = 880, fx = 1560, S = 360;
  g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(330, gy + 22); g.lineTo(1880, gy + 22); g.stroke(); g.restore();
  // where he came from: footsteps along his ground (mute, dashed), left to right
  g.save(); g.strokeStyle = C.mute; g.lineWidth = GUIDE; g.setLineDash([14, 14]); g.beginPath(); g.moveTo(520, gy + 22); g.lineTo(fx - 110, gy + 22); g.stroke(); g.restore();
  arrowHead(fx - 110, gy + 22, 0, 18, C.mute, GUIDE);
  // ink bracket round the four metric columns named by the voice (ink, never accent: accent only means "patient who had a stroke")
  g.save(); g.strokeStyle = C.ink; g.lineWidth = 5; g.lineJoin = 'round'; g.strokeRect(1332, 148, 376, 296); g.restore();
  figure({ x: fx, gy, S }, stand(6, { ra: 2.6, rb: .04, la: -.5, lb: .25, head: -.14, lean: -.03 }));   // arm up and right, at the bracket
  SUB('Aquí veis las mismas métricas, con los mismos nombres, en cada run.');
};

// 9 · Cap. 10 — the chain: one preprocessing path from the data to the app
FRAMES[9] = () => {
  LAB('DEL MODELO A LA APP', 124, 132);
  text('Un solo camino de preproceso.', 116, 232, { size: 84, w: 600, track: -2 });
  text('entrenar = servir', 124, 290, { size: 34, w: 400, col: C.mute });
  const N = 6, S = 340, gy = 700, sp = S * .67 * .98, x0 = 1090 - (N - 1) * sp / 2;
  const names = ['datos', 'preproceso', 'modelo', 'API', 'base de datos', 'Streamlit'];
  g.save(); g.strokeStyle = C.tint; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0 - 160, gy + 40); g.lineTo(x0 + (N - 1) * sp + 160, gy + 40); g.stroke(); g.restore();
  for (let i = 0; i < N; i++) {
    const p = stand(i, { la: i ? -Math.PI / 2 + .02 : -.56, lb: i ? .02 : .24, ra: i < N - 1 ? Math.PI / 2 - .02 : .56, rb: i < N - 1 ? -.02 : -.24, lean: 0, hx: 0 });
    figure({ x: x0 + i * sp, gy, S, ...(i === 0 ? patient : {}) }, p);
    text(names[i], x0 + i * sp, gy + 100, { size: 28, w: 600, align: 'center' });
  }
  text('El modelo que carga la API es el mismo artefacto que MLflow registró.', 124, 890, { size: 28, w: 400, col: C.mute });
  SUB('Un solo preproceso para entrenar y para servir.');
};

SCENES.sb = { dur: 9, draw(t) { FRAMES[Math.max(1, Math.min(9, Math.round(t)))](); } };
window.DUR = 9;
window.render = t => { paper(); SCENES.sb.draw(t); };
Promise.all([document.fonts.load(`600 40px ${EN}`), new Promise(r => { const i = ML(); i.complete ? r() : (i.onload = r); })]).then(() => { window.render(1); window.READY = true; });
