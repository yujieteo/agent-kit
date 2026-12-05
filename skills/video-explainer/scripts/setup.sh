#!/usr/bin/env bash
# Install the voice, the fonts and the checks for the video-explainer skill. Safe to run again.
set -euo pipefail

missing=()
for tool in uv xelatex pdftoppm pdftotext ffmpeg; do
  command -v "$tool" >/dev/null 2>&1 || missing+=("$tool")
done
if [ "${#missing[@]}" -gt 0 ]; then
  echo "Missing tools: ${missing[*]}" >&2
  exit 1
fi

home_dir="$HOME/.local/share/video-explainer"
venv="$home_dir/venv"
py="$venv/bin/python"
mkdir -p "$home_dir/fonts" "$home_dir/whisper"

if ! "$py" -I -c "import ptts, fontTools, brotli" >/dev/null 2>&1; then
  [ -x "$py" ] || uv venv --python 3.12 "$venv"
  uv pip install --python "$py" ptts fonttools brotli
fi

# Static Inter from the site's own variable font (xelatex cannot read woff2 or variable fonts).
src="$HOME/src/site/static/fonts/inter.woff2"
if [ ! -f "$home_dir/fonts/Inter-SemiBold.ttf" ]; then
  "$py" -I - "$src" "$home_dir/fonts" <<'EOF'
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
src, out = sys.argv[1:3]
for name, w in (("Regular", 400), ("SemiBold", 600)):
    f = instantiateVariableFont(TTFont(src), {"wght": w, "opsz": 14})
    f.flavor = None
    f.save(f"{out}/Inter-{name}.ttf")
EOF
fi

"$py" -I -c "import ptts; print('voice package ready')"
ls "$home_dir/fonts"
command -v whisper-cli >/dev/null || echo "Optional: brew install whisper-cpp (transcript check)"
[ -f "$home_dir/whisper/ggml-base.en.bin" ] || echo "Optional: ggml-base.en.bin (148 MB) from huggingface.co/ggerganov/whisper.cpp into $home_dir/whisper"
echo "python: $py"
