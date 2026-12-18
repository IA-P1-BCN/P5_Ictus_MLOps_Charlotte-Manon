# Video presentation (storyboard stage)

Stick-figure Explainer film (Lemo-Opuscar library, style `stick-explainer`), in Spanish, about the decisions behind the model.
Treatment is now v3 (reviewer points #138-#143 folded in); the 9 key frames still follow v2 except the fixed frame 1 subtitle and frame 8 (MLflow screenshot as the full-screen set, the figure walks on it and points).
**Status: storyboard only. Nothing is produced yet.** Production is left to the reviewer.

| File | What it is |
|---|---|
| `TREATMENT.md` | Treatment: structures considered, chapters, Spanish voice script, shot list, cue map, open points (marked ⚠) |
| `storyboard_sheet.jpg`, `stills/` | The 9 key frames (sheet and full-size 1920x1080 stills) |
| `storyboard/scenes.js` | Our nine frame scenes; `storyboard/engine.part.js` is the style engine copied from the library demo |
| `index.html` | Generated page (`sh build_storyboard.sh`) that renders frame `t = 1..9` |
| `assets/mlflow/` | Real MLflow screenshots (3840x2160, light theme) taken on 2026-12-16 from our local server |

## Regenerate the key frames

Needs the library (`claude plugin install lemo-opuscar@lemolab`, then its `setup.sh deps`); `$LIB` is its folder.

```sh
cd video && sh build_storyboard.sh
cd "$LIB" && node core/render/still.mjs "<abs path to>/video" 1 2 3 4 5 6 7 8 9 --out "<abs path to>/video/stills"
```

## Voice

Spanish TTS with edge-tts (Microsoft neural voices, online, no key), chosen on 2026-12-16 after listening to Alvaro, Elvira, Ximena and Jorge:
**`es-ES-XimenaNeural`, rate `-5%`**. The library documents edge-tts for Chinese only, but its `tts_zh.py` reads any language.

```sh
# lines.json = [{"id": "c00_1", "text": "Cien pacientes. Cinco tuvieron un ictus.", "voice": "es-ES-XimenaNeural", "rate": "-5%"}, ...]
cd "$LIB" && .venv/bin/python core/tts/tts_zh.py <abs>/lines.json <abs>/out/voice      # needs the internet
cd "$LIB" && .venv/bin/python core/tts/asr_check.py <abs>/lines.json <abs>/out/voice --lang es
```

- Write numbers as words in `text` ("noventa y cinco"), as the library asks. `asr_check.py` matches numbers by value only in Chinese, so with
  `--lang es` every line with a number shows `DIFF` (Whisper writes "95%"): check those lines by ear, or put the digits in the line's `asr` field.
- Needs `sh <skill>/scripts/setup.sh deps voice` (installed on Charlotte's machine, library in `~/lemo-opuscar`).

## Before producing (open points, details in `TREATMENT.md`)

- Final model, test numbers and train-test gap are not known yet (T21, T23, T24): chapter 9 (test report) and frame 7 must be updated.
- MLflow has no registered model yet: do not say "the registered model" until T27 registers one.
- The Streamlit demo is done live after the video (no recording inside it); it depends on T28. Keep a short local recording as plan B.
- The frames use a local fallback font; the style's Jost is not installed (OFL, needs downloading).
- Frame 4 is illustrative (20 patients, 1 stroke); frame 9 uses straight arms instead of the style's clasp rig.
- If the runs change, retake the screenshots (`assets/mlflow/`): they show 2026-12-15 runs.

## Production (`out/film/`)

Watch or edit without installing anything: `out/film/film_share.mp4` (compressed full film), `out/film/voice/` (voice lines), `out/film/subtitles_es.srt`.
Images still to change are listed in `CAMBIOS_VIDEO.md`.

Re-rendering the film from `film.js` needs the lemo-opuscar library (see "Regenerate the key frames"), with `deps` and `deps voice`, plus ffmpeg and internet for the voice:

```sh
cd video/out/film && sh build.sh        # library expected in ~/lemo-opuscar, else: LIB=/path sh build.sh
```

Renders (`render/`, `film.mp4`, `ch*.mp4`) stay out of git: GitHub refuses files over 100 MB.
