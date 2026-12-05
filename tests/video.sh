#!/usr/bin/env bash
# tests/video.sh: the definition-embedded-videos scripts on a tiny Markdown
# sample in a scratch folder. prepare.py makes the beats file, then
# build.py --lint checks it against a glossary. No voice, no video.
# A planted formula with no spoken form must fail the lint.
# Exit 0 only when the clean run passes and the fault fails.
set -u
repo=$(cd "$(dirname "$0")/.." && pwd)
scripts=$repo/skills/definition-embedded-videos/scripts
t=$(mktemp -d "${TMPDIR:-/tmp}/agent-kit-video.XXXX")
trap 'rm -rf "$t"' EXIT
export PYTHONDONTWRITEBYTECODE=1
fail=0
expect() { # expect WANT_RC LABEL CMD...
  want=$1 label=$2; shift 2
  out=$("$@" 2>&1); rc=$?
  if { [ "$want" = 0 ] && [ $rc = 0 ]; } || { [ "$want" != 0 ] && [ $rc != 0 ]; }; then
    echo "ok   $label (exit $rc)"
  else
    echo "BAD  $label (exit $rc)"; echo "$out" | tail -5; fail=1
  fi
}

cat > "$t/src.md" <<'EOF'
# A small note

## 1. Points

A rational point is a point with coordinates that are fractions.
The curve $y^2 = x^3 + 1$ has the rational point $(0, 1)$.
EOF
mkdir "$t/work"
cat > "$t/work/glossary.txt" <<'EOF'
rational point; rational points = a point whose two coordinates are fractions
(base) curve = the set of points that solve one equation
EOF
beats=$t/work/01-note.beats
expect 0 "prepare.py: Markdown to beats" python3 "$scripts/prepare.py" "$t/src.md" --out "$beats"
grep -q '^The curve \$y^2 = x^3 + 1\$ has' "$beats" && echo "ok   prepare.py kept the formula as TeX" \
  || { echo "BAD  prepare.py lost the formula"; fail=1; }
expect 0 "build.py --lint: clean" python3 "$scripts/build.py" "$t/work" --lint
# \frac with one argument: the build cannot say it, so lint asks for a spoken form.
# (A formula that only TeX rejects, such as an unbalanced brace, passes plain
# --lint; only --lint --formulas, which runs pdflatex, catches that.)
echo 'Then $\frac{1}$ holds.' >> "$beats"
expect 1 "build.py --lint: planted broken formula" python3 "$scripts/build.py" "$t/work" --lint

# Scoped glossary entries referencing each other must not crash lint_glossary.
mkdir "$t/scoped"
cat > "$t/scoped/glossary.txt" <<'EOF'
alpha = a plain number @s1
beta = an alpha doubled @s1
EOF
cat > "$t/scoped/01-scoped.beats" <<'EOF'
title: Scoped test
# @scope s1
Here is a beta.
EOF
expect 0 "build.py --lint: scoped glossary cross-reference" python3 "$scripts/build.py" "$t/scoped" --lint

# prepare.py: theorem sharing the equation counter under \numberwithin{equation}{section}.
cat > "$t/thm.tex" <<'EOF'
\documentclass{article}
\usepackage{amsmath}
\numberwithin{equation}{section}
\newtheorem{theorem}[equation]{Theorem}
\begin{document}
\section{First}
\begin{theorem}\label{thm:one}
A claim.
\end{theorem}
\begin{equation}\label{eq:two}
x = 1
\end{equation}
See Theorem~\ref{thm:one} and (\ref{eq:two}).
\end{document}
EOF
expect 0 "prepare.py: theorem sharing equation counter" python3 "$scripts/prepare.py" "$t/thm.tex" --out "$t/thm.beats"
if grep -q 'Theorem 1\.1 and (1\.2)' "$t/thm.beats"; then
  echo "ok   prepare.py synced theorem and equation counters"
else
  echo "BAD  prepare.py desynced theorem/equation counters"; grep -n 'Theorem\|1\.' "$t/thm.beats" | head -5; fail=1
fi

# build.py helpers: monotonic timeline clamping, FFMETADATA1/ffconcat escaping, atomic say audio.
expect 0 "build.py: monotonic timeline, escaping, and atomic say cache" python3 - "$scripts" "$t" <<'PY'
import os, sys, types
from pathlib import Path

scripts, tmp = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(scripts))
import build

# 1. Tight beat must stay strictly monotonic and strictly before t_end.
tl = build.beat_timeline(build.BeatWindow(1.0, 1.0, 1.25, 0.1), [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], "full", lambda *a: f"f{a}")
ts = [x[0] for x in tl]
assert all(a < b for a, b in zip(ts, ts[1:])), f"non-monotonic timeline: {ts}"
assert all(x < 1.25 for x in ts), f"timestamp exceeded t_end: {ts}"
assert tl[-1][1] == "f(6,)", f"final reveal lost: {tl[-1]}"

# 2. FFMETADATA1 and ffconcat escaping.
assert build.ffmeta_escape("a=b;c#d\\e\nf") == "a\\=b\\;c\\#d\\\\e\\\nf"
assert build.ffconcat_quote("/tmp/o'reilly/1.png") == "'/tmp/o'\\''reilly/1.png'"

# 3. Atomic --engine say cache (no corrupt .wav on failure, no leftover .part.wav on success).
fake_bin = tmp / "bin"
fake_bin.mkdir()
say_bin = fake_bin / "say"
say_bin.write_text(
    "#!/usr/bin/env python3\n"
    "import sys\n"
    "out = sys.argv[sys.argv.index('-o') + 1]\n"
    "txt = sys.argv[-1]\n"
    "open(out, 'wb').write(b'partial')\n"
    "if 'FAIL' in txt:\n"
    "    sys.exit(1)\n"
)
say_bin.chmod(0o755)
old_path = os.environ["PATH"]
os.environ["PATH"] = f"{fake_bin}:{old_path}"
try:
    cache = tmp / "audio-cache"
    args = types.SimpleNamespace(engine="say", voice="Alex")
    try:
        build.build_audio({"bad": "FAIL now"}, cache, args, 1)
        raise AssertionError("expected say failure")
    except Exception:
        pass
    assert not (cache / "bad.wav").exists(), "failed say left bad.wav"
    assert not list(cache.glob("*.part.wav")), "failed say left .part.wav"
    build.build_audio({"good": "hello"}, cache, args, 1)
    assert (cache / "good.wav").read_bytes() == b"partial"
    assert not list(cache.glob("*.part.wav")), "successful say left .part.wav"
finally:
    os.environ["PATH"] = old_path
PY
expect 0 "video scripts: characterization tests" python3 "$repo/tests/test_video.py"
expect 0 "video-explainer scripts: characterization tests" python3 "$repo/tests/test_video_explainer.py"
exit $fail
