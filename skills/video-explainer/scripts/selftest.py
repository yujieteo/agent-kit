#!/usr/bin/env python3
"""Plant one fault at a time in examples/minimal.py and require the check that owns it to stop it.

usage (with the Python that has ptts installed): selftest.py
Part 1 changes the script and runs build.py --check: no speech is made. Part 2 builds the clean example once
(its speech stays cached in ~/.local/share/video-explainer/selftest), breaks one build file at a time and runs
verify.py. Exits 1 if the clean example fails, or if a planted fault gets through. A check with no fault here
is not a check: add the fault when you add the check.
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
EX = HERE.parent / "examples"
WORK = pathlib.Path.home() / ".local/share/video-explainer/selftest"
LONG = " and then we add the next odd number" * 4

# (check, text to find in minimal.py, its replacement, what the build must say)
SCRIPT_FAULTS = [
    (
        "chunks match reveals",
        '("It is 36, which is 6 squared.", "是三十六，也就是六的平方。"),\n',
        "",
        "overlays but",
    ),
    ("sentence pairs", "练习。前六个", "练习前六个", "English sentences but"),
    (
        "every frame serves a problem",
        '{"serves": [1], "kp": 1,',
        '{"kp": 1,',
        "serves no target problem",
    ),
    ("practice in each knowledge point", ' ||3"', '"', "has no practice"),
    (
        "sentence length",
        "and 9 is 3 squared.",
        "and 9 is 3 squared" + LONG + ".",
        "STE length",
    ),
    (
        "subtitle glyphs",
        "you always get a square.",
        "you always get a carré.",
        "unsafe subtitle glyphs",
    ),
    ("spine bar", r"\vspace{2.7cm}", r"\spinebar{1}\vspace{2.7cm}", "defines no SPINE"),
    ("length budget", "MINUTES = 1.5", "MINUTES = 0.5", "is over MINUTES"),
    ("citation", r"\dimtxt{Page 2.}", r"\dimtxt{Page 3.}", "not on cited page"),
    ("motion", '"motion": (1, 1.0, "out")', '"motion": (9, 1.0, "out")', "bad motion"),
    (
        "font glyphs",
        r"\dimtxt{One picture, one formula}",
        r"\dimtxt{One picture, one formula ℵ}",
        "glyphs missing",
    ),
    ("layout", r"\hl{Practice:}", r"\vspace{2cm}\hl{Practice:}", "below y=900"),
    (
        "colour",
        r"\fill[one] (3,\j)",
        r"\fill[green!70!black] (3,\j)",
        "off the two-hue palette",
    ),
]
SWAP = (
    "Watch the next odd number, 7, arrive as an L of 7 squares. The 3 by 3 square becomes 4 by 4.",
    "Here the old proof fails for a short while. People in every town like green tea in the morning.",
)


def run(tool, *args):
    r = subprocess.run(
        [sys.executable, "-I", str(HERE / tool), *map(str, args)],
        capture_output=True,
        text=True,
    )
    return r.returncode, r.stdout + r.stderr


def _ass_stamp(t):
    return f"0:{int(t // 60):02d}:{t % 60:05.2f}"


def judge(name, code, out, want, missed):
    hit = code != 0 and re.search(want, out)
    print(
        f"{'ok    ' if hit else 'MISSED'} {name}: "
        + (f"stopped ({want})" if hit else f"the fault got through; wanted '{want}'")
    )
    if not hit:
        missed.append(name)


def _check_script_faults(clean, missed):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copy(EX / "minimal_source.txt", tmp)
        code, out = run(
            "build.py", "--check", EX / "minimal.py", tmp / "x.mp4", tmp / "w"
        )
        if code:
            sys.exit("the clean example fails its own checks:\n" + out[-1500:])
        print("ok     clean example passes the pre-speech checks")
        for name, old, new, want in SCRIPT_FAULTS:
            if clean.count(old) != 1:
                sys.exit(
                    f"fault '{name}' no longer fits examples/minimal.py: update selftest.py"
                )
            (tmp / "fault.py").write_text(clean.replace(old, new), encoding="utf-8")
            judge(
                name,
                *run("build.py", "--check", tmp / "fault.py", tmp / "x.mp4", tmp / "w"),
                want,
                missed,
            )


def _check_video_faults(clean, missed):
    video = WORK / "min.mp4"
    code, out = run("build.py", EX / "minimal.py", video, WORK)
    code2, out2 = (
        run("verify.py", EX / "minimal.py", video, WORK) if not code else (1, "")
    )
    if code or code2:
        sys.exit(
            "the clean example does not build and verify:\n" + (out + out2)[-1500:]
        )
    print("ok     clean example builds and verifies")
    subs = (WORK / "subs.ass").read_text(encoding="utf-8")
    pages = (WORK / "pages.txt").read_text()
    en = [x for x in subs.splitlines() if x.startswith("Dialogue") and ",Sub," in x]
    at = [
        [
            sum(
                float(v) * 60 ** (2 - j)
                for j, v in enumerate(x.split(",")[k].split(":"))
            )
            for k in (1, 2)
        ]
        for x in en
    ]
    gap = max(
        range(len(en) - 1), key=lambda i: at[i + 1][0] - at[i][1]
    )  # the practice pause: no subtitle
    quiet = f"Dialogue: 0,{_ass_stamp(at[gap][1] + 0.7)},{_ass_stamp(at[gap + 1][0] - 0.7)},Sub,,0,0,0,,planted"
    longest = en[max(range(len(en)), key=lambda i: at[i][1] - at[i][0])]
    long = re.findall(r"duration (\d+\.\d{4})\n", pages)
    (WORK / "swap.py").write_text(clean.replace(*SWAP), encoding="utf-8")
    video_faults = [
        (
            "subtitle drawn",
            "subs.ass",
            subs + quiet + "\n",
            EX / "minimal.py",
            r"missing=[1-9]",
        ),
        (
            "subtitle lingers",
            "subs.ass",
            subs.replace(longest + "\n", ""),
            EX / "minimal.py",
            r"lingering=[1-9]",
        ),
        (
            "slide timing",
            "pages.txt",
            pages.replace(long[0], f"{float(long[0]) + 2:.4f}", 1).replace(
                long[1], f"{float(long[1]) - 2:.4f}", 1
            ),
            EX / "minimal.py",
            "timing:",
        ),
        ("speech heard", "subs.ass", subs, WORK / "swap.py", "speech:"),
    ]
    try:
        for name, file, text, script, want in video_faults:
            (WORK / file).write_text(text, encoding="utf-8")
            judge(name, *run("verify.py", script, video, WORK), want, missed)
            (WORK / "subs.ass").write_text(subs, encoding="utf-8")
            (WORK / "pages.txt").write_text(pages)
    finally:
        (WORK / "subs.ass").write_text(subs, encoding="utf-8")
        (WORK / "pages.txt").write_text(pages)
    return len(video_faults)


def main():
    missed, clean = [], (EX / "minimal.py").read_text(encoding="utf-8")
    _check_script_faults(clean, missed)
    if missed:
        sys.exit(
            f"SELFTEST FAILED before any video was built: these faults got through: {missed}"
        )
    total = len(SCRIPT_FAULTS) + _check_video_faults(clean, missed)
    if missed:
        sys.exit(
            f"SELFTEST FAILED: {len(missed)} of {total} planted faults got through: {missed}"
        )
    print(f"selftest passed: {total} planted faults, {total} stopped")


if __name__ == "__main__":
    main()
