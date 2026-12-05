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

MODEL = pathlib.Path.home() / ".local/share/video-explainer/whisper/ggml-base.en.bin"
MAX_HEARD = {
    "en": 0.10,
    "zh": 0.20,
}  # error rates above these mean broken speech, not a misread name
WORDS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
]


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_build = _load_module("build", pathlib.Path(__file__).resolve().parent / "build.py")
SAFE_Y = _build.SAFE_Y
shown = _build.shown


def ff(*args):
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args],
        check=True,
        stderr=subprocess.DEVNULL,
    )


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


def _check_subtitles(video, work, fails):
    # Subtitles are dark text on a light page: "peak" measures darkness in the English line's band.
    ff(
        "-i",
        video,
        "-vf",
        "crop=1920:100:0:965,scale=480:25:flags=area,fps=4,format=gray",
        "-f",
        "rawvideo",
        str(work / "band.gray"),
    )
    raw = (work / "band.gray").read_bytes()
    frame_size = 480 * 25
    n = len(raw) // frame_size
    peak = [255 - min(raw[i * frame_size : (i + 1) * frame_size]) for i in range(n)]
    cues, miss = [], []
    with open(work / "subs.ass", encoding="utf8") as f:
        for line in f:
            if not line.startswith("Dialogue") or ",Zh," in line:
                continue
            parts = line.split(",", 9)
            a, e = sec(parts[1]), sec(parts[2])
            cues.append((a, e))
            if max((peak[i] for i in range(n) if a <= i / 4 <= e), default=0) < 70:
                miss.append((parts[1], parts[9].strip()))
    stale = [
        i / 4
        for i in range(n)
        if peak[i] >= 70 and not any(a - 0.3 <= i / 4 <= e + 0.3 for a, e in cues)
    ]
    print(
        f"cues={len(cues)} missing={len(miss)} lingering={len(stale)}",
        miss[:8],
        stale[:8],
    )
    if miss or stale:
        fails.append(
            "subtitles: a cue is not drawn, or text shows in the subtitle band with no cue"
        )


def _check_slide_timing(video, work, fails):
    ff(
        "-i",
        video,
        "-vf",
        f"crop=1920:{SAFE_Y}:0:0,scale=192:88:flags=area,fps=4,format=gray",
        "-f",
        "rawvideo",
        str(work / "top.gray"),
    )
    raw = (work / "top.gray").read_bytes()
    frame_size = 192 * 88
    n = len(raw) // frame_size
    frames = [raw[i * frame_size : (i + 1) * frame_size] for i in range(n)]
    motion_file = work / "motion.json"
    windows = json.loads(motion_file.read_text()) if motion_file.exists() else []
    changes = [
        i / 4
        for i in range(1, n)
        if sum(1 for x, y in zip(frames[i], frames[i - 1]) if abs(x - y) > 12) > 8
    ]
    # Inside a motion window only its first change counts; the motion frames themselves are not slide changes.
    for a, e in windows:
        inside = [c for c in changes if a - 0.3 <= c <= e + 0.3]
        changes = [c for c in changes if c not in inside[1:]]
    durs = [
        float(x)
        for x in re.findall(r"duration ([\d.]+)", (work / "pages.txt").read_text())
    ]
    t, ends = 0, []  # the time each chunk's page leaves the screen
    for d in durs:
        t += d
        if d > 0.05:
            ends.append(t)
    expected = ends[:-1]
    err = [min((abs(c - e) for c in changes), default=99) for e in expected]
    print(
        f"slide_changes detected={len(changes)} expected={len(expected)} "
        f"max_err={max(err, default=0):.2f}s motion_windows={len(windows)}"
    )
    if len(changes) != len(expected) or max(err, default=0) >= 0.25:
        fails.append("timing: slides do not change when the narration does")
    return ends


