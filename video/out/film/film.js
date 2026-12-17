// "Las decisiones detrás del modelo": production film, chapter by chapter, on top of ../../storyboard/engine.part.js.
// ?ch=N renders chapter N alone (t = 0 at its start); no ch = the whole film (chapters 0–12).
// Times are seconds; the grid is 92 BPM, 4/4 (BAR = 2.6087 s); every chapter starts on a downbeat.
const BAR = 60 / 92 * 4;
const QS = new URLSearchParams(location.search);
const VOICE = window.VOICE_DUR || {};
const LINES = Object.fromEntries((window.LINES || []).map(l => [l.id, l]));            // injected by build.sh from voice/dur.json

// ---------- small helpers ----------
const hv = (i) => ((i * 2654435761) >>> 0) / 4294967296;
const LAB = (s, x, y, o = {}) => text(s, x, y, { size: 22, w: 500, col: C.mute, track: 3, ...o });
const patient = { col: C.sig, fill: C.sig };
const ei = x => { x = clamp(x); return x * x * x; };
const arr = (t, t0, d = .4) => { const u = ss(seg(t, t0, t0 + d)); return { a: u, dy: (1 - u) * 18 }; };   // type slides up while fading in
const out_ = (t, t1, d = .35) => 1 - ss(seg(t, t1, t1 + d));
function T(s, x, y, t, t0, o = {}, t1 = 1e9) {     // text that arrives at t0 and leaves at t1
  if (t < t0) return; const A = arr(t, t0, o.d || .4), a = A.a * out_(t, t1);
  text(s, x, y + A.dy * (o.big ? 1.6 : 1), { ...o, a });
}
function width(s, size, w) { g.save(); g.font = `${w} ${size}px ${EN}`; const m = g.measureText(s).width; g.restore(); return m; }
function groundLine(x0, x1, y, w = 5) { g.save(); g.strokeStyle = C.tint; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); g.restore(); }
// subtitles: bottom-left, accent bar at the margin, one Spanish line; not part of readcheck (the .srt is checked instead)
function subs(t, cues) {
  for (const c of cues) {
    if (t < c.t0 || t > c.t1) continue;
    const a = ss(seg(t, c.t0, c.t0 + .18)) * (1 - ss(seg(t, c.t1 - .18, c.t1)));
    const keep = TXT; TXT = null;
    g.save(); g.globalAlpha = a; g.fillStyle = C.paper; g.fillRect(118, 940, width(c.text, 36, 400) + 46, 58); g.fillStyle = C.sig; g.fillRect(124, 946, 4, 46); g.restore();
    text(c.text, 146, 982, { size: 36, w: 400, a });
    TXT = keep;
  }
}
// a crowd person: analytic breathing and sway with its own phase (crowds never move in unison except on a cue)
function crowdPose(i, t) {
  const p = rest(), ph = hv(i) * 6.28;
  p.hx += .006 * Math.sin(t * 1.2 + ph); p.lean += (hv(i + 3) - .5) * .05 + .012 * Math.sin(t * 1.0 + ph * 1.3);
  p.hy += .004 * (.5 + .5 * Math.sin(t * 2.0 + ph)); p.la -= (hv(i + 5) - .5) * .1 + .03 * Math.sin(t * 1.4 + ph); p.ra += (hv(i + 7) - .5) * .1 + .03 * Math.sin(t * 1.4 + ph + .7);
  return p;
}
// a hop on a cue: anticipation dip, lift with arms opening, damped landing
function hop(p, t, T0) {
  const u = t - T0; if (u < -.25 || u > 1.2) return p;
  const dip = bell(u, -.25, .02); p.hy += .03 * dip; p.la -= .08 * dip; p.ra += .08 * dip;
  const up = Math.sin(Math.PI * seg(u, 0, .32));
  if (u > 0 && u < .32) { p.lfy = p.rfy = .07 * up; p.hy -= .07 * up; }
  const open = bell(u, 0, .7); p.la -= .55 * open; p.ra += .55 * open; p.lb += .2 * open; p.rb -= .2 * open;
  const land = u > .32 ? Math.exp(-(u - .32) * 7) * Math.sin((u - .32) * 22) : 0; p.hy += .012 * land;
  return p;
}

// ---------- the crowd of 100 (chapters 0–1): 2 rows of 50, 5 patients who had a stroke ----------
const CROWD = { rows: [760, 905], x0: 140, step: 33.6, S: 104, acc: [[8, 29], [5, 21, 40]] };
function drawCrowd(t, hopAt = null, revealAt = -1) {
  let k = 0;
  CROWD.rows.forEach((gy, r) => {
    groundLine(96, 1830, gy + 6, 4);
    for (let i = 0; i < 50; i++) {
      const id = r * 50 + i, isP = CROWD.acc[r].includes(i), p = crowdPose(id, t);
      if (isP && hopAt) hop(p, t, hopAt + .12 * k);
      figure({ x: CROWD.x0 + i * CROWD.step, gy, S: CROWD.S, ...(isP && t >= revealAt ? patient : {}) }, p);
      if (isP) k++;
    }
  });
}

// ---------- Chapter 1 · La métrica ----------
// voice lines and their start times (chapter seconds); word times from voice/words.json
const CH1 = {
  dur: 7 * BAR,
  vo: [['c1_1', .75], ['c1_2', 2 * BAR + .2], ['c1_3', 11.95]],
  strike: .75 + (VOICE.c1_1 || 4) * .86,   // "engaña"
  verdict: .75 + (VOICE.c1_1 || 4) + .1,                    // "0 detectados", in the silence after line 1
  recall: 2 * BAR + .2 + 1.05,        // "recall"
  hops: 2 * BAR + .2 + 2.68,          // "de los que tuvieron un ictus"
  ask: 2 * BAR + .2 + 4.2,            // "¿a cuántos detectamos?"
  prec: 11.95 + 1.3,                  // "precisión"
  sink: 11.95 + 2.02,                 // "no se hunda"
};
CH1.subs = [
  { t0: .75, t1: .75 + (VOICE.c1_1 || 4) + .3, text: LINES.c1_1?.sub[0] || '' },
  { t0: CH1.vo[1][1], t1: CH1.vo[1][1] + 2.68, text: 'Nuestra métrica es el recall de la clase positiva:' },
  { t0: CH1.vo[1][1] + 2.68, t1: CH1.vo[1][1] + 6.2, text: 'de los que tuvieron un ictus, ¿a cuántos detectamos?' },
  { t0: 11.95, t1: 15.4, text: 'Con una condición: que la precision no se hunda.' },
];
CH1.ev = [
  ...CH1.vo.map(([id, t]) => ({ t, type: 'vo', id })),
  { t: .3, type: 'arrive' }, { t: CH1.strike, type: 'strike', d: .4 }, { t: CH1.verdict, type: 'verdict' },
  { t: CH1.recall - .1, type: 'arrive' }, { t: CH1.ask, type: 'arrive' }, { t: CH1.prec - .1, type: 'arrive' },
  ...[0, 1, 2, 3, 4].map(k => ({ t: CH1.hops + .12 * k, type: 'hop', k, pan: [-.75, -.08, -.8, -.4, .55][k] })),
  { t: CH1.sink + .42, type: 'land' },
];
function ch1(t) {
  const c = CH1;
  LAB('PRIMERA DECISIÓN  ·  LA MÉTRICA', 124, 132);
  // placard A: accuracy, struck out and greyed
  const grey = ss(seg(t, c.strike + .4, c.strike + .9)), colA = mix(C.ink, C.mute, grey);
  T('ACCURACY', 124, 222, t, .1, { size: 22, w: 500, col: C.mute, track: 3 });
  T('95 %', 112, 372, t, .3, { size: 150, w: 600, track: -4, col: colA, big: true });
  T('si el modelo dice siempre «no»', 124, 428, t, .55, { size: 34, w: 400, col: C.mute });
  const sw = width('95 %', 150, 600) - 8, sp = ss(seg(t, c.strike, c.strike + .35));
  if (sp > 0) { g.save(); g.strokeStyle = colA; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(110, 322); g.lineTo(110 + sw * sp, 316); g.stroke(); g.restore(); }
  T('0 detectados', 120, 530, t, c.verdict, { size: 72, w: 600, track: -2, col: C.sig, big: true });
  // placard B: recall, its question, then the precision floor
  T('NUESTRA MÉTRICA', 1000, 222, t, c.recall - .25, { size: 22, w: 500, col: C.mute, track: 3 });
  T('recall', 992, 360, t, c.recall, { size: 120, w: 600, track: -3, big: true });
  T('de los que tuvieron un ictus,', 1000, 418, t, c.hops, { size: 34, w: 400, col: C.mute });
  T('¿a cuántos detectamos?', 1000, 460, t, c.ask, { size: 34, w: 400, col: C.mute });
  if (t >= c.ask) {   // "? / 5": the 5 who had a stroke, in accent
    const A = arr(t, c.ask + .15, .45), x = 992 + width('recall', 120, 600) + 56;
    text('? /', x, 360 + A.dy * 1.6, { size: 120, w: 600, track: -3, a: A.a });
    text('5', x + width('? /', 120, 600) + 22, 360 + A.dy * 1.6, { size: 120, w: 600, col: C.sig, a: A.a });
  }
  if (t >= c.prec) {  // precision: a pale bar that sinks onto a dashed floor and stays there
    const A = arr(t, c.prec), fx = 1330, fy = 556, bw = 300, bh = 30;
    text('precision', 1000, 548 + A.dy, { size: 44, w: 600, a: A.a });
    g.save(); g.globalAlpha = A.a; g.strokeStyle = C.mute; g.lineWidth = GUIDE; g.setLineDash([12, 10]);
    g.beginPath(); g.moveTo(fx - 10, fy); g.lineTo(fx + bw + 10, fy); g.stroke(); g.restore();
    const u = t - c.sink, drop = u < 0 ? 0 : ei(u / .42);
    const bounce = u > .42 ? Math.exp(-(u - .42) * 9) * Math.sin((u - .42) * 26) * 7 : 0;
    const y = lerp(fy - 64, fy - bh - 3, drop) - bounce;
    g.save(); g.globalAlpha = A.a; g.fillStyle = mix(C.tint, C.mute, .45); g.fillRect(fx, y, bw, bh); g.restore();
    T('SUELO', fx - 10, fy + 34, t, c.prec + .25, { size: 20, w: 500, col: C.mute, track: 3 });
  }
  drawCrowd(t, c.hops);
  subs(t, c.subs);
}
// ---------- chapter helper: voice lines in order, subtitles from voice/lines.json ----------
// ids: line ids; gap: silence between lines; tail: hold after the last line. The chapter lasts a whole number of bars.
function chapter(ids, draw, { lead = .6, gap = .45, tail = 1.0, extra = () => [] } = {}) {
  const S = {}, E = {}; let t = lead;
  for (const id of ids) { S[id] = t; E[id] = t + (VOICE[id] || 3); t = E[id] + gap; }
  const c = { dur: Math.ceil((t - gap + tail) / BAR) * BAR, S, E };
  c.at = (id, word) => S[id] + (E[id] - S[id]) * Math.max(0, (LINES[id]?.text || '').indexOf(word)) / (LINES[id]?.text.length || 1);
  c.subs = ids.flatMap(id => {
    const segs = LINES[id]?.sub || [], total = segs.join('').length; let u = S[id];
    return segs.map(text => { const t0 = u; u += (E[id] - S[id]) * text.length / total; return { t0, t1: u + (u >= E[id] - .01 ? .3 : 0), text }; });
  });
  c.ev = [...ids.map(id => ({ t: S[id], type: 'vo', id })), ...extra(c)];
  c.draw = t => { draw(t, c); subs(t, c.subs); };
  return c;
}
const head = s => LAB(s, 124, 132);
const person = (x, gy, S, t, i, o = {}, up = 0) => {   // one crowd figure; up = 0..1 raises both arms
  const p = crowdPose(i, t);
  if (up > 0) for (const k in UP) p[k] = lerp(p[k], UP[k], up);
  figure({ x, gy, S, ...o }, p);
};
// team photo over the drawn head of figure f in pose p (presenters only, never the patient crowds)
function face(f, p, i = 0) {
  const hd = joints(f, p).Hd, im = IMG['head_' + (1 + i % 2)], h = 170 * f.S / 380, w = h * im.width / im.height;
  g.drawImage(im, hd[0] - w / 2, hd[1] - h * .6, w, h);
}
const mate = (f, p) => figure(f, p);
const rise = (t, t0, d = .35) => ss(seg(t, t0, t0 + d));
function vline(x, y0, y1, col = C.ink, lw = LW) { g.save(); g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); g.restore(); }
function box(x, y, w, h, { col = C.mute, lw = GUIDE, dash = null, fill = null, a = 1 } = {}) {
  if (a <= 0) return; g.save(); g.globalAlpha = a; if (fill) { g.fillStyle = fill; g.fillRect(x, y, w, h); }
  if (lw) { g.strokeStyle = col; g.lineWidth = lw; if (dash) g.setLineDash(dash); g.strokeRect(x, y, w, h); } g.restore();
}
const IMG = Object.fromEntries(['01_runs_list', '02_compare_metrics', '03_optuna_run', '06_runs_charts', 'head_1', 'head_2', 'keras_training_curves', 'gh_pr', 'gh_ci', 'gh_kanban', 'logo_f5', 'hospital']
  .map(n => { const i = new Image(); i.src = `assets/${n}.png`; return [n, i]; }));

