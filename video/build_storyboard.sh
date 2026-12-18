#!/bin/sh
# Assembles video/index.html (storyboard key frames) from the style engine + our scenes. Run from video/.
{
  printf '%s\n' '<!doctype html><html><head><meta charset="utf-8"><title>Storyboard</title>'
  printf '%s\n' '<style>html,body{margin:0;background:#F3F0EA;overflow:hidden}canvas{display:block}</style></head><body>'
  printf '%s\n' '<canvas id="c" width="1920" height="1080"></canvas><script>'
  cat storyboard/engine.part.js storyboard/scenes.js
  printf '%s\n' '</script></body></html>'
} > index.html