def _check_transcript_lang(mod, lang, cli, work, fails):
    zh = lang == "zh"
    model = MODEL.with_name("ggml-small.bin") if zh else MODEL
    if not (cli and model.exists()):
        print(f"transcript {lang}: SKIPPED (no whisper-cli or {model.name})")
        return None
    src = work / f"audio_{lang}.wav"
    src = src if src.exists() else work / "audio.wav"
    ff("-i", str(src), "-ar", "16000", "-ac", "1", str(work / "a16.wav"))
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
            str(work / "a16.wav"),
            "-otxt",
            "-of",
            str(work / f"heard_{lang}"),
            "-np",
            *opts,
        ],
        check=True,
        capture_output=True,
    )
    if zh:
        norm = _normalize_zh
        said = norm("".join(shown(c, 1) for f in mod.FRAMES for c in f[2]))
    else:
        norm = _normalize_en
        said = norm(" ".join(shown(c) for f in mod.FRAMES for c in f[2]))
    heard_raw = (work / f"heard_{lang}.txt").read_text()
    heard = norm(heard_raw)
    sm = difflib.SequenceMatcher(None, said, heard, autojunk=False)
    sep = "" if zh else " "
    ops = [
        (tag, sep.join(said[a:b]), sep.join(heard[c:e]))
        for tag, a, b, c, e in sm.get_opcodes()
        if tag != "equal"
    ]
    rate = sum(
        max(b - a, e - c) for tag, a, b, c, e in sm.get_opcodes() if tag != "equal"
    ) / max(1, len(said))
    (work / f"heard_diff_{lang}.txt").write_text(
        "\n".join(f"{tag}: script '{x}' heard '{y}'" for tag, x, y in ops) + "\n"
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
    return heard_raw


def _write_learner_packet(mod, video, work, order, ends, heard_text):
    # The learner packet: what the video shows and says. A learner who reads the script tests the script.
    out_dir = work / "learner"
    out_dir.mkdir(exist_ok=True)
    k = 0
    lines = [
        "# Learner packet, made from the video",
        "",
        "Use only this file and the images it names. Do not use what you already know about the topic.",
        "",
        "## What the video shows, one image per frame",
    ]
    for i, frame in enumerate(mod.FRAMES):
        k += len(frame[2])
        ff(
            "-ss",
            f"{max(0, ends[k - 1] - 0.2):.2f}",
            "-i",
            video,
            "-frames:v",
            "1",
            "-vf",
            "scale=960:-1",
            str(out_dir / f"{i + 1:02d}.png"),
        )
        lines.append(f"{i + 1}. {out_dir / f'{i + 1:02d}.png'}")
    for lang in order:
        lines += [
            "",
            f"## What the video says ({lang} track, as a speech recogniser heard it)",
            heard_text.get(lang, "No transcript: whisper is not installed.").strip(),
        ]
    probs = work / "problems.md"
    (work / "learner.md").write_text(
        "\n".join(lines) + "\n\n" + (probs.read_text() if probs.exists() else ""),
        encoding="utf-8",
    )
    print(f"learner packet: learner.md and {len(mod.FRAMES)} frames in {out_dir}")


def main():
    script, video_arg, work_arg = sys.argv[1:4]
    video = str(pathlib.Path(video_arg).resolve())
    work = pathlib.Path(work_arg).resolve()
    mod = _load_module("m", script)
    fails = []

    _check_subtitles(video, work, fails)
    ends = _check_slide_timing(video, work, fails)

    order = getattr(mod, "VOICE", "en").split("+")
    cli = shutil.which("whisper-cli")
    heard_text = {}
    for lang in order:
        heard = _check_transcript_lang(mod, lang, cli, work, fails)
        if heard is not None:
            heard_text[lang] = heard

    _write_learner_packet(mod, video, work, order, ends, heard_text)

    if fails:
        sys.exit("FAIL\n" + "\n".join(fails))
    print("verify passed")


if __name__ == "__main__":
    main()