// ---------- Chapter 0 · Gancho ----------
const FIELDS = ['edad', 'género', 'hipertensión', 'cardiopatía', 'glucosa', 'índice de masa', 'tabaco', 'trabajo', 'residencia', 'casado'];
function intro(t, c) {
  const S = c.S, logo = IMG.logo_f5, hosp = IMG.hospital, data = S.c0_i3;
  head('EL PROYECTO');
  g.drawImage(logo, 1530, 70, 300, 300 * logo.height / logo.width);
  if (t < data) {
    T('Hospital F5', 122, 290, t, .3, { size: 100, w: 600, track: -3, big: true }, S.c0_i2 - .4);
    T('datos de salud · quién ha tenido un ictus', 124, 370, t, 1.2, { size: 40, w: 400, col: C.mute }, S.c0_i2 - .4);
    T('Un prototipo que clasifica', 122, 290, t, S.c0_i2, { size: 72, w: 600, track: -2 });
    T('antes de la consulta con el médico', 124, 370, t, c.at('c0_i2', 'antes'), { size: 44, w: 500 });
    T('¿se parece a quienes han tenido un ictus?', 124, 450, t, c.at('c0_i2', 'reciba'), { size: 40, w: 400, col: C.mute });
    g.save(); g.globalAlpha = rise(t, .3, .6); g.drawImage(hosp, 1120, 330, 700, 700); g.restore();   // the picture has wide empty margins
    groundLine(96, 1830, 934, 4);
    const x = lerp(160, 1000, rise(t, c.at('c0_i2', 'reciba'), 1.6));
    figure({ x, gy: 928, S: 300 }, crowdPose(7, t));
  } else if (t < S.c0_i5) {
    T('5110 pacientes', 122, 300, t, c.at('c0_i3', 'con cinco'), { size: 110, w: 600, track: -3, big: true });
    T('conjunto de datos público · Kaggle', 124, 375, t, data + .3, { size: 40, w: 400, col: C.mute });
    const words = ['la edad', 'el género', 'la hipertensión', 'la cardiopatía', 'la glucosa', 'el índice', 'el tabaco', 'el trabajo', 'la residencia', 'si ha estado'];
    FIELDS.forEach((n, i) => {
      const x = 124 + (i % 5) * 340, y = 500 + Math.floor(i / 5) * 140, t0 = c.at('c0_i4', words[i]) - .3;
      box(x, y, 310, 100, { fill: C.tint, lw: 0, a: rise(t, t0) }); T(n, x + 155, y + 64, t, t0, { size: 36, w: 600, align: 'center' });
    });
  } else {
    T('No diagnostica.', 122, 380, t, S.c0_i5, { size: 90, w: 600, track: -3 });
    T('No predice quién tendrá un ictus.', 122, 490, t, c.at('c0_i5', 'ni predice'), { size: 90, w: 600, track: -3, col: C.mute });
    T('Para darlo por bueno: medir bien su rendimiento', 124, 640, t, c.at('c0_i5', 'Y para') - .5, { size: 44, w: 500 });
  }
}
const CH0 = chapter(['c0_i1', 'c0_i2', 'c0_i3', 'c0_i4', 'c0_i5'], (t, c) => intro(t, c),
  { tail: .6, extra: c => [{ t: .2, type: 'arrive' }, { t: c.S.c0_i2, type: 'arrive' }, { t: c.S.c0_i3, type: 'sweep' }] });
// chapter 14: the problem and the hook (was the second half of chapter 0; now comes after "how we work" and the stacks)
const CH14 = chapter(['c0_1', 'c0_2', 'c0_3'], (t, c) => {
  const five = c.at('c0_1', 'Cinco'), no = c.S.c0_2, zero = c.at('c0_2', 'y no detecta'), story = c.S.c0_3;
  head('EL PROBLEMA');
  T('Cien pacientes.', 120, 290, t, c.S.c0_1, { size: 110, w: 600, track: -3, big: true }, no - .4);
  T('5 tuvieron un ictus', 124, 372, t, five, { size: 48, w: 500, col: C.sig }, no - .4);
  T('95 %', 112, 320, t, c.at('c0_2', 'acierta'), { size: 150, w: 600, track: -4, big: true }, story - .4);
  T('de aciertos diciendo siempre «no»', 124, 380, t, c.at('c0_2', 'acierta') + .2, { size: 34, w: 400, col: C.mute }, story - .4);
  T('0 detectados', 120, 500, t, zero, { size: 72, w: 600, track: -2, col: C.sig, big: true }, story - .4);
  T('Las decisiones detrás', 120, 320, t, story, { size: 100, w: 600, track: -3, big: true });
  T('del modelo', 120, 430, t, story + .15, { size: 100, w: 600, track: -3, big: true });
  const ga = rise(t, no - .3) * out_(t, story - .3);
  if (ga > 0) {   // the guardian who says "no" to the whole line
    const p = rest(); p.ra = 1.55 + .05 * Math.sin(t * 2); p.rb = .1;
    g.save(); g.globalAlpha = ga; mate({ x: 1420, gy: 640, S: 330 }, p, 0); g.restore();
    T('NO', 1640, 420, t, no + .2, { size: 90, w: 600 }, story - .4);
  }
  drawCrowd(t, five, five);
}, { extra: c => [{ t: c.S.c0_1, type: 'arrive' }, ...[0, 1, 2, 3, 4].map(k => ({ t: c.at('c0_1', 'Cinco') + .12 * k, type: 'hop', k, pan: [-.75, -.08, -.8, -.4, .55][k] })),
  { t: c.at('c0_2', 'y no detecta'), type: 'verdict' }, { t: c.S.c0_3, type: 'arrive' }] });

