#!/bin/sh
# Builds the film from video/out/film: page, voice (+ speech check), events, picture, mix, subtitles, master.
#   sh build.sh [ch]     ch = one chapter number (preview) or empty for the whole film
set -e
LIB=${LIB:-$HOME/lemo-opuscar}
HERE=$(cd "$(dirname "$0")" && pwd)
VIDEO=$(cd "$HERE/../.." && pwd)                    # the repo's video/ folder (read only)
PY="$LIB/.venv/bin/python"
CH=${1:-}
Q=""; NAME=film; [ -n "$CH" ] && { Q="ch=$CH"; NAME=ch$CH; }
cd "$LIB"
# voice: es-ES-XimenaNeural, -5 %; every line must pass the speech-to-text check
"$PY" core/tts/tts_zh.py "$HERE/voice/lines.json" "$HERE/voice" --voice es-ES-XimenaNeural --rate=-5%
"$PY" core/tts/asr_check.py "$HERE/voice/lines.json" "$HERE/voice" --lang es --model small > "$HERE/voice/asr.txt" 2>&1 || echo "speech check: review voice/asr.txt (numbers come back as digits)"
# page: the style engine from the storyboard (Jost instead of the fallback font) + our film
{
  printf '%s\n' '<!doctype html><html><head><meta charset="utf-8"><title>Las decisiones detrás del modelo</title>'
  printf '%s\n' "<style>@font-face{font-family:'Jost';src:url(fonts/Jost.ttf) format('truetype');font-weight:100 900}html,body{margin:0;background:#F3F0EA;overflow:hidden}canvas{display:block}</style></head><body>"
  printf '%s\n' '<canvas id="c" width="1920" height="1080"></canvas><script>'
  sed "s/^const EN = .*/const EN = \"'Jost',sans-serif\", ZH = EN;/" "$VIDEO/storyboard/engine.part.js"
  printf 'window.VOICE_DUR=%s;\nwindow.LINES=%s;\n' "$(cat "$HERE/voice/dur.json")" "$(cat "$HERE/voice/lines.json")"
  cat "$HERE/film.js"
  printf '%s\n' '</script></body></html>'
} > "$HERE/index.html"
mkdir -p "$HERE/render" "$HERE/assets"
cp "$VIDEO"/assets/logos/Logo-*.png "$HERE/assets/logo_f5.png"; cp "$VIDEO"/assets/logos/pngtree-*.png "$HERE/assets/hospital.png"
cp "$VIDEO"/assets/mlflow/*.png "$VIDEO/../reports/figures/keras_training_curves.png" "$HERE/assets/"
node core/render/events.mjs "$HERE" ${Q:+--q "$Q"} --out "$HERE/render/$NAME.events.json"
node core/render/video.mjs "$HERE" ${Q:+--q "$Q"} --fps 24 --workers 4 --out "$HERE/render/$NAME.video.mp4"
"$PY" "$HERE/mix.py" "$HERE/render/$NAME.events.json" "$HERE/render/$NAME.mix.wav"
"$PY" core/render/srt.py "$HERE/render/$NAME.cues.json" "$HERE/render/subtitles_es_$NAME.srt"
sh core/render/mux.sh "$HERE/render/$NAME.video.mp4" "$HERE/render/$NAME.mix.wav" "$HERE/$NAME.mp4" 24 0
node core/render/readcheck.mjs "$HERE" ${Q:+--q "$Q"} > "$HERE/render/$NAME.readcheck.txt" && echo "readcheck ok" || echo "readcheck: see render/$NAME.readcheck.txt"
echo "done: $HERE/$NAME.mp4"
