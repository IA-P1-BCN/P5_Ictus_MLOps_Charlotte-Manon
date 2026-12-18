"""Sound for "Las decisiones detrás del modelo": Spanish voice + score + foley, from the page's events.

Cue map (TREATMENT.md §7): 92 BPM, 4/4, cuts on the first beat of a bar.
  chapters 0-2: room tone, a soft kalimba per accent; silence for the verdict "0 detectados".
  A very soft pizzicato on each downbeat keeps the 92 BPM grid audible; it stops for the verdict silence.
Voice: compressed, ~10 dB (RMS) above the music; the music gives way 300 Hz-4 kHz and ducks under each line.
Usage: python mix.py <events.json> <out.wav>   (also writes <name>.cues.json next to the events file, for srt.py)
"""
import json, os, sys
import numpy as np, soundfile as sf, soxr
LIB = os.environ.get('LIB') or os.path.expanduser('~/lemo-opuscar')
sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, whoosh, pop, thump

HERE = os.path.dirname(os.path.abspath(__file__))
EVF, OUT = sys.argv[1], sys.argv[2]
D = json.load(open(EVF)); DUR = float(D['dur']); EV = D['ev']; N = int(round(DUR * SR))
BAR = 60 / 92 * 4
rng = np.random.default_rng(11)
of = lambda typ: [e for e in EV if e['type'] == typ]

# subtitles → cues.json (srt.py)
json.dump([{'t0': e['t'], 't1': e['t1'], 'text': e['text']} for e in of('sub')],
          open(EVF.replace('.events.json', '.cues.json'), 'w'), ensure_ascii=False, indent=1)

# ================= score =================
ev = []
quiet = [(e['t'] - 1.6, e['t'] + 1.4) for e in of('verdict')]                      # the verdict sits in silence
CHS = of('chapter')
ch_at = lambda t: next((c['ch'] for c in reversed(CHS) if t >= c['t'] - 1e-3), 0)
MUS = {11: 3, 13: 3, 14: 0}                                                       # the early chapters (work, stacks, hook) keep the opening music
mus_at = lambda t: MUS.get(ch_at(t), ch_at(t))
for b in range(int(DUR / BAR) + 1):
    t = b * BAR
    if t >= DUR or ch_at(t) == 12 or any(a <= t <= z for a, z in quiet): continue
    root = [41, 48, 46, 48][b % 4]                                                  # F C Bb C, low and soft
    c = mus_at(t)
    if c in (4, 5):                                                                 # sparse celesta
        ev.append((t + BAR / 4, 'glockenspiel', root + 36, 1.2, .14, .25, .6))
        ev.append((t, 'contrabass_pizz', root, .8, .2, -.05, .55))
    elif c in (8, 9, 10, 11):                                                                  # vibraphone and soft strings
        ev.append((t, 'violins', root + 24, BAR, .16, .3, .6))
        ev.append((t, 'cellos', root + 7, BAR, .2, -.3, .6))
        ev.append((t + BAR / 2, 'vibraphone', root + 31, 1.4, .26, .1, .6))
    else:
        ev.append((t, 'contrabass_pizz', root, .8, .32 if c <= 3 else .24, -.05, .55))
KAL = [72, 74, 77, 79, 81, 84]
for e in of('hop'): ev.append((e['t'], 'kalimba', KAL[e['k'] % 6], 1.0, .5, e.get('pan', 0) * .6, .6))
for e in of('verdict'): ev.append((e['t'] + .05, 'kalimba', 65, 1.6, .38, -.3, .45))  # one low note after the silence
for e in of('node'): ev.append((e['t'], 'glockenspiel' if mus_at(e['t']) < 8 else 'vibraphone', KAL[e['k'] % 6], 1.0, .24, 0, .6))
for e in of('count'): ev.append((e['t'], 'marimba', KAL[e['k'] % 6] - 12, .6, .35, 0, .6))
for e in of('blip'): ev.append((e['t'], 'glockenspiel', KAL[e['k'] % 6] + 5, .5, .18, .5, .6))
for e in of('pizz'): ev.append((e['t'], 'violins_pizz', KAL[e['k'] % 6] - 12, .4, .24, -.3 + .02 * e['k'], .6))
for e in of('alarm'): ev.append((e['t'], 'contrabass_pizz', 36, .7, .4, 0, .5))
S.seed(5)
music = S.render(ev, dur=DUR + 3, master=False)[:N] if ev else np.zeros((N, 2))
if len(music) < N: music = np.pad(music, ((0, N - len(music)), (0, 0)))
music = S.room(music, size=.3, mix=.16)

