#!/usr/bin/env python3
"""Verify a rendered explainer. usage: verify.py <script.py> <video.mp4> <work_dir>

Checks what only the finished video can show: every subtitle cue is drawn and none linger, slide
changes match the audio timeline (motion windows excluded), and a speech recogniser hears the script.
Layout and colour are checked by build.py, before any speech. Exits 1 when a check fails.
Writes learner.md for the learner test: frames cut from the video and the words heard in it, not the script.
"""

import difflib
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
script, video, work = sys.argv[1:4]
video = str(pathlib.Path(video).resolve())
W = pathlib.Path(work).resolve()
MODEL = pathlib.Path.home() / ".local/share/video-explainer/whisper/ggml-base.en.bin"
MAX_HEARD = {
    "en": 0.10,
    "zh": 0.20,
}  # error rates above these mean broken speech, not a misread name
fails = []


def ff(*args):
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args],
        check=True,
        stderr=subprocess.DEVNULL,
    )


WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def _normalize_zh(s):
    # Characters for Chinese, whole words for embedded English.
    return re.findall(r"[一-鿿]|[a-z]+|\d+", s.lower())


def _normalize_en(s):
    return [
        str(WORDS.index(w)) if w in WORDS else w
        for w in re.findall(r"[a-z0-9']+", s.lower().replace("-", " ").replace(",", ""))
    ]


def sec(s):
    h, m, x = s.split(":")
    return int(h) * 3600 + int(m) * 60 + float(x)


spec = importlib.util.spec_from_file_location("m", script)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import SAFE_Y, shown  # noqa: E402

# Subtitles are dark text on a light page: "peak" measures darkness in the English line's band.
ff(
    "-i",
    video,
    "-vf",
    "crop=1920:100:0:965,scale=480:25:flags=area,fps=4,format=gray",
    "-f",
    "rawvideo",
    str(W / "band.gray"),
)
b = (W / "band.gray").read_bytes()
fs = 480 * 25
n = len(b) // fs
peak = [255 - min(b[i * fs : (i + 1) * fs]) for i in range(n)]
cues, miss = [], []
for line in open(W / "subs.ass", encoding="utf8"):
    if not line.startswith("Dialogue") or ",Zh," in line:
        continue
    p = line.split(",", 9)
    a, e = sec(p[1]), sec(p[2])
    cues.append((a, e))
    if max((peak[i] for i in range(n) if a <= i / 4 <= e), default=0) < 70:
        miss.append((p[1], p[9].strip()))
stale = [
    i / 4
    for i in range(n)
    if peak[i] >= 70 and not any(a - 0.3 <= i / 4 <= e + 0.3 for a, e in cues)
]
print(
    f"cues={len(cues)} missing={len(miss)} lingering={len(stale)}", miss[:8], stale[:8]
)
if miss or stale:
    fails.append(
        "subtitles: a cue is not drawn, or text shows in the subtitle band with no cue"
    )

ff(
    "-i",
    video,
    "-vf",
    f"crop=1920:{SAFE_Y}:0:0,scale=192:88:flags=area,fps=4,format=gray",
    "-f",
    "rawvideo",
    str(W / "top.gray"),
)
b = (W / "top.gray").read_bytes()
fs = 192 * 88
n = len(b) // fs
fr = [b[i * fs : (i + 1) * fs] for i in range(n)]
win = (
    json.loads((W / "motion.json").read_text()) if (W / "motion.json").exists() else []
)
chg = [
    i / 4
    for i in range(1, n)
    if sum(1 for x, y in zip(fr[i], fr[i - 1]) if abs(x - y) > 12) > 8
]
# Inside a motion window only its first change counts; the motion frames themselves are not slide changes.
for a, e in win:
    inside = [c for c in chg if a - 0.3 <= c <= e + 0.3]
    chg = [c for c in chg if c not in inside[1:]]
ds = [float(x) for x in re.findall(r"duration ([\d.]+)", (W / "pages.txt").read_text())]
t, ends = 0, []  # the time each chunk's page leaves the screen
for d in ds:
    t += d
    if d > 0.05:
        ends.append(t)