// ---------- Chapter 2 · El split ----------
const SPLIT = [{ x: 190, cols: 10, name: 'train 60 %', from: 0, pat: [7, 31, 52] }, { x: 1040, cols: 4, name: 'validation 20 %', from: -120, pat: [6] }, { x: 1490, cols: 4, name: 'test 20 %', from: -240, pat: [13] }];
const CH2 = chapter(['c2_1', 'c2_2', 'c2_3', 'c2_4'], (t, c) => {
  const cut = c.S.c2_2, few = c.S.c2_3, test = c.S.c2_4, prep = c.at('c2_4', 'y el pripr');
  head('SEGUNDA DECISIÓN  ·  EL SPLIT');
  T('Separar antes de mirar nada.', 122, 215, t, .3, { size: 64, w: 600, track: -2 }, few - .3);
  T('≈ 50 ictus en validation', 122, 205, t, few, { size: 56, w: 600, track: -1 }, test - .3);
  T('cada paciente mueve el recall 2 puntos', 124, 252, t, c.at('c2_3', 'cada paciente'), { size: 34, w: 400, col: C.mute }, test - .3);
  T('El test se mira una vez.', 122, 215, t, test, { size: 64, w: 600, track: -2 });
  const u = rise(t, cut, .8), tm = rise(t, test + .5, .6);
  SPLIT.forEach((grp, j) => {
    const w = (grp.cols - 1) * 66, rows = 60 / 10 === 6 && j === 0 ? 6 : 5, dx = grp.from * (1 - u);
    box(grp.x - 46, 345, w + 92, 6 * 90 + 24, { a: u, dash: j === 2 ? [12, 10] : null });
    T(grp.name, grp.x - 46, 326, t, cut + .4 + .7 * j, { size: 32, w: 600 });
    for (let i = 0; i < grp.cols * rows; i++) {
      const col = i % grp.cols, row = Math.floor(i / grp.cols), isP = grp.pat.includes(i);
      person(grp.x + col * 66 + dx, 442 + row * (j === 0 ? 90 : 108), 88, t, j * 100 + i, isP ? patient : { col: j === 2 ? mix(C.ink, C.mute, tm) : C.ink });
    }
  });
  if (tm > 0) vline(1425, lerp(900, 345, tm), 909);       // the line in front of the test set
  T('el preprocessing se ajusta solo con train', 124, 270, t, prep, { size: 34, w: 400, col: C.mute });
}, { extra: c => [{ t: c.S.c2_2 + .2, type: 'arrive' }, { t: c.S.c2_2 + 1.1, type: 'hop', k: 0, pan: -.3 }, { t: c.S.c2_4 + .5, type: 'land' }] });

// ---------- Chapter 3 · Pocos positivos y el umbral ----------
const OPTS = [['sin tratar nada', 'recall 0,00 · precision —', 0, 0, 'c3_2'], ['class weight', 'recall 0,80 · precision 0,141', 4, 24, 'c3_3'],
  ['solo el umbral', 'recall 0,78 · precision 0,152', 4, 22, 'c3_4'], ['class weight + umbral', 'recall 0,80 · precision 0,156', 4, 22, 'c3_5']];
const isAcc3 = i => [3, 11, 20, 28, 36].indexOf(i);
const CH3 = chapter(['c3_1', 'c3_2', 'c3_3', 'c3_4', 'c3_5', 'c3_6', 'c3_7', 'c3_8'], (t, c) => {
  const cost = c.S.c3_6, floor = c.S.c3_7, tool = c.S.c3_8;
  head('TERCERA DECISIÓN  ·  POCOS POSITIVOS');
  if (t < cost) {
    OPTS.forEach(([name, val, hit, fp, id], r) => {
      const gy = 310 + r * 180, t0 = c.S[id], on = t >= t0;
      T(name, 124, gy - 62, t, .4 + .2 * r, { size: 36, w: 600 });
      T(val, 124, gy - 16, t, t0 + .5, { size: 30, w: 400, col: C.mute });
      groundLine(640, 1830, gy + 6, 4);
      let h = 0, f = 0;
      for (let i = 0; i < 40; i++) {
        const a = isAcc3(i); let flag = false;
        if (a >= 0) flag = h++ < hit; else flag = (i * 23) % 35 < fp && f++ < fp;
        person(665 + i * 29.5, gy, 96, t, r * 40 + i, a >= 0 ? patient : {}, on && flag ? rise(t, t0 + .15 + i * .025) : 0);
      }
      if (r === 3) box(104, gy - 116, 1750, 138, { col: C.ink, lw: 4, a: rise(t, c.at('c3_5', 'Nos quedamos')) });
    });
  } else {
    T('Detectamos a 4 de cada 5.', 122, 230, t, cost, { size: 64, w: 600, track: -2 }, floor - .3);
    T('≈ 20 false positives por cada 4 detectados', 124, 290, t, c.at('c3_6', 'damos un'), { size: 40, w: 400, col: C.mute }, floor - .3);
    T('Suelo de precision: 15 %', 122, 230, t, floor, { size: 64, w: 600, track: -2 }, tool - .3);
    T('decisión del equipo, no médica', 124, 290, t, c.at('c3_7', 'es una decisión'), { size: 40, w: 400, col: C.mute }, tool - .3);
    T('suelo un poco más alto: recall 0,80 → 0,72', 124, 355, t, c.at('c3_7', 'subirlo'), { size: 40, w: 600 }, tool - .3);
    T('Apoyo, no sustituto.', 122, 230, t, tool, { size: 64, w: 600, track: -2 });
    let h = 0, f = 0;
    for (let row = 0; row < 2; row++) {
      groundLine(96, 1830, 626 + row * 250, 4);
      for (let i = 0; i < 20; i++) {
        const id = row * 20 + i, a = isAcc3(id), det = a >= 0 && h++ < 4, fp = a < 0 && (id * 23) % 35 < 22 && f++ < 20;
        const step = det ? rise(t, cost + .4 + h * .12) : 0;
        person(160 + i * 84, 620 + row * 250 + 26 * step, 168 + 14 * step, t, id, a >= 0 ? patient : {}, det || fp ? rise(t, (det ? cost + .4 : c.at('c3_6', 'damos un')) + i * .03) : 0);
      }
    }
    LAB('VALIDATION  ·  REGRESIÓN LOGÍSTICA  ·  FILA ILUSTRATIVA', 1830, 132, { align: 'right' });
  }
}, { extra: c => [...OPTS.flatMap(([, , hit, , id]) => [{ t: c.S[id] + .15, type: 'sweep' }, ...Array.from({ length: hit }, (_, k) => ({ t: c.S[id] + .3 + k * .25, type: 'node', k }))]),
  { t: c.at('c3_5', 'Nos quedamos'), type: 'arrive' }, ...[0, 1, 2, 3].map(k => ({ t: c.S.c3_6 + .5 + k * .2, type: 'count', k })), { t: c.S.c3_7, type: 'arrive' }, { t: c.S.c3_8, type: 'arrive' }] });