# ================= foley =================
fx = np.zeros((N, 2))
for e in EV:
    t, typ, pan = e['t'], e['type'], e.get('pan', 0) * .7
    if typ == 'arrive': add(fx, lp(whoosh(.22), 2400) * .025, t - .05, 1.0, -.2)
    elif typ == 'strike':                                                             # a marker stroke across the number
        n = int(e['d'] * SR); x = bp(rng.standard_normal(n), 1800, 6500) * np.sin(np.pi * np.arange(n) / n) ** .7 * .045
        add(fx, x, t, 1.0, -.4)
    elif typ == 'hop': add(fx, lp(pop(1.0), 3500) * .07, t, 1.0, pan)
    elif typ == 'land': add(fx, lp(thump(1.0, 95), 900) * .09, t, 1.0, .4); add(fx, lp(click(pitch=.45), 2600) * .05, t, 1.0, .4)
    elif typ == 'sweep': add(fx, bp(rng.standard_normal(int(.7 * SR)), 500, 2500) * np.sin(np.pi * np.arange(int(.7 * SR)) / int(.7 * SR)) ** 2 * .022, t, 1.0, -.3)
    elif typ == 'clap': add(fx, bp(click(pitch=1.2), 900, 4000) * .14, t, 1.0, 0); add(fx, lp(pop(1.0), 3000) * .08, t, 1.0, 0)
room = lp(rng.standard_normal(N), 400, 2) * .003                                    # room tone under everything
fx += np.stack([room, np.roll(room, 977)], 1)

# ================= voice =================
voice = np.zeros((N, 2)); vmask = np.zeros(N)
for e in of('vo'):
    x, sr = sf.read(os.path.join(HERE, 'voice', e['id'] + '.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    if sr != SR: x = soxr.resample(x, sr, SR)
    x = compress(hp(x, 80) / (np.abs(x).max() + 1e-9) * .8, thr=.25, ratio=3.0, att=.003, rel=.12)
    s = int(round(e['t'] * SR)); m = min(len(x), N - s)
    voice[s:s + m] += x[:m, None]; vmask[s:s + m] = 1

# ================= bus =================
bus = music * .9 + fx
dip = np.stack([bp(bus[:, 0], 300, 4000), bp(bus[:, 1], 300, 4000)], 1)
k = int(.25 * SR); duck = np.convolve(vmask, np.ones(k) / k, 'same')
bus = bus - dip * (.3 + .3 * duck[:, None]); bus = bus * (1 - .3 * duck[:, None])
if vmask.any():
    rv = np.sqrt(np.mean(voice[vmask > 0] ** 2)); rm = np.sqrt(np.mean(bus[vmask > 0] ** 2)) + 1e-9
    voice *= (rm * 10 ** (10 / 20)) / (rv + 1e-9)
mix = bus + voice
tt = np.arange(N) / SR; mix *= (np.clip(tt / .05, 0, 1) * np.clip((DUR - tt) / .4, 0, 1))[:, None]
mix = np.stack([limit(compress(mix[:, c], thr=.35, ratio=2.2)) for c in (0, 1)], 1)
sf.write(OUT, mix.astype(np.float32), SR)
open(os.path.join(HERE, 'render', 'instruments.txt'), 'w').write('\n'.join(S.credits(sorted({x[1] for x in ev}))))
if vmask.any():
    print('voice over music (RMS, while speaking): %.1f dB' % (20 * np.log10(np.sqrt(np.mean(voice[vmask > 0] ** 2)) / (np.sqrt(np.mean(bus[vmask > 0] ** 2)) + 1e-9))))
print('mix', mix.shape, 'peak', round(float(np.abs(mix).max()), 3))