exp = ends[:-1]
err = [min((abs(c - e) for c in chg), default=99) for e in exp]
print(
    f"slide_changes detected={len(chg)} expected={len(exp)} max_err={max(err, default=0):.2f}s "
    f"motion_windows={len(win)}"
)
if len(chg) != len(exp) or max(err, default=0) >= 0.25:
    fails.append("timing: slides do not change when the narration does")

# Transcript: what a speech recogniser hears, against what the subtitles show, one language at a time.
order = getattr(m, "VOICE", "en").split("+")
cli = shutil.which("whisper-cli")
heard_text = {}
for lang in order:
    zh = lang == "zh"
    model = MODEL.with_name("ggml-small.bin") if zh else MODEL
    if not (cli and model.exists()):
        print(f"transcript {lang}: SKIPPED (no whisper-cli or {model.name})")
        continue
    src = W / f"audio_{lang}.wav"
    src = src if src.exists() else W / "audio.wav"
    ff("-i", str(src), "-ar", "16000", "-ac", "1", str(W / "a16.wav"))
    opts = (
        ["-l", "zh", "--prompt", "以下是普通话的句子，其中有 English terms。"]
        if zh
        else []
    )
    subprocess.run(
        [
            cli,
            "-m",
            str(model),
            "-f",
            str(W / "a16.wav"),
            "-otxt",
            "-of",
            str(W / f"heard_{lang}"),
            "-np",
            *opts,
        ],
        check=True,
        capture_output=True,
    )
    if zh:
        norm = _normalize_zh
        said = norm("".join(shown(c, 1) for f in m.FRAMES for c in f[2]))
    else:
        norm = _normalize_en
        said = norm(" ".join(shown(c) for f in m.FRAMES for c in f[2]))
    heard_text[lang] = (W / f"heard_{lang}.txt").read_text()
    heard = norm(heard_text[lang])
    sm = difflib.SequenceMatcher(None, said, heard, autojunk=False)
    sep = "" if zh else " "
    ops = [
        (t, sep.join(said[a:b]), sep.join(heard[c:e]))
        for t, a, b, c, e in sm.get_opcodes()
        if t != "equal"
    ]
    rate = sum(
        max(b - a, e - c) for t, a, b, c, e in sm.get_opcodes() if t != "equal"
    ) / max(1, len(said))
    (W / f"heard_diff_{lang}.txt").write_text(
        "\n".join(f"{t}: script '{x}' heard '{y}'" for t, x, y in ops) + "\n"
    )
    print(
        f"transcript {lang}: {'character' if zh else 'word'}_error_rate={rate:.3f} "
        f"differences={len(ops)} (all in heard_diff_{lang}.txt; read them for misread names and terms)"
    )
    for _, x, y in ops[:10]:
        print(f"  script '{x}' heard '{y}'")
    if rate > MAX_HEARD[lang]:
        fails.append(
            f"speech: the recogniser lost over {MAX_HEARD[lang]:.0%} of the {lang} script"
        )

# The learner packet: what the video shows and says. A learner who reads the script tests the script.
d = W / "learner"
d.mkdir(exist_ok=True)
k, lines = (
    0,
    [
        "# Learner packet, made from the video",
        "",
        "Use only this file and the images it names. Do not use what you already know about the topic.",
        "",
        "## What the video shows, one image per frame",
    ],
)
for i, f in enumerate(m.FRAMES):
    k += len(f[2])
    ff(
        "-ss",
        f"{max(0, ends[k - 1] - 0.2):.2f}",
        "-i",
        video,
        "-frames:v",
        "1",
        "-vf",
        "scale=960:-1",
        str(d / f"{i + 1:02d}.png"),
    )
    lines.append(f"{i + 1}. {d / f'{i + 1:02d}.png'}")
for lang in order:
    lines += [
        "",
        f"## What the video says ({lang} track, as a speech recogniser heard it)",
        heard_text.get(lang, "No transcript: whisper is not installed.").strip(),
    ]
probs = W / "problems.md"
(W / "learner.md").write_text(
    "\n".join(lines) + "\n\n" + (probs.read_text() if probs.exists() else ""),
    encoding="utf-8",
)
print(f"learner packet: learner.md and {len(m.FRAMES)} frames in {d}")

if fails:
    sys.exit("FAIL\n" + "\n".join(fails))
print("verify passed")