// ---------- Chapter 4 · El BMI ----------
const VAR4 = [['mediana + BMI missing flag', '0,206', 21, 'mediana con indicador'], ['KNN + BMI missing flag', '0,205', 21, 'ka ene ene con'], ['KNN sin BMI missing flag', '0,181', 18, 'ka ene ene sin'], ['mediana sin BMI missing flag', '0,181', 18, 'mediana sin']];
const sick201 = i => (i * 73) % 201 < 40;
const CH4 = chapter(['c4_1', 'c4_2', 'c4_3', 'c4_9', 'c4_4', 'c4_5', 'c4_6', 'c4_7', 'c4_8'], (t, c) => {
  const look = c.at('c4_2', 'su tasa'), rest4 = c.at('c4_2', 'contra'), lose = c.S.c4_3, fill4 = c.S.c4_4, warn = c.S.c4_9;
  head('CUARTA DECISIÓN  ·  EL BMI');
  if (t < warn) {
    T('201 sin BMI', 118, 270, t, .5, { size: 110, w: 600, track: -3, big: true }, look - .3);
    T('el 4 % de los pacientes', 124, 330, t, c.at('c4_1', 'el cuatro'), { size: 40, w: 400, col: C.mute }, look - .3);
    T('¿Descartarlos?', 1100, 270, t, c.S.c4_2, { size: 64, w: 600, col: C.mute }, look - .3);
    T('19,9 %', 112, 300, t, look, { size: 150, w: 600, track: -4, col: C.sig, big: true }, lose - .3);
    T('de ictus entre los que no tienen BMI', 124, 355, t, look + .2, { size: 34, w: 400, col: C.mute }, lose - .3);
    T('4,3 %', 1100, 300, t, rest4, { size: 150, w: 600, track: -4, big: true }, lose - .3);
    T('en el resto', 1112, 355, t, rest4 + .2, { size: 34, w: 400, col: C.mute }, lose - .3);
    T('40 de los 249 ictus', 118, 270, t, lose, { size: 100, w: 600, track: -3, col: C.sig, big: true });
    T('descartarlos = perder el 16 % de los casos', 124, 340, t, c.at('c4_3', 'descartarlos'), { size: 40, w: 400, col: C.mute });
    T('?', 1760, 300, t, .9, { size: 150, w: 600, col: C.mute }, look - .3);
    let k = 0;
    for (let i = 0; i < 201; i++) {
      const row = Math.floor(i / 67), x = 110 + (i % 67) * 25.8, s = sick201(i), on = s && t >= look + .02 * k; if (s) k++;
      person(x, 580 + row * 135, 96, t, i, on ? patient : {});
    }
    for (let r = 0; r < 3; r++) groundLine(96, 1830, 586 + r * 135, 4);
  } else if (t >= fill4) {
    T('Cuatro formas de rellenar', 122, 215, t, fill4, { size: 56, w: 600, track: -1 }, c.S.c4_7 - .3);
    T('La regla, fijada antes: la opción compleja solo gana', 122, 195, t, c.S.c4_7, { size: 44, w: 600 });
    T('si su mejora media supera la standard deviation.', 122, 250, t, c.S.c4_7 + .2, { size: 44, w: 600 });
    LAB('AUC-PR MEDIA  ·  CROSS-VALIDATION  ·  SOLO TRAIN', 1830, 132, { align: 'right' });
    const win = rise(t, c.S.c4_8);
    VAR4.forEach(([name, val, n, word], r) => {
      const gy = 390 + r * 155, t0 = c.at('c4_4', word), col = r && t >= c.S.c4_8 ? C.mute : C.ink;
      if (t < t0) return;
      T(name, 124, gy - 34, t, t0, { size: 30, w: 600, col });
      for (let i = 0; i < n; i++) {
        const p = rest(); p.la = -1.57; p.lb = 0; p.ra = 1.57; p.rb = 0; p.hy += .004 * Math.sin(t * 2 + i);
        const a = rise(t, t0 + i * .04, .2); if (a <= 0) continue;
        g.save(); g.globalAlpha = a; figure({ x: 600 + i * 46, gy, S: 110, col }, p); g.restore();
      }
      T(val, 1660, gy - 30, t, c.at('c4_5', ['mediana con', 'ka ene ene con', 'las dos', 'las dos'][r]) + .6, { size: 54, w: 600, col });
    });
    T('+ 2,5 centésimas · mejora en los 5 folds, margen pequeño', 122, 922, t, c.at('c4_6', 'suma'), { size: 34, w: 400, col: C.mute }, c.S.c4_7 - .3);
    if (win > 0) { box(104, 285, 1730, 135, { col: C.ink, lw: 4, a: win }); T('mediana + «bmi_missing»', 1610, 456, t, c.S.c4_8 + .3, { size: 28, w: 500, align: 'right' }); }
  } else {
    T('El BMI vacío probablemente habla', 122, 300, t, warn, { size: 72, w: 600, track: -2 });
    T('del registro, no de la medicina.', 122, 390, t, warn + .2, { size: 72, w: 600, track: -2 });
    T('?', 1500, 520, t, warn + .6, { size: 150, w: 600, col: C.mute });
    groundLine(1300, 1700, 886, 4);
    const p = crowdPose(3, t), sh = rise(t, warn + 1.5); p.la = lerp(p.la, -1.2, sh); p.lb = lerp(p.lb, -1.1, sh); p.ra = lerp(p.ra, 1.2, sh); p.rb = lerp(p.rb, 1.1, sh); p.head += .12 * sh;
    mate({ x: 1500, gy: 880, S: 330 }, p, 1);
  }
}, { extra: c => [...[0, 1, 2, 3, 4].map(k => ({ t: .5 + k * .35, type: 'blip', k })), { t: c.at('c4_2', 'su tasa'), type: 'hop', k: 2 }, { t: c.S.c4_3, type: 'arrive' },
  ...VAR4.map(([, , , w], k) => ({ t: c.at('c4_4', w), type: 'node', k })), { t: c.S.c4_8, type: 'clap' }, { t: c.S.c4_9, type: 'arrive' }] });

// ---------- Chapter 5 · Antes: qué se relaciona ----------
const REL = [['edad', '142 de 149 ictus: 50 años o más', 26, 'c5_2', ''], ['cardiopatía', '17 % de ictus, 4 % sin ella', 14, 'c5_3', ''],
  ['hipertensión', '14 % de ictus, 4 % sin ella', 13, 'c5_4', ''], ['glucosa', 'más débil', 7, 'c5_4', 'Y la glucosa']];
const CH5 = chapter(['c5_1', 'c5_2', 'c5_3', 'c5_4', 'c5_5', 'c5_6', 'c5_7'], (t, c) => {
  const d1 = c.S.c5_5, d2 = c.S.c5_6, d3 = c.S.c5_7;
  head('ANTES  ·  QUÉ SE RELACIONA CON EL ICTUS');
  LAB('SOLO SOBRE TRAIN', 1830, 132, { align: 'right' });
  if (t < d1) {
    T('¿Qué variables se relacionan con el ictus?', 122, 215, t, .3, { size: 52, w: 600, track: -1 });
    REL.forEach(([name, val, n, id, word], r) => {
      const gy = 395 + r * 155, t0 = word ? c.at(id, word) : c.S[id];
      T(name, 124, gy - 62, t, t0, { size: 40, w: 600 });
      T(val, 124, gy - 16, t, t0 + .2, { size: 28, w: 400, col: C.mute });
      for (let i = 0; i < n; i++) { const a = rise(t, t0 + i * .03, .2); if (a > 0) { g.save(); g.globalAlpha = a; person(640 + i * 44, gy, 112, t, r * 30 + i); g.restore(); } }
    });
    LAB('LARGO DE LA FILA = FUERZA DE LA RELACIÓN (SPEARMAN)', 1830, 915, { align: 'right' });
  } else if (t < d2) {
    T('Glucosa: two peaks.', 122, 250, t, d1, { size: 72, w: 600, track: -2 });
    T('marca desde 126, umbral clínico fijo', 124, 315, t, c.at('c5_5', 'añadimos'), { size: 40, w: 400, col: C.mute });
    const u = rise(t, d1 + .8, 1.4);
    g.save(); g.strokeStyle = C.ink; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath();
    for (let i = 0; i <= 200 * u; i++) { const x = i / 200, y = Math.exp(-(((x - .28) / .13) ** 2)) + .42 * Math.exp(-(((x - .76) / .09) ** 2)); g[i ? 'lineTo' : 'moveTo'](300 + x * 1000, 840 - y * 420); }
    g.stroke(); g.restore(); groundLine(300, 1300, 846);
    const a = rise(t, c.at('c5_5', 'ciento'));
    if (a > 0) { g.save(); g.globalAlpha = a; g.strokeStyle = C.mute; g.lineWidth = GUIDE; g.setLineDash([12, 10]); g.beginPath(); g.moveTo(920, 420); g.lineTo(920, 846); g.stroke(); g.restore(); text('126', 920, 895, { size: 34, w: 600, align: 'center', a }); }
    LAB('ESQUEMA', 300, 895);
    mate({ x: 1600, gy: 846, S: 330 }, crowdPose(5, t), 0);
  } else if (t < d3) {
    T('Género «Other»: 1 fila.', 122, 280, t, d2, { size: 72, w: 600, track: -2 });
    T('con una fila no se puede aprender: lo apartamos', 124, 345, t, c.at('c5_6', 'Con una sola'), { size: 40, w: 400, col: C.mute });
    T('la app sigue funcionando si llega', 124, 400, t, c.at('c5_6', 'y la app'), { size: 40, w: 400, col: C.mute });
    groundLine(96, 1830, 866, 4);
    for (let i = 0; i < 8; i++) person(220 + i * 130, 860, 250, t, i);
    person(1350 + 300 * rise(t, c.at('c5_6', 'lo apartamos'), .8), 860, 250, t, 9);
  } else {
    T('Tabaco «Unknown»: ≈ 30 %.', 122, 280, t, d3, { size: 72, w: 600, track: -2 });
    T('no sabemos si fuman · no es «nunca fumó»', 124, 345, t, c.at('c5_7', 'es decir'), { size: 40, w: 400, col: C.mute });
    groundLine(96, 1830, 866, 4);
    for (let i = 0; i < 10; i++) { const un = i >= 7; person(250 + i * 140 + (un ? 80 : 0), 860, 250, t, i, un ? { col: C.mute } : {}); if (un) T('?', 250 + i * 140 + 80, 590, t, d3 + .5, { size: 70, w: 600, col: C.mute, align: 'center' }); }
  }
}, { extra: c => [...REL.map(([, , , id, w], k) => ({ t: w ? c.at(id, w) : c.S[id], type: 'node', k })), { t: c.S.c5_5, type: 'arrive' }, { t: c.S.c5_6, type: 'arrive' }, { t: c.S.c5_7, type: 'blip', k: 1 }] });

