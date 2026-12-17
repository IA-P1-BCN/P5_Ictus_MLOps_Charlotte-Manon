# Video: instructions for Claude

Goal: change the Spanish film (script, voice, images) and re-render it. Film sources are in `out/film/`.

## First time only (run it yourself, ask before installing system tools)

Needs: git, Node 20+, ffmpeg 7+, Python 3.11+ or uv, internet (the voice is online).

```sh
git clone --depth 1 --filter=blob:none https://github.com/lemomo-ai/lemo-opuscar.git ~/lemo-opuscar
cd ~/lemo-opuscar && sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice   # a few minutes, several hundred MB
```

Tested on macOS with a fresh clone on 2026-12-17 (library commit 439b98a).

## Where to change what

| Change | File (in `out/film/`) |
|---|---|
| Voice text and subtitles | `make_lines.py` (never edit `voice/lines.json` by hand) |
| Scenes, images, animation, timing | `film.js` (`index.html` is generated) |
| Music and sound effects | `mix.py` |
| Source images | `video/assets/` and `reports/figures/` (`build.sh` copies them into `assets/`) |

Pending changes: `video/CAMBIOS_VIDEO.md` (written for the 16/12 version: check what is already done before applying).

## Render

```sh
cd video/out/film
python3 make_lines.py     # after any text change
sh build.sh 12            # preview one chapter (0-12) -> ch12.mp4
sh build.sh               # whole film -> film.mp4
```

## Voice

`es-ES-XimenaNeural`, rate -5 % (already set in `build.sh`).

- `text` is what the voice says: numbers as words, English terms spelled for Spanish (`ri-cól` = recall, `bi-em-ai` = BMI). `sub` is what the screen shows, correctly spelled.
- After a render, read `voice/asr.txt` (speech-to-text check) and listen to the changed lines. Numbers come back as digits, that is normal.

## Before committing

`film.mp4` is over GitHub's 100 MB limit and stays ignored. Refresh the shared copy, then commit it with the sources:

```sh
ffmpeg -y -i film.mp4 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 128k -movflags +faststart film_share.mp4
```

Results are described as classification, never as proven future risk. The repo is public.
