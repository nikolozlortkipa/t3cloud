#!/usr/bin/env bash
# Rasterise the SVG masters in brand/logo to PNG + ICO.
# Needs rsvg-convert (librsvg) and ImageMagick.
set -euo pipefail
cd "$(dirname "$0")/../logo"
mkdir -p png
for s in 1024 512 192 180; do rsvg-convert -w $s -h $s app-icon.svg -o png/app-icon-$s.png; done
for s in 1024 512 256 64 32 16; do
  rsvg-convert -w $s -h $s symbol.svg -o png/symbol-$s.png
  rsvg-convert -w $s -h $s symbol-white.svg -o png/symbol-white-$s.png
done
rsvg-convert -h 512 lockup.svg -o png/lockup-512h.png
rsvg-convert -h 512 lockup-white.svg -o png/lockup-white-512h.png
magick png/symbol-16.png png/symbol-32.png png/symbol-64.png favicon.ico
cp symbol.svg favicon.svg