// ---------- Chapter 6 · Regularizar y ajustar ----------
const PRUNED = new Set([...Array(30).keys()].sort((a, b) => hv(a + 40) - hv(b + 40)).slice(0, 13));
const CH6 = chapter(['c6_1', 'c6_2', 'c6_3', 'c6_4', 'c6_5', 'c6_6', 'c6_7'], (t, c) => {
  const curves = c.S.c6_2, best = c.S.c6_3, opt = c.S.c6_4, trials = c.S.c6_5, res = c.S.c6_6, none = c.S.c6_7;
  head('REGULARIZAR Y AJUSTAR');
  if (t < opt) {
    T('Dos dense layers: 64 y 32', 122, 215, t, .3, { size: 52, w: 600, track: -1 }, best - .3);
    T('Dropout · L2 · early stopping', 124, 265, t, c.at('c6_1', 'con Dropout'), { size: 32, w: 400, col: C.mute }, best - .3);
    T('0,244 con Dropout + L2 · 0,215 sin', 122, 215, t, best + .8, { size: 52, w: 600, track: -1 });
    T('AUC-PR en validation · el gap sigue > 5 puntos', 124, 265, t, c.at('c6_3', 'pero no'), { size: 32, w: 400, col: C.mute });
    const L = [...Array(8).keys()].map(i => [220, 400 + i * 72]), R = [...Array(4).keys()].map(i => [520, 475 + i * 130]);
    g.save(); g.strokeStyle = C.tint; g.lineWidth = GUIDE; for (const a of L) for (const b of R) { g.beginPath(); g.moveTo(a[0] + 20, a[1] - 28); g.lineTo(b[0] - 20, b[1] - 28); g.stroke(); } g.restore();
    const beat = Math.floor(t / (BAR / 4)), drop = c.at('c6_1', 'con Dropout');
    [...L, ...R].forEach(([x, y], i) => person(x, y, 70, t, i, { col: t > drop && hv(i + beat * 13) < .3 ? C.tint : C.ink }));
    LAB('64', 220, 892, { align: 'center' }); LAB('32', 520, 892, { align: 'center' });
    const a = rise(t, curves - .3);
    if (a > 0) {   // first and last column of reports/figures/keras_training_curves.png, on a pale panel
      const im = IMG.keras_training_curves, k = .66, y = 310;
      box(690, y - 14, 1150, 622, { fill: '#FFFFFF', lw: 0, a });
      g.save(); g.globalAlpha = a; g.drawImage(im, 0, 0, 680, 900, 720, y, 680 * k, 900 * k); g.drawImage(im, 1340, 0, 685, 900, 1370, y, 685 * k, 900 * k); g.restore();
    }
  } else if (t < res) {
    T('Búsqueda con Optuna', 122, 215, t, opt, { size: 56, w: 600, track: -1 }, trials - .3);
    T('30 trials · 17 terminadas · 13 pruned', 122, 215, t, trials, { size: 56, w: 600, track: -1 });
    ['units', 'dropout', 'L2', 'tasa de aprendizaje', 'class weight'].forEach((n, i) => {
      const x = 260 + i * 350, y = 400, t0 = c.at('c6_4', ['iúnits', 'dropout', 'ele dos', 'tasa', 'clas'][i]), ang = -2.2 + 4.4 * hv(i + 2) + Math.sin(t * 3 + i) * .9 * out_(t, t0 + 1, 1);
      g.save(); g.strokeStyle = C.ink; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.arc(x, y, 70, 0, 7); g.stroke(); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.sin(ang) * 52, y - Math.cos(ang) * 52); g.stroke(); g.restore();
      T(n, x, 515, t, t0, { size: 30, w: 500, align: 'center' });
    });
    groundLine(96, 1830, 846, 4);
    for (let i = 0; i < 30; i++) {
      const t0 = trials + i * .09, a = rise(t, t0, .2); if (a <= 0) continue;
      const down = PRUNED.has(i) ? rise(t, t0 + .5, .4) : 0, p = crowdPose(i, t);
      p.hy += .19 * down; p.head += .25 * down; p.lfx -= .06 * down; p.rfx += .06 * down;
      g.save(); g.globalAlpha = a; figure({ x: 140 + i * 56.5, gy: 840, S: 190, col: down > .5 ? C.mute : C.ink }, p); g.restore();
    }
  } else {
    T('Sin ganancia más allá del ruido.', 122, 230, t, none, { size: 64, w: 600, track: -2 });
    T('no se ajusta contra el test', 124, 290, t, c.at('c6_7', 'y no ajustamos'), { size: 36, w: 400, col: C.mute });
    groundLine(400, 1500, 866, 4);
    [['mejor prueba', '0,247', 640, 'La mejor'], ['sin ajustar', '0,244', 1260, 'la red neuronal sin']].forEach(([n, v, x, w], i) => {
      const t0 = c.at('c6_6', w); if (t < t0) return;
      person(x, 860, 330, t, i);
      T(v, x, 470, t, t0, { size: 100, w: 600, align: 'center' }); T(n, x, 525, t, t0 + .2, { size: 34, w: 400, col: C.mute, align: 'center' });
    });
    LAB('AUC-PR  ·  VALIDATION  ·  MISMO RECALL', 1830, 132, { align: 'right' });
  }
}, { extra: c => [{ t: .3, type: 'arrive' }, { t: c.S.c6_2 - .3, type: 'arrive' }, ...['iúnits', 'dropout', 'ele dos', 'tasa', 'clas'].map((w, k) => ({ t: c.at('c6_4', w), type: 'pizz', k })),
  ...Array.from({ length: 30 }, (_, k) => ({ t: c.S.c6_5 + k * .09, type: 'pizz', k })), { t: c.S.c6_6, type: 'arrive' }, { t: c.S.c6_7, type: 'land' }] });

// ---------- Chapter 7 · Qué modelo ----------
const MODELS = [['Keras', 'dropout + L2', '.244', '0,099', 1], ['Regresión', 'logística', '.232', '0,032', 0], ['Keras', 'base', '.215', '0,072', 1], ['Random', 'forest', '.207', '0,239', 1], ['Keras +', 'class weight', '.164', '0,533', 1]];
const TABLE = [['modelo', 'umbral', 'recall', 'precision', 'F1', 'AUC-ROC', 'AUC-PR', 'gap'],
  ['regresión logística', '0,54', '0,800', '0,156', '0,261', '0,850', '0,232', '0,032'], ['random forest', '0,59', '0,660', '0,158', '0,255', '0,836', '0,207', '0,239'],
  ['keras base', '0,07', '0,760', '0,150', '0,251', '0,851', '0,215', '0,072'], ['keras + class weight', '0,49', '0,460', '0,154', '0,231', '0,804', '0,164', '0,533'],
  ['keras dropout + L2', '0,07', '0,760', '0,160', '0,265', '0,848', '0,244', '0,099']];
const CH7 = chapter(['c7_1', 'c7_2', 'c7_3', 'c7_4'], (t, c) => {
  const rf = c.S.c7_2, nets = c.S.c7_3, cv = c.S.c7_4, table = c.E.c7_4 + .5;
  head('QUÉ MODELO');
  if (t < table) {
    T('Cinco modelos, las mismas métricas', 122, 215, t, .3, { size: 52, w: 600, track: -1 }, rf - .3);
    T('Random forest: overfitting, 24 puntos', 122, 215, t, rf, { size: 52, w: 600, track: -1 }, nets - .3);
    T('recall en train frente a validation · límite: 5', 124, 265, t, c.S.c7_2 + 1.2, { size: 32, w: 400, col: C.mute }, nets - .3);
    T('Class weight la empeora; Dropout + L2 la mejora.', 122, 215, t, nets, { size: 52, w: 600, track: -1 }, cv - .3);
    T('± 8–9 puntos de recall entre folds', 122, 215, t, cv, { size: 52, w: 600, track: -1 });
    T('con 50 ictus, no hay campeón por una décima', 124, 265, t, c.at('c7_4', 'Con cincuenta'), { size: 32, w: 400, col: C.mute });
    LAB('AUC-PR  ·  VALIDATION', 1830, 132, { align: 'right' });
    groundLine(96, 1830, 826, 4);
    MODELS.forEach(([n1, n2, v, gap, alarm], i) => {
      const x = 260 + i * 350, t0 = c.at('c7_1', 'regresión') + [.9, 0, 1.6, .5, 2.2][i], h = (v - .1) * 2000 * rise(t, t0, .7);
      const dim = (t >= rf && t < nets && i !== 3) || (t >= nets && t < cv && (i === 1 || i === 3)), col = dim ? C.mute : C.ink;
      person(x - 70, 820, 230, t, i, { col });
      T(n1, x, 865, t, t0, { size: 28, w: 600, align: 'center', col }); T(n2, x, 900, t, t0, { size: 28, w: 600, align: 'center', col });
      if (h > 1) { box(x, 820 - h, 70, h, { fill: mix(C.tint, C.mute, dim ? .1 : .6), lw: 0 }); text((+v).toFixed(3).replace('.', ','), x + 35, 800 - h, { size: 34, w: 600, col, align: 'center' }); }
      T((alarm ? '! ' : '') + 'gap ' + gap, x, 935, t, c.at('c7_2', 'El rándom') - 1.4 + .15 * i, { size: 24, w: alarm ? 600 : 400, col: alarm ? C.ink : C.mute, align: 'center' });
    });
  } else {
    box(140, 250, 1640, 560, { fill: '#FFFFFF', lw: 0 });
    TABLE.forEach((row, r) => row.forEach((v, k) => text(v, k ? 600 + (k - 1) * 170 : 180, 330 + r * 86, { size: 30, w: r ? 400 : 600, col: r ? C.ink : C.mute })));
    LAB('README  ·  TABLA DE MODELOS  ·  VALIDATION', 140, 860);
  }
}, { tail: 4.8, extra: c => [...[0, 1, 2, 3, 4].map(k => ({ t: c.at('c7_1', 'regresión') + k * .5, type: 'pizz', k })), ...[0, 1, 2, 3].map(k => ({ t: c.at('c7_2', 'El rándom') - 1.4 + .15 * k, type: 'alarm' })), { t: c.E.c7_4 + .5, type: 'arrive' }] });

// ---------- Chapter 8 · MLflow ----------
// Coordinates are screen pixels of the capture drawn full frame. ink bracket = [x, y, w, h]; fx = where the figure stops.
const SHOT = 3 * BAR;
const SHOTS = [
  { img: '01_runs_list', br: [315, 182, 190, 390], fx: 900, gy: 940 },
  { img: '01_runs_list', br: [1330, 122, 392, 318], fx: 1800, gy: 920 },
  { img: '02_compare_metrics', br: [329, 177, 1490, 54], fx: 1765, gy: 900, fit: true, dy: -98 },
  { img: '06_runs_charts', br: [546, 216, 1330, 740], fx: 370, gy: 960 },
  { img: '03_optuna_run', br: [1422, 338, 425, 92], fx: 1150, gy: 890 },
];
function walkPose(t, k) {   // k = 1 walking, 0 standing
  const p = rest(), w = t * 9;
  p.lfx = -.09 * GEO.stance + .12 * Math.sin(w) * k; p.rfx = .12 * Math.sin(w + Math.PI) * k;
  p.lfy = .05 * Math.max(0, Math.cos(w)) * k; p.rfy = .05 * Math.max(0, Math.cos(w + Math.PI)) * k;
  p.la = lerp(p.la, -.2 + .4 * Math.sin(w + Math.PI), k); p.ra = lerp(p.ra, .2 + .4 * Math.sin(w), k); p.hy += .008 * Math.abs(Math.sin(w)) * k;
  return p;
}
function ch8(t) {
  const i = Math.min(4, Math.floor(t / SHOT)), s = SHOTS[i], u = t - i * SHOT, im = IMG[s.img];
  const zoom = 1 + .05 * rise(u, 1.6, SHOT - 2), tx = s.br[0] + s.br[2] / 2, ty = s.br[1] + s.br[3] / 2;
  g.save(); g.translate(tx, ty); g.scale(zoom, zoom); g.translate(-tx, -ty);
  if (s.fit) { g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, W, H); g.drawImage(im, 72, s.dy, 1776, 1080); } else g.drawImage(im, 0, 0, W, H);
  g.globalAlpha = .18; g.fillStyle = C.paper; g.fillRect(0, 0, W, H); g.globalAlpha = 1;
  const inU = ss(seg(u, 0, 1.4)), outU = ei(seg(u, SHOT - 1.1, SHOT)), x = lerp(-150, s.fx, inU) + (2100 - s.fx) * outU;
  const k = u < 1.4 ? 1 - ss(seg(u, 1.15, 1.4)) : outU > 0 ? 1 : 0, p = walkPose(t, k);
  const point = rise(u, 1.45) * out_(u, SHOT - 1.3, .25);
  if (tx < s.fx) { p.la = lerp(p.la, -2.35, point); p.lb = lerp(p.lb, -.04, point); p.lean -= .03 * point; }
  else { p.ra = lerp(p.ra, 2.35, point); p.rb = lerp(p.rb, .04, point); p.lean += .03 * point; }
  const f = { x, gy: s.gy, S: 380 }; figure(f, p);
  face(f, p, i);   // team photo over the drawn head
  const a = rise(u, 1.7) * out_(u, SHOT - 1.2, .2);
  if (a > 0) box(...s.br, { col: C.ink, lw: 6, a });
  g.restore();
}
const CH8 = (() => {
  const ids = ['c8_a', 'c8_b', 'c8_c', 'c8_g', 'c8_d'];
  const c = { dur: 5 * SHOT };
  c.subs = ids.map((id, i) => ({ t0: i * SHOT + 1.5, t1: i * SHOT + 1.8 + (VOICE[id] || 3), text: LINES[id]?.sub[0] || '' }));
  c.ev = ids.flatMap((id, i) => [{ t: i * SHOT + 1.5, type: 'vo', id }, { t: i * SHOT + 1.7, type: 'node', k: i }]);
  c.draw = t => { ch8(t); subs(t, c.subs); };
  return c;
})();

// ---------- Chapter 9 · Elegir y mirar el test ----------
const pointing = (t, i, left = false) => {   // a presenter with one arm up towards what is named
  const p = crowdPose(i, t);
  if (left) { p.la = -2.2; p.lb = -.05; } else { p.ra = 2.2; p.rb = .05; }
  return p;
};
function panel(im, sx, sy, sw, sh, x, y, w) { const h = w * sh / sw; box(x - 12, y - 12, w + 24, h + 24, { fill: '#FFFFFF', col: C.mute }); g.drawImage(IMG[im], sx, sy, sw, sh, x, y, w, h); }
function cheer(p, t, T0) {   // both arms up, two hops with a little wave
  const u = t - T0; p.la = -2.45 - .15 * Math.sin(u * 9); p.ra = 2.45 + .15 * Math.sin(u * 9 + 1); p.lb = -.05; p.rb = .05;
  for (const [a, b] of [[0, .4], [.55, .95]]) { const k = seg(u, a, b); if (k > 0 && k < 1) { const up = Math.sin(Math.PI * k); p.lfy = p.rfy = .09 * up; p.hy -= .09 * up; } }
  return p;
}
function confetti(t, T0, x0, y0) {   // deterministic paper bits that burst up and fall
  const u = t - T0; if (u < 0 || u > 2.6) return;
  const cols = [C.sig, C.ink, C.mute, C.soft];
  for (let i = 0; i < 80; i++) {
    const a = -Math.PI / 2 + (hv(i) - .5) * 1.6, v = 300 + hv(i + 50) * 380, x = x0 + Math.cos(a) * v * u + (hv(i + 9) - .5) * 40 * u, y = y0 + Math.sin(a) * v * u + 520 * u * u;
    g.save(); g.globalAlpha = 1 - ss(seg(u, 1.9, 2.6)); g.translate(x, y); g.rotate(hv(i + 20) * 6 + u * (3 + hv(i) * 5)); g.fillStyle = cols[i % 4]; g.fillRect(-9, -5, 18, 10); g.restore();
  }
}
const IMPORT = [['edad', .158], ['BMI', .047], ['tipo de trabajo', .025], ['glucosa', .003], ['estado civil', -.002], ['género', -.004], ['residencia', -.006], ['tabaco', -.009], ['cardiopatía', -.013], ['hipertensión', -.034]];
const CH9 = chapter(['c9_1', 'c9_2', 'c9_3', 'c9_4', 'c9_5', 'c9_6', 'c9_7', 'c9_7b', 'c9_8', 'c9_9'], (t, c) => {
  const open = c.S.c9_3, res = c.S.c9_4, mat = c.S.c9_6, gap = c.S.c9_7, imp = c.S.c9_8;
  head('ELEGIR Y MIRAR EL TEST');
  if (t < open) {
    T('Las reglas para elegir el modelo', 122, 230, t, .3, { size: 64, w: 600, track: -2 });
    ['1 · precision en validation ≥ 15 %', '2 · gana el mejor recall', '3 · desempate: AUC-PR'].forEach((s, i) =>
      T(s, 124, 340 + i * 80, t, c.at('c9_1', ['la prisíshon', 'después', 'desempate'][i]), { size: 44, w: 500 }));
    T('Regresión logística · umbral 0,54', 124, 660, t, c.S.c9_2, { size: 56, w: 600 });
    T('recall 0,80 en validation', 124, 725, t, c.at('c9_2', 'con clas'), { size: 36, w: 400, col: C.mute });
    groundLine(1250, 1800, 886, 4);
    const win = c.S.c9_2 + .35;                      // the winner: two jumps, arms up, confetti
    const p = pointing(t, 2, true);
    if (t < win - .2) { /* pointing at the rules */ } else cheer(p, t, win);
    confetti(t, win, 1500, 480);
    mate({ x: 1500, gy: 880, S: 420 }, p, 0);
  } else if (t < res) {
    T('El test, una sola vez.', 122, 230, t, open, { size: 72, w: 600, track: -2 });
    const u = rise(t, open + .6, .7), x = 640, y = 520, w = 620, h = 340;   // the envelope opens once
    g.save(); g.strokeStyle = C.ink; g.lineWidth = LW; g.lineJoin = 'round'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w / 2, lerp(y + 190, y - 150, u)); g.lineTo(x + w, y); g.stroke(); g.restore();   // flap, behind the letter
    box(x + 70, y - 190 * u, w - 140, 300, { fill: '#FFFFFF', col: C.ink, lw: GUIDE, a: u });
    if (u > .5) text('test', x + w / 2, y - 70 * u, { size: 90, w: 600, align: 'center', a: rise(t, open + 1.1) });
    box(x, y, w, h, { fill: C.tint, col: C.ink, lw: LW });
    groundLine(1350, 1800, 866, 4);
    mate({ x: 1520, gy: 860, S: 420 }, pointing(t, 3, true), 1);
  } else if (t < mat) {
    T('Test', 122, 230, t, res, { size: 72, w: 600, track: -2 });
    [['recall', '72 %', 'ri-cól'], ['precision', '13,7 %', 'prisíshon'], ['F1', '0,231', 'efe uno'], ['AUC-ROC', '0,808', 'a u ce roc']].forEach(([n, v, w], i) => {
      const x = 124 + i * 440, t0 = c.at('c9_4', w);
      T(v, x, 500, t, t0, { size: 100, w: 600, track: -3, big: true }); T(n, x, 565, t, t0 + .15, { size: 34, w: 400, col: C.mute });
    });
    T('≈ 6 de cada 7 alertas son falsas · suelo: 15 %', 124, 720, t, c.S.c9_5 + .5, { size: 44, w: 600 });
  } else if (t < gap) {
    T('50 ictus en el test', 122, 215, t, mat, { size: 64, w: 600, track: -2 });
    const got = c.at('c9_6', 'detectamos'), miss = c.at('c9_6', 'se nos'), fp = c.at('c9_6', 'Y doscientas');
    for (let i = 0; i < 50; i++) {
      const row = Math.floor(i / 25);
      person(130 + (i % 25) * 69, 450 + row * 170, 130, t, i, patient, i < 36 ? rise(t, got + i * .025) : 0);
    }
    groundLine(96, 1830, 456, 4); groundLine(96, 1830, 626, 4);
    T('36 detectados', 124, 720, t, got + .5, { size: 56, w: 600 }); T('14 escapan', 620, 720, t, miss, { size: 56, w: 600, col: C.sig });
    T('226 falsas alarmas', 124, 830, t, fp, { size: 56, w: 600 }); T('746 sanos bien descartados', 830, 830, t, fp + .6, { size: 40, w: 400, col: C.mute });
  } else if (t < imp) {
    T('Brecha train – test: 11,2 puntos (límite: 5)', 122, 215, t, gap, { size: 52, w: 600, track: -1 });
    T('no se ajusta nada después de ver el test', 124, 275, t, c.S.c9_7b + .2, { size: 36, w: 400, col: C.mute });
    LAB('RECALL', 124, 380);
    const BK = 900;
    [['train', .832, gap + .4], ['validation', .800, c.at('c9_7', 'Entre train')], ['test', .720, gap + 1]].forEach(([n, v, t0], i) => {
      const y = 430 + i * 150, w = v * BK * rise(t, t0, .7);
      T(n, 124, y + 52, t, t0, { size: 40, w: 600 });
      if (w > 1) { box(420, y, w, 80, { fill: mix(C.tint, C.mute, .5), lw: 0 }); text(v.toFixed(3).replace('.', ','), 440 + w, y + 55, { size: 40, w: 600 }); }
    });
    const ci = rise(t, c.at('c9_7b', 'el intervalo'));
    if (ci > 0) { g.save(); g.globalAlpha = ci; g.strokeStyle = C.ink; g.lineWidth = LW; g.beginPath();
      g.moveTo(420 + .58 * BK, 836); g.lineTo(420 + .83 * BK, 836); for (const v of [.58, .83]) { g.moveTo(420 + v * BK, 814); g.lineTo(420 + v * BK, 858); } g.stroke(); g.restore(); }
    T('intervalo 95 % en test: 0,58 – 0,83', 124, 850, t, c.at('c9_7b', 'el intervalo'), { size: 30, w: 400, col: C.mute });
    // why the test recall is lower: the two reasons, in the order they are said
    const why = [['① Solo 50 ictus en test:', '1 paciente = 2 puntos de recall', c.at('c9_7b', 'Primero')], ['② Elegimos modelo y umbral', 'en validation: cifras optimistas', c.at('c9_7b', 'Segundo')]];
    T('¿Por qué baja?', 1340, 400, t, c.S.c9_7b, { size: 44, w: 600, track: -1 });
    why.forEach(([a, b, t0], i) => { T(a, 1340, 480 + i * 130, t, t0, { size: 30, w: 600 }); T(b, 1340, 520 + i * 130, t, t0 + .15, { size: 30, w: 400, col: C.mute }); });
  } else {
    T('Qué variables pesan más', 122, 200, t, imp, { size: 56, w: 600, track: -1 });
    LAB('AUC-PR PERDIDO AL BARAJAR  ·  VALIDATION', 1830, 132, { align: 'right' });
    const zero = 640, k = 5200;
    vline(zero, 250, 900, C.mute, GUIDE);
    IMPORT.forEach(([n, v], i) => {
      const y = 262 + i * 64, t0 = i < 3 ? c.at('c9_8', ['La edad', 'el bi-em-ai', 'el tipo'][i]) : i > 7 ? c.S.c9_9 : imp + 1;
      const dim = t >= c.S.c9_9 && i < 8, col = dim ? C.mute : C.ink, w = v * k * rise(t, t0, .6);
      T(n, 124, y + 36, t, t0, { size: 32, w: 600, col });
      if (Math.abs(w) > 1) box(Math.min(zero, zero + w), y + 8, Math.abs(w), 40, { fill: mix(C.tint, C.mute, dim ? .2 : .6), lw: 0 });
      T(v.toFixed(3).replace('.', ',').replace('-', '−'), zero + Math.max(0, v * k) + 18, y + 40, t, t0 + .3, { size: 28, w: 500, col });
    });
    groundLine(1520, 1830, 906, 4);
    mate({ x: 1680, gy: 900, S: 360 }, pointing(t, 4, true), 0);
  }
}, { extra: c => [{ t: .3, type: 'arrive' }, { t: c.S.c9_2, type: 'arrive' }, { t: c.S.c9_3 + .6, type: 'sweep' }, ...[0, 1, 2, 3].map(k => ({ t: c.at('c9_4', ['ri-cól', 'prisíshon', 'efe uno', 'a u ce roc'][k]), type: 'node', k })),
  { t: c.at('c9_6', 'detectamos'), type: 'arrive' }, { t: c.S.c9_7, type: 'alarm' }, { t: c.S.c9_8, type: 'arrive' }] });

// ---------- Chapter 10 · De modelo a app ----------
const NODES = ['datos', 'preprocessing', 'modelo', 'API', 'base de datos', 'Streamlit'];
function holding(p, left, right) {   // arms straight out to hold the neighbours' hands
  p.la = left ? -Math.PI / 2 + .02 : -.56; p.lb = left ? .02 : .24; p.ra = right ? Math.PI / 2 - .02 : .56; p.rb = right ? -.02 : -.24; p.lean = 0; p.hx = 0; return p;
}
const CH10 = chapter(['c10_1', 'c10_2', 'c10_3'], (t, c) => {
  const two = c.at('c10_1', 'Un solo'), join = c.at('c10_1', 'para que'), N = 6, S = 330, gy = 700, sp = S * .657, x0 = 960 - 2.5 * sp;
  head('DEL MODELO A LA APP');
  T('Un solo camino de preprocessing.', 122, 225, t, .4, { size: 72, w: 600, track: -2 });
  T('entrenar = servir', 124, 285, t, join, { size: 34, w: 400, col: C.mute });
  groundLine(x0 - 160, x0 + 5 * sp + 160, gy + 40, 4);
  const apart = rise(t, two, .5) * (1 - rise(t, join, .6));   // a hand lets go: two copies of the preprocessing
  const run = c.S.c10_2;
  for (let i = 0; i < N; i++) {
    const x = x0 + i * sp + (i < 2 ? -34 : 34) * apart, p = holding(crowdPose(i, t), i > 0, i < N - 1);
    if (i === 1) p.rb -= .7 * apart;
    if (i === 2) p.lb += .7 * apart;
    mate({ x, gy, S }, p, i);
    const lit = t >= run && t < c.S.c10_3 ? Math.floor((t - run) / .8) % N === i : t >= c.S.c10_3 && i === N - 1;
    if (lit) box(x - 105, gy + 66, 210, 50, { col: C.ink, lw: 4 });
    text(NODES[i], x, gy + 102, { size: 28, w: 600, align: 'center' });
  }
  T('la API carga el mismo artefacto que MLflow registró', 960, 892, t, c.at('c10_2', 'carga'), { size: 32, w: 400, col: C.mute, align: 'center' });
}, { tail: 1.4, extra: c => [{ t: c.at('c10_1', 'Un solo'), type: 'alarm' }, { t: c.at('c10_1', 'para que') + .5, type: 'clap' }, ...[0, 1, 2, 3, 4, 5].map(k => ({ t: c.S.c10_2 + k * .8, type: 'node', k })), { t: c.S.c10_3, type: 'arrive' }] });

// ---------- Chapter 11 · Cómo trabajamos ----------
const WORK = ['tablero', 'rama', 'pull request', 'revisión', 'CI', 'merge'];
function workChain(t, c, on) {   // the chain of work, along the bottom
  groundLine(96, 1830, 866, 4);
  WORK.forEach((n, i) => {
    const x = 260 + i * 280, a = rise(t, i * .15 + .3);
    if (a <= 0) return;
    g.save(); g.globalAlpha = a; mate({ x, gy: 846, S: 160 }, holding(crowdPose(i, t), i > 0, i < 5), i); g.restore();
    if (on.includes(i)) box(x - 110, 870, 220, 48, { col: C.ink, lw: 4 });
    text(n, x, 904, { size: 28, w: 600, align: 'center', a });
  });
}
const CH11 = chapter(['c11_1', 'c11_2', 'c11_3'], (t, c) => {
  const pr = c.at('c11_1', 'y un pul'), back = c.S.c11_2, ci = c.S.c11_3;
  head('CÓMO TRABAJAMOS');
  if (t < pr) {   // the real board
    T('Un tablero Kanban', 122, 200, t, c.at('c11_1', 'Un tablero'), { size: 48, w: 600, track: -1 });
    g.save(); g.globalAlpha = rise(t, .4, .6); panel('gh_kanban', 0, 0, 1099, 444, 310, 250, 1300); g.restore();
    workChain(t, c, t >= c.at('c11_1', 'una rama') ? [1] : [0]);
  } else if (t < ci) {
    const q = t >= back;
    T(q ? 'Revisión → incidencia → corrección' : 'La otra persona revisa', 122, 200, t, q ? back : pr, { size: 48, w: 600, track: -1 });
    panel('gh_pr', 0, 0, 2000, 960, 540, 250, 840);
    workChain(t, c, q ? [3] : [2, 3]);
  } else {
    T('CI obligatorio: ruff + pytest', 122, 200, t, ci, { size: 48, w: 600, track: -1 });
    panel('gh_ci', 660, 180, 1900, 860, 520, 250, 880);
    workChain(t, c, [4, 5]);
  }
}, { extra: c => [...[0, 1, 2, 3, 4, 5].map(k => ({ t: .3 + k * .15, type: 'land' })), { t: c.at('c11_1', 'y un pul'), type: 'arrive' }, { t: c.S.c11_3, type: 'arrive' }] });

// ---------- Chapter 13 · Con qué lo hicimos (the stacks) ----------
const STACK = [   // [row label, [boxes], voice line, the word that cues each box]
  ['MODELOS', ['Python', 'scikit-learn', 'Keras', 'Optuna'], 'c13_1', ['páizon', 'sái-kit', 'Kéras', 'Optuna']],
  ['EXPERIMENTOS', ['MLflow'], 'c13_2', ['eme ele']],
  ['APP', ['FastAPI', 'PostgreSQL', 'Streamlit'], 'c13_3', ['fast a', 'Postgres', 'strímlit']],
  ['ENTREGA', ['Docker Compose', 'Render'], 'c13_4', ['dóker', 'rénder']],
];
const CH13 = chapter(['c13_1', 'c13_2', 'c13_3', 'c13_4'], (t, c) => {
  head('CON QUÉ LO HICIMOS');
  STACK.forEach(([lab, items, id, words], r) => {
    const y = 230 + r * 180;
    T(lab, 124, y + 66, t, c.S[id] - .1, { size: 22, w: 500, col: C.mute, track: 3 });
    let x = 520;
    items.forEach((n, k) => {
      const w = width(n, 44, 600) + 70, t0 = c.at(id, words[k]) - .15;
      box(x, y, w, 100, { fill: C.tint, col: C.ink, lw: 4, a: rise(t, t0) }); T(n, x + w / 2, y + 66, t, t0 + .05, { size: 44, w: 600, align: 'center' });
      x += w + 24;
    });
  });
  T('ictus-app-663i.onrender.com', 124, 1000, t, c.at('c13_4', 'rénder'), { size: 30, w: 400, col: C.mute });
}, { tail: 2.8, extra: c => [...STACK.flatMap(([, items, id, words]) => items.map((n, k) => ({ t: c.at(id, words[k]), type: 'node', k }))), { t: .3, type: 'arrive' }] });

// ---------- Chapter 12 · Cierre ----------
const CH12 = chapter(['c12_1', 'c12_2', 'c12_3', 'c12_4'], (t, c) => {
  const two = c.S.c12_2, three = c.S.c12_3, end = c.S.c12_4;
  head('CONCLUSIÓN');
  if (t < two) {          // the result, in plain words
    T('36 de cada 50', 122, 330, t, c.S.c12_1, { size: 190, w: 600, track: -5, big: true });
    T('ictus detectados', 124, 410, t, c.S.c12_1 + .3, { size: 56, w: 500 });
    T('6 de cada 7 alertas son falsas', 124, 520, t, c.at('c12_1', 'A cambio'), { size: 56, w: 600, col: C.sig });
    for (let i = 0; i < 50; i++) person(130 + (i % 25) * 69, 760 + Math.floor(i / 25) * 140, 110, t, i, patient, i < 36 ? rise(t, c.S.c12_1 + 1 + i * .03) : 0);
    groundLine(96, 1830, 766, 4); groundLine(96, 1830, 906, 4);
  } else if (t < three) { // the biggest problem and its root cause
    T('Nuestro mayor problema', 122, 250, t, two, { size: 64, w: 600, track: -2 });
    T('BMI sin dato', 124, 340, t, c.at('c12_2', 'bi-em-ai'), { size: 80, w: 600, track: -2 });
    T('uno de muchos problemas…', 124, 450, t, c.at('c12_2', 'Pero era'), { size: 44, w: 400, col: C.mute });
    const a = rise(t, c.at('c12_2', 'y todos'));
    if (a > 0) {
      g.save(); g.globalAlpha = a; g.strokeStyle = C.ink; g.lineWidth = LW; g.lineCap = 'round'; g.beginPath(); g.moveTo(500, 470); g.lineTo(500, 560); g.moveTo(480, 540); g.lineTo(500, 562); g.lineTo(520, 540); g.stroke(); g.restore();
      T('…que venían de uno solo', 124, 620, t, c.at('c12_2', 'y todos'), { size: 44, w: 400, col: C.mute });
      T('un conjunto de datos muy desequilibrado', 124, 720, t, c.at('c12_2', 'un conjunto'), { size: 64, w: 600, track: -2, col: C.sig });
      T('pocas muestras  ·  muy pocos casos positivos', 124, 800, t, c.at('c12_2', 'con pocas'), { size: 44, w: 500 });
      T('5110 pacientes  ·  249 ictus (≈ 5 %)', 124, 870, t, c.at('c12_2', 'con pocas') + .5, { size: 36, w: 400, col: C.mute });
    }
  } else if (t < end) {   // the lesson
    T('Lo que aprendimos', 122, 250, t, three, { size: 64, w: 600, track: -2 });
    const strike = c.at('c12_3', 'pero debimos'), s = ss(seg(t, strike - .2, strike + .3));
    T('class weight', 124, 400, t, c.at('c12_3', 'clas'), { size: 100, w: 600, track: -3, col: mix(C.ink, C.mute, s), big: true });
    if (s > 0) { g.save(); g.strokeStyle = mix(C.ink, C.mute, s); g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(112, 372); g.lineTo(112 + (width('class weight', 100, 600) - 8) * s, 366); g.stroke(); g.restore(); }
    T('creímos que bastaba', 124, 460, t, c.at('c12_3', 'clas'), { size: 36, w: 400, col: C.mute });
    T('datos sintéticos desde el principio', 124, 620, t, c.at('c12_3', 'datos sint'), { size: 72, w: 600, track: -2, col: C.sig });
    T('una muestra más grande y más equilibrada', 124, 700, t, c.at('c12_3', 'para trabajar'), { size: 44, w: 500 });
    T('«haber hecho caso al consejo del profesor»', 124, 790, t, c.at('c12_3', 'O sea'), { size: 40, w: 400, col: C.mute });
  } else {                // thanks
    T('Gracias por vuestra atención', 122, 300, t, c.S.c12_4, { size: 90, w: 600, track: -3, big: true });
    T('¡Feliz Navidad!', 122, 430, t, c.at('c12_4', 'Feliz'), { size: 110, w: 600, track: -3, col: C.sig, big: true });
    groundLine(96, 1830, 866, 4);   // the closed chain: the five patients, the team at both ends
    for (let i = 0; i < 7; i++) {
      const f = { x: 960 + (i - 3) * 171, gy: 840, S: 260 }, p = holding(crowdPose(i, t), i > 0, i < 6);
      if (i === 0 || i === 6) { figure(f, p); face(f, p, i ? 1 : 0); } else figure({ ...f, ...patient }, p);
    }
  }
}, { lead: .8, gap: 1.0, tail: 3.0, extra: c => [{ t: .2, type: 'arrive' }, { t: c.S.c12_2, type: 'arrive' }, { t: c.S.c12_3, type: 'arrive' }, { t: c.S.c12_4, type: 'arrive' }] });

// ---------- assembly ----------
const CHAPTERS = { 0: CH0, 11: CH11, 13: CH13, 14: CH14, 1: { ...CH1, draw: ch1 }, 2: CH2, 3: CH3, 4: CH4, 5: CH5, 6: CH6, 7: CH7, 8: CH8, 9: CH9, 10: CH10, 12: CH12 };
const ORDER = [0, 11, 13, 14, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12];   // intro · how we work · stacks · the problem · decisions · app · conclusion
const ONLY = QS.get('ch');
const LIST = ONLY ? [ONLY] : ORDER;
let t0 = 0; const PLAN = LIST.map(k => { const c = CHAPTERS[k], p = { k, c, t0 }; t0 += c.dur; return p; });
window.DUR = +t0.toFixed(3);
window.EV = PLAN.map(p => ({ t: +p.t0.toFixed(3), type: 'chapter', dur: p.c.dur, ch: +p.k }));
window.EV.push(...PLAN.flatMap(p => p.c.ev.map(e => ({ ...e, t: +(e.t + p.t0).toFixed(3), ch: +p.k }))));
window.EV.push(...PLAN.flatMap(p => p.c.subs.map(s => ({ t: +(s.t0 + p.t0).toFixed(3), t1: +(s.t1 + p.t0).toFixed(3), type: 'sub', text: s.text }))));   // subtitles travel with the events → .srt
window.render = t => {
  paper();
  const p = PLAN.findLast(q => t >= q.t0) || PLAN[0];
  p.c.draw(t - p.t0);
};
window.TEXTS = t => { TXT = []; window.render(t); const r = TXT; TXT = null; return r; };
document.fonts.load(`600 40px ${EN}`).then(() => document.fonts.load(`400 40px ${EN}`)).then(() => Promise.all(Object.values(IMG).map(i => i.decode()))).then(() => { window.render(0); window.READY = true; });
