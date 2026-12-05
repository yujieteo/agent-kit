#!/usr/bin/env python3
"""Render one explainer video: beamer slides + speech + burned-in subtitles + chapters.

usage (with the Python that has ptts installed): build.py [--check | --audio-only] <script.py> <out.mp4> <work_dir> [voice] [pace]
Every check that needs no speech runs first, in seconds: plan, words, length, citations, layout, colour.
--check stops there. --audio-only stops before the video: it writes audio.wav, audio_<lang>.wav and subs.ass.

A script defines FRAMES, a list of (title, latex_body, [chunks]) or (title, latex_body, [chunks], meta).
- One chunk per overlay: \\pause count + 1 == len(chunks).
- A chunk is "english" or ("english", "中文"), one Chinese sentence (。？！) per English sentence.
  VOICE: "en" (Phonon 31M), "zh" (Qwen3-TTS Serena, pitch ZH_PITCH 1.10), or "zh+en" / "en+zh": each chunk is
  spoken in both languages in that order, the English pass slowed to EN_TEMPO (0.75) for clear pronunciation.
  Both languages show as subtitles, timed to whichever voice speaks. {shown|spoken} works in either language.
- A chunk ending in " ||2.0" (either language) adds that many seconds of silence after it.
- meta = {"serves": [1, 3], "kp": 2, "motion": (chunk, seconds, "out" | "inout"), "own": ["1,200"]}.
  "serves" names PROBLEMS; every frame but the first and last needs it.
  "kp" is the knowledge point (a chapter); its frames must be consecutive and end in practice (a ||pause).
  "motion" eases \\tval from 0 to 1 when that chunk starts; use \\tval in TikZ.
  "own" lists numbers the frame says that you computed or made up, so they are not on the cited slide.
Module values: MINUTES (the length budget at 1x; required), SOURCE (a PDF, or text with form feeds between pages:
a frame that cites "slide 12" or "page 12" may say only numbers found there), PROBLEMS [(question, answer)],
KPS {kp: chapter title}, QUESTIONS {kp: [mastery-drill questions]}, TERMS [allowed long words], TITLE, PRON, ZH_SPEAKER.
Writes out.mp4, and in work_dir: slides.pdf (one page per frame), steps.pdf (one per reveal), sheet*.png, drill.html,
problems.md, answers.md, style.txt.
"""

import array
import colorsys
import hashlib
import importlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from typing import Any

sys.dont_write_bytecode = (
    True  # no __pycache__ next to the scripts or in the delivery folder
)


def load(script, name="video_script"):
    spec = importlib.util.spec_from_file_location(name, script)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {script}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


HERE = pathlib.Path(__file__).resolve().parent
style = load(HERE / "style.py", "style")

RATE_HZ = 24000
FPS = 30
LEAD, TAIL = 0.5, 1.5
SENT_GAP, CHUNK_GAP, LANG_GAP = 0.16, 0.38, 0.6
MAX_CUE = 70  # English subtitle characters on one line in Inter 44 px
MAX_ZH = 34  # Chinese subtitle characters on one line
SAFE_Y = 900  # of 1080: content stays above this line; the subtitles start at y=955 (measured)
# Seconds of speech per character at tempo 1 (a digit counts as 5), fitted to 2,041 sentences of six videos.
EN_RATE, ZH_RATE = 0.0576, 0.233
ONE, TWO, BG = "0D74CE", "CC4E00", "FDFDFC"
HOME = pathlib.Path.home() / ".local/share/video-explainer"
FONTS = HOME / "fonts"
SKILLS = HERE.parents[1]
ZH_PY = HOME / "zh-venv/bin/python"

# Emil Kowalski's curves (skills/review-animations/STANDARDS.md at commit a81dbca).
EASE = {"out": (0.23, 1, 0.32, 1), "inout": (0.77, 0, 0.175, 1)}

PRON = {
    "Galois": "Galwah",
    "Fermat": "Fermah",
    "Fermat's": "Fermah's",
    "Dedekind": "Deddekind",
    "Dedekind's": "Deddekind's",
    "Weber": "Vayber",
    "Dirichlet": "Deereeshlay",
    "Dirichlet's": "Deereeshlay's",
    "Hecke": "Hecka",
    "Chebotarev": "Chebotaryoff",
    "Chebotarev's": "Chebotaryoff's",
    "idele": "id-ell",
    "ideles": "id-ells",
    "idelic": "id-ellic",
    "adele": "ah-dell",
    "adeles": "ah-dells",
    "adelic": "ah-dellic",
    "Poisson": "Pwasson",
    "Milne": "Miln",
    "Milne's": "Miln's",
    "Ramanujan": "Ramanoojan",
    "Ramanujan's": "Ramanoojan's",
    "Eisenstein": "Eyesenstine",
    "Deligne": "Deleen",
    "Eichler": "Eyekler",
    "Jacobi": "Yacobi",
    "Jacobi's": "Yacobi's",
    "Zagier": "Zagyay",
    "Zagier's": "Zagyay's",
    "Petersson": "Peterson",
    "Satake": "Satahkay",
    "Mellin": "Melleen",
    "Kuga": "Koogah",
    "Sato": "Sahtoh",
    "Brauer": "Brower",
    "Euler": "Oiler",
    "Kronecker": "Kroneker",
    "Weil": "Vay",
    "Weyl": "Vile",
    "Jacquet": "Zhakay",
    "Lafforgue": "Lafforg",
    "Taibi": "Ta-eebee",
    "Kaletha": "Kaletta",
    "Shalika": "Shaleeka",
    "Henniart": "Enyar",
    "Delorme": "Delorm",
    "Wintenberger": "Vintenberger",
    "Maass": "Mahss",
}

SUB_SAFE = {
    "𝔭": "p",
    "𝔓": "P",
    "𝔪": "m",
    "ℚ": "Q",
    "ℤ": "Z",
    "Ẑ": "Z-hat",
    "ζ": "zeta",
    "Γ": "Gamma",
}

MARK = re.compile(r"\{([^|{}]*)\|([^{}]*)\}")
PAUSE = re.compile(r"\s*\|\|([\d.]+)\s*$")
EN_SPLIT = re.compile(r"(?<=[.?!])\s+")
ZH_SPLIT = re.compile(r"(?<=[。？！])")


def mask(s):
    table = []

    def sub(m):
        table.append((m.group(1), m.group(2)))
        return chr(0xE000 + len(table) - 1)

    return MARK.sub(sub, s), table


def render(s, table, idx):
    return re.sub(r"[\ue000-\uf8ff]", lambda m: table[ord(m.group()) - 0xE000][idx], s)


def unpause(s):
    return PAUSE.sub("", s or "")


def shown(chunk, lang=0):
    """The subtitle form of one language of a chunk, without the pause marker."""
    s = chunk[lang] if isinstance(chunk, tuple) else (chunk if lang == 0 else "")
    m, table = mask(unpause(s))
    return render(m, table, 0)


def spoken(s, table):
    out = render(s, table, 1)
    for k, v in PRON.items():
        out = re.sub(rf"\b{re.escape(k)}\b", v, out)
    return out


def cue_split(s, table):
    full = render(s, table, 0)
    if len(full) <= MAX_CUE:
        return [s]
    best, best_score = None, 1e9
    for i, c in enumerate(s):
        if c != " " or not 0 < i < len(s) - 1:
            continue
        left = len(render(s[:i], table, 0))
        score = abs(left - len(full) / 2)
        if s[i - 1] in ",;:":
            score -= 14
        if score < best_score:
            best, best_score = i, score
    if best is None:
        return [s]
    return cue_split(s[:best], table) + cue_split(s[best + 1 :], table)


def zh_split(s):
    """Split a Chinese sentence at the comma nearest its middle until each piece fits one line."""
    if len(s) <= MAX_ZH:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "，、；："] or [len(s) // 2]
    i = min(cuts, key=lambda k: abs(k - len(s) / 2))
    return zh_split(s[:i]) + zh_split(s[i:])


def bezier(x1, y1, x2, y2):
    def at(t, a, b):
        return 3 * a * t * (1 - t) ** 2 + 3 * b * t * t * (1 - t) + t**3

    def f(x):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if at(mid, x1, x2) < x else (lo, mid)
        return at((lo + hi) / 2, y1, y2)

    return f


FLAGGED = []


def clean_pcm(a):
    """float32 mono -> 16-bit PCM with edge silence trimmed; also returns the longest inner pause."""
    env = [max(abs(x) for x in a[i : i + 240]) for i in range(0, len(a), 240)]
    on = [i for i, e in enumerate(env) if e > 0.012]
    if not on:
        return b"", 0.0
    first, last = on[0], on[-1]
    gap = max((q - p for p, q in zip(on, on[1:])), default=0) * 0.01
    # Keep 100 ms before the first loud block: soft onsets (m, t, g) sit under the threshold.
    seg = list(a[max(0, first * 240 - 2400) : min(len(a), (last + 1) * 240 + 960)])
    n = min(480, len(seg))
    for i in range(n):
        seg[-1 - i] *= i / n
    samples = array.array("h", (max(-32767, min(32767, int(x * 32767))) for x in seg))
    return samples.tobytes(), gap


def zh_weight(text):
    return (
        len(re.findall(r"[\u4e00-\u9fff]", text))
        + 0.35 * len(re.findall(r"[A-Za-z]", text))
        + 0.8 * len(re.findall(r"\d", text))
    )


def badness(text, pcm, gap, zh):
    sec = len(pcm) / 2 / RATE_HZ
    if zh:
        per = sec / max(1, zh_weight(text))
        return max(0, per - 0.45) * 50 + max(0, 0.12 - per) * 50 + max(0, gap - 1.2)
    weight = (
        len(text)
        + 5 * sum(c.isdigit() for c in text)
        + 4 * len(re.findall(r"\b[A-Za-z]\b", text))
    )
    per = sec / max(1, weight)
    if len(text) < 16:
        return max(0, gap - 0.9)
    return max(0, per - 0.135) * 100 + max(0, 0.04 - per) * 100 + max(0, gap - 0.9)


_tts = None


def retune(pcm, tempo=1.0, pitch=1.0):
    """Change speed and pitch independently: tempo 0.75 is 25% slower; pitch 1.1 is about 10% higher."""
    if (tempo, pitch) == (1.0, 1.0) or not pcm:
        return pcm
    chain = (
        f"asetrate={RATE_HZ * pitch:.0f},aresample={RATE_HZ},atempo={tempo / pitch:.4f}"
    )
    return subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(RATE_HZ),
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            chain,
            "-f",
            "s16le",
            "-",
        ],
        input=pcm,
        capture_output=True,
        check=True,
    ).stdout


def _get_en_tts(voice, pace):
    global _tts
    if _tts is None:
        ptts = importlib.import_module("ptts")

        _tts = ptts.TTS(
            "hf://gradium/phonon-31m-en",
            lang="en",
            voice=voice,
            conditions={"duration_delta": str(pace)},
        )
    return _tts


def _synth_en_sentence(text, voice, pace, tempo):
    tts = _get_en_tts(voice, pace)
    best, best_bad = None, 1e9
    for attempt in range(4):
        pcm, gap = clean_pcm(tts.synth(text, seed=4242424242424242 + attempt))
        bad = badness(text, pcm, gap, False)
        if bad < best_bad:
            best, best_bad = pcm, bad
        if bad == 0:
            break
    if best_bad > 0:
        FLAGGED.append(text)
    return retune(best, tempo)


def synth_en(texts, cache, voice, pace, tempo=1.0):
    out = {}
    for text in texts:
        h = hashlib.sha1(
            f"phonon-31m-en|f32|onset100|{voice}|{pace}|{tempo}|{text}".encode()
        ).hexdigest()[:20]
        f = cache / f"{h}.pcm"
        if not f.exists():
            f.write_bytes(_synth_en_sentence(text, voice, pace, tempo))
        out[text] = f.read_bytes()
    return out


def _score_qwen_round(jobs, is_zh, best):
    again = []
    for job in jobs:
        raw = array.array("f")
        raw.frombytes(pathlib.Path(job["out"]).read_bytes())
        pcm, gap = clean_pcm(raw)
        bad = badness(job["text"], pcm, gap, is_zh)
        if job["text"] not in best or bad < best[job["text"]][1]:
            best[job["text"]] = (pcm, bad)
        if bad > 0:
            again.append(job["text"])
    return again


def synth_qwen(texts, cache, speaker, language="Chinese", tempo=1.0, pitch=1.0):
    """Batch Qwen3-TTS speech: one model load per round, up to 3 seeds for outliers."""
    tag = (
        ""
        if (language, tempo, pitch) == ("Chinese", 1.0, 1.0)
        else f"|{language}|{tempo}|{pitch}"
    )
    key = {
        t: cache
        / (
            hashlib.sha1(f"qwen3-0.6b-cv|{speaker}{tag}|{t}".encode()).hexdigest()[:20]
            + ".pcm"
        )
        for t in texts
    }
    todo = [t for t in dict.fromkeys(texts) if not key[t].exists()]
    best = {}
    for attempt in range(3):
        if not todo:
            break
        jobs = [
            {"text": t, "out": str(cache / f"raw{i}.f32"), "attempt": attempt}
            for i, t in enumerate(todo)
        ]
        spec = cache / "jobs.json"
        spec.write_text(
            json.dumps(
                {"speaker": speaker, "language": language, "jobs": jobs},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(
            f"{language} speech ({speaker}): {len(todo)} sentences, round {attempt + 1}",
            flush=True,
        )
        subprocess.run(
            [str(ZH_PY), "-I", str(HERE / "zh_tts.py"), str(spec)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        todo = _score_qwen_round(jobs, language == "Chinese", best)
    for t, (pcm, bad) in best.items():
        if bad > 0:
            FLAGGED.append(t)
        key[t].write_bytes(retune(pcm, tempo, pitch))
    return {t: key[t].read_bytes() for t in texts}


def silence(sec):
    return b"\0\0" * int(sec * RATE_HZ)


def ts(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


PREAMBLE = r"""\PassOptionsToPackage{fleqn}{amsmath}
\documentclass[aspectratio=169,11pt@@MODE@@]{beamer}
\usepackage[no-math]{fontspec}
\usepackage{xeCJK}
\setsansfont{Inter}[Path=@@FONTS@@/,Extension=.ttf,UprightFont=*-Regular,BoldFont=*-SemiBold,ItalicFont=*-Regular,ItalicFeatures={FakeSlant=0.2},BoldItalicFont=*-SemiBold,BoldItalicFeatures={FakeSlant=0.2}]
\setCJKsansfont{Hiragino Sans GB}\setCJKmainfont{Hiragino Sans GB}
\usepackage{amsmath,amssymb,tikz,colortbl}
\usetikzlibrary{calc}
\usefonttheme[onlymath]{serif}
\setlength{\mathindent}{0pt}
\setbeamertemplate{navigation symbols}{}
\setbeamersize{text margin left=1.3cm,text margin right=1.3cm}
% Tokens from teoyujie.org/style.css. Two hues only, each with one meaning per video.
\definecolor{bg}{HTML}{@@BG@@}\definecolor{ink}{HTML}{21201C}\definecolor{dim}{HTML}{63635E}
\definecolor{chip}{HTML}{F9F9F8}\definecolor{line}{HTML}{E9E9E7}\definecolor{rule}{HTML}{@@TWO@@}
\definecolor{one}{HTML}{@@ONE@@}\definecolor{two}{HTML}{@@TWO@@}
\arrayrulecolor{line}
\setbeamercolor{background canvas}{bg=bg}
\setbeamercolor{normal text}{fg=ink,bg=bg}
\setbeamercolor{frametitle}{fg=ink,bg=bg}
\setbeamercolor{title}{fg=ink}
\setbeamercolor{itemize item}{fg=dim}
\setbeamertemplate{itemize items}{\textcolor{dim}{--}}
\setbeamerfont{frametitle}{size=\normalsize,series=\bfseries}
\setbeamertemplate{frametitle}{\vspace{0.55cm}\insertframetitle\par\vspace{0.1cm}}
\def\Z{\mathbb{Z}}\def\Q{\mathbb{Q}}\def\R{\mathbb{R}}\def\C{\mathbb{C}}\def\F{\mathbb{F}}
\def\Ad{\mathbb{A}}\def\OO{\mathcal{O}}
\def\fp{\mathfrak{p}}\def\fq{\mathfrak{q}}\def\fP{\mathfrak{P}}\def\fm{\mathfrak{m}}
\DeclareMathOperator{\Gal}{Gal}\DeclareMathOperator{\Frob}{Frob}
\DeclareMathOperator{\Cl}{Cl}\DeclareMathOperator{\Art}{Art}
\newcommand{\hl}[1]{\ifmmode\mbox{\boldmath\bfseries$\displaystyle #1$}\else{\boldmath\bfseries #1}\fi}
\newcommand{\one}[1]{\textcolor{one}{#1}}
\newcommand{\two}[1]{\textcolor{two}{#1}}
\newcommand{\zh}[1]{{\color{dim}#1}}
\newcommand{\summary}[1]{\par\noindent\tikz\node[fill=chip,draw=line,line width=.1mm,rounded corners=.5mm,inner xsep=1.7mm,inner ysep=1.5mm,text width=\dimexpr\linewidth-3.6mm\relax]{#1};\par}
\newcommand{\quoteline}[1]{\par\noindent\tikz{\node[inner sep=0pt,inner xsep=1.7mm,text width=\dimexpr\linewidth-3.6mm\relax](q){\bfseries #1};\draw[rule,line width=.25mm](q.north west)--(q.south west);}\par}
\newcommand{\dimtxt}[1]{\ifmmode\text{\textcolor{dim}{#1}}\else\textcolor{dim}{#1}\fi}
% A card: white, rounded, hairline edge, as .frame on the site.
\tikzset{card/.style={fill=white,draw=line,rounded corners=1mm,line width=.1mm}}
% Line icons, 1 em square, round caps (\icon[colour]{name}).
\tikzset{ico/.style={line width=0.32mm,line cap=round,line join=round}}
\expandafter\def\csname ic@plane\endcsname{\draw (0,.45)--(1,.92)--(.58,0)--(.45,.45)--cycle;\draw (.45,.45)--(1,.92);}
\expandafter\def\csname ic@cart\endcsname{\draw (0,.85)--(.16,.85)--(.32,.3)--(.9,.3)--(1,.68)--(.22,.68);\fill (.38,.08) circle (.075) (.84,.08) circle (.075);}
\expandafter\def\csname ic@phone\endcsname{\draw[rounded corners=.12em] (.24,0) rectangle (.76,1);\fill (.5,.13) circle (.05);}
\expandafter\def\csname ic@sun\endcsname{\draw (.5,.5) circle (.2);\foreach \a in {0,45,...,315}\draw ({.5+.31*cos(\a)},{.5+.31*sin(\a)})--({.5+.47*cos(\a)},{.5+.47*sin(\a)});}
\expandafter\def\csname ic@coins\endcsname{\foreach \y in {.12,.42,.72}\draw (.5,\y) ellipse (.4 and .13);}
\expandafter\def\csname ic@person\endcsname{\draw (.5,.78) circle (.18);\draw (.12,0) .. controls (.12,.5) and (.88,.5) .. (.88,0);}
\expandafter\def\csname ic@family\endcsname{\draw (.32,.8) circle (.16);\draw (0,0) .. controls (0,.48) and (.64,.48) .. (.64,0);\draw (.8,.5) circle (.11);\draw (.6,0) .. controls (.6,.3) and (1,.3) .. (1,0);}
\expandafter\def\csname ic@block\endcsname{\draw (.18,0) rectangle (.82,1);\foreach \x in {.36,.64}\foreach \y in {.2,.45,.7}\fill (\x,\y) circle (.045);}
\expandafter\def\csname ic@clinic\endcsname{\draw[rounded corners=.12em] (.05,.05) rectangle (.95,.95);\draw (.5,.27)--(.5,.73) (.27,.5)--(.73,.5);}
\expandafter\def\csname ic@system\endcsname{\draw (.05,.68)--(.5,.95)--(.95,.68)--cycle;\draw (.05,.04)--(.95,.04);\foreach \x in {.22,.5,.78}\draw (\x,.14)--(\x,.58);}
\expandafter\def\csname ic@thermo\endcsname{\draw (.5,.18) circle (.16);\draw (.42,.31)--(.42,.9) arc (180:0:.08)--(.58,.31);\fill (.5,.18) circle (.07);}
\expandafter\def\csname ic@virus\endcsname{\draw (.5,.5) circle (.24);\foreach \a in {0,60,...,300}{\draw ({.5+.24*cos(\a)},{.5+.24*sin(\a)})--({.5+.38*cos(\a)},{.5+.38*sin(\a)});\fill ({.5+.43*cos(\a)},{.5+.43*sin(\a)}) circle (.05);}}
\expandafter\def\csname ic@globe\endcsname{\draw (.5,.5) circle (.45);\draw (.05,.5)--(.95,.5);\draw (.5,.05) .. controls (.25,.3) and (.25,.7) .. (.5,.95);\draw (.5,.05) .. controls (.75,.3) and (.75,.7) .. (.5,.95);}
\newcommand{\icon}[2][dim]{\tikz[baseline=-.1em,x=1em,y=1em,ico,draw=#1,fill=#1]{\path (0,0) rectangle (1,1);\csname ic@#2\endcsname}}
@@SPINE@@
\makeatletter
\newcommand{\tvalafter}[1]{\ifnum\beamer@slideinframe>#1 1\else 0\fi}
\makeatother
\def\tval{1}
\begin{document}
"""


SPINE = []  # the script's SPINE: 2 to 4 short labels for \spinebar{n}, one per part of the spine


def spinebar_tex(labels):
    """The spine bar, top right on every frame of a video that has one: \\spinebar{n} marks label n in \\two."""
    if not labels:
        return "\\newcommand{\\spinebar}[1]{}"
    sep = "\\textcolor{line}{\\ \\,/\\ \\,}%\n"
    items = sep.join(
        f"\\ifnum#1={i} \\two{{\\textbf{{{t}}}}}\\else\\textcolor{{dim}}{{{t}}}\\fi"
        for i, t in enumerate(labels, 1)
    )
    return (
        "\\newcommand{\\spinebar}[1]{\\begin{tikzpicture}[remember picture,overlay]\n"
        "\\node[anchor=north east,inner sep=0pt] at ([xshift=-1.3cm,yshift=-0.62cm]current page.north east)\n"
        f"{{{items}}};\n\\end{{tikzpicture}}\\ignorespaces}}"
    )


def preamble(mode=""):
    return (
        PREAMBLE.replace("@@MODE@@", mode)
        .replace("@@FONTS@@", str(FONTS))
        .replace("@@BG@@", BG)
        .replace("@@ONE@@", ONE)
        .replace("@@TWO@@", TWO)
        .replace("@@SPINE@@", spinebar_tex(SPINE))
    )


def frame_tex(title, body, tval, only=""):
    head = f"{{{title}}}" if title else ""
    return f"\\begin{{frame}}{only}[t]{head}\n\\def\\tval{{{tval}}}\n{body}\n\\end{{frame}}\n"


def latex(work, name, text):
    (work / f"{name}.tex").write_text(text, encoding="utf-8")
    stdout = ""
    for _ in range(2):
        r = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
            cwd=work,
            capture_output=True,
            text=True,
            errors="replace",
        )
        if r.returncode:
            sys.exit(r.stdout[-3000:])
        stdout = r.stdout
    log = (work / f"{name}.log").read_text(errors="replace")
    lost = sorted(set(re.findall(r"Missing character: There is no (.)", log)))
    if lost:
        sys.exit(f"{name}: glyphs missing from the font: {lost}")
    return stdout


def pngs(work, pdf, prefix):
    for p in work.glob(f"{prefix}-*.png"):
        p.unlink()
    subprocess.run(
        ["pdftoppm", "-png", "-scale-to-x", "1920", "-scale-to-y", "1080", pdf, prefix],
        cwd=work,
        check=True,
    )
    return sorted(work.glob(f"{prefix}-*.png"))


def meta(f):
    return f[3] if len(f) > 3 else {}


def check_spine(mod):
    labels = list(getattr(mod, "SPINE", []))
    used = [
        (i, f[0], int(n))
        for i, f in enumerate(mod.FRAMES)
        for n in re.findall(r"\\spinebar\{(\d+)\}", f[1])
    ]
    if labels and not 2 <= len(labels) <= 4:
        sys.exit(f"SPINE has {len(labels)} labels: use 2 to 4 short ones")
    if labels and sum(len(re.sub(r"\\\w+|[{}]", "", t)) for t in labels) > 32:
        sys.exit(
            "SPINE labels are too long for the top-right bar: keep them under 32 characters in all"
        )
    for i, title, n in used:
        if not labels:
            sys.exit(
                f"frame {i} ({title}) uses \\spinebar but the script defines no SPINE = [labels]"
            )
        if not 1 <= n <= len(labels):
            sys.exit(
                f"frame {i} ({title}): \\spinebar{{{n}}}, but SPINE has {len(labels)} labels"
            )
    return labels


def _check_serves(frames, probs):
    n = len(frames)
    for i, f in enumerate(frames):
        serves = meta(f).get("serves", [])
        if any(not 1 <= s <= len(probs) for s in serves):
            sys.exit(
                f"frame {i} ({f[0]}): serves {serves}, but there are {len(probs)} problems"
            )
        if 0 < i < n - 1 and not serves:
            sys.exit(
                f"frame {i} ({f[0]}) serves no target problem: cut it or name the problem"
            )
    hit = {s for f in frames for s in meta(f).get("serves", [])}
    if len(hit) < len(probs):
        sys.exit(
            f"no frame serves problem(s) {sorted(set(range(1, len(probs) + 1)) - hit)}"
        )


def _check_kps(frames):
    seen, prev = set(), None
    for f in frames:
        k = meta(f).get("kp")
        if k is not None and k != prev and k in seen:
            sys.exit(f"knowledge point {k} is split: its frames must be consecutive")
        if k is not None:
            seen.add(k)
        prev = k
    # Active learning: every knowledge point ends in practice, a chunk with a pause for the viewer's answer.
    for k in seen:
        practice = [
            c
            for f in frames
            if meta(f).get("kp") == k
            for c in f[2]
            if any(PAUSE.search(x or "") for x in (c if isinstance(c, tuple) else (c,)))
        ]
        if not practice:
            sys.exit(
                f"knowledge point {k} has no practice: add a question chunk ending in ' ||3'"
            )


def check_plan(mod):
    probs = getattr(mod, "PROBLEMS", None)
    if not probs:
        print("NO PROBLEMS defined: target-problem check skipped")
    else:
        _check_serves(mod.FRAMES, probs)
    _check_kps(mod.FRAMES)


CITE = re.compile(
    r"(?:slides?|pages?|pp?\.)\s*(\d+(?:\s*(?:,|and|to|--?|–)\s*\d+)*)", re.I
)


def _strip_thousands(s):
    return re.sub(r"(?<=\d),(?=\d{3})", "", s)


def _cited_pages(body):
    cited = []
    for m in CITE.finditer(body):
        parts = re.findall(r"\d+|to|-+|–", m.group(1))
        for j, x in enumerate(parts):
            if not x.isdigit():
                continue
            lo = (
                int(parts[j - 2]) + 1
                if j > 1 and not parts[j - 1].isdigit()
                else int(x)
            )
            cited += range(lo, int(x) + 1)
    return cited


def check_sources(mod):
    """A frame that cites slides or pages may say only numbers those pages hold, or numbers it lists as 'own'."""
    src = getattr(mod, "SOURCE", None)
    if not src:
        print("NO SOURCE defined: citation check skipped")
        return
    p = (
        pathlib.Path(mod.__file__).parent / src
    )  # next to the script, or an absolute path
    text = (
        p.read_text(errors="replace")
        if p.suffix == ".txt"
        else subprocess.run(
            ["pdftotext", "-layout", str(p), "-"],
            capture_output=True,
            text=True,
            errors="replace",
            check=True,
        ).stdout
    )
    pages, bad = [_strip_thousands(t) for t in text.split("\f")], []
    for i, f in enumerate(mod.FRAMES):
        cited = _cited_pages(f[1])
        if any(not 1 <= n <= len(pages) for n in cited):
            sys.exit(
                f"frame {i} ({f[0]}): cites {cited}, but {p.name} has {len(pages)} pages"
            )
        have = " ".join(pages[n - 1] for n in cited)
        own = {_strip_thousands(str(x)) for x in meta(f).get("own", [])}
        said = {
            _strip_thousands(n)
            for c in f[2]
            for n in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", CITE.sub("", shown(c)))
        }
        lost = sorted(
            n
            for n in said
            if len(n) > 1
            and n not in own
            and not re.search(rf"(?<![\d.]){re.escape(n)}(?!\d)", have)
        )
        if cited and lost:
            bad.append(
                f"frame {i} ({f[0]}): {lost} not on cited page(s) {sorted(set(cited))} of {p.name}"
            )
    if bad:
        sys.exit(
            "\n".join(bad)
            + "\nfix the citation, or list numbers you computed in that frame's meta 'own'"
        )


def forecast(plan, order, en_tempo, en_gap):
    """Seconds of video, before any speech exists: measured speaking rates plus the fixed gaps and pauses."""
    t = LEAD + TAIL
    for extra, en_s, en_t, zh_s, zh_t in plan:
        for lang in order:
            if lang == "zh":
                t += ZH_RATE * sum(
                    zh_weight(spoken(s, zh_t)) for s in zh_s
                ) + SENT_GAP * (len(zh_s) - 1)
            else:
                t += EN_RATE / en_tempo * sum(
                    len(x) + 4 * sum(c.isdigit() for c in x)
                    for x in (spoken(s, en_t) for s in en_s)
                ) + en_gap * (len(en_s) - 1)
        t += LANG_GAP * (len(order) - 1) + CHUNK_GAP + extra
    return t


def sheets(work, finals):
    """Contact sheets of every frame in its final state; the red line is SAFE_Y."""
    d = work / "lasts"
    d.mkdir(exist_ok=True)
    for f in list(d.glob("*.png")) + list(work.glob("sheet*.png")):
        f.unlink()
    for i, p in enumerate(finals):
        (d / f"{i:02d}.png").symlink_to(p)
    for s in range((len(finals) + 11) // 12):
        rows = -(-min(12, len(finals) - 12 * s) // 3)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-framerate",
                "1",
                "-start_number",
                str(12 * s),
                "-i",
                str(d / "%02d.png"),
                "-vf",
                f"drawbox=x=0:y={SAFE_Y}:w=1920:h=4:color=red@0.9:t=fill,scale=640:-1,tile=3x{rows}",
                "-frames:v",
                "1",
                str(work / f"sheet{s + 1}.png"),
            ],
            check=True,
        )


def _has_stray_colour(raw, hues):
    stray = 0
    for j in range(0, len(raw), 3):
        r, gr, b = raw[j], raw[j + 1], raw[j + 2]
        if max(r, gr, b) - min(r, gr, b) < 64:
            continue
        h = colorsys.rgb_to_hsv(r / 255, gr / 255, b / 255)[0]
        stray += all(min(abs(h - x), 1 - abs(h - x)) >= 0.05 for x in hues)
    return stray > 20


def check_pages(work, where, finals):
    """Layout and colour, on the rendered pages: nothing below SAFE_Y, and no hue but the two tokens."""
    for p in work.glob("chk-*.ppm"):
        p.unlink()
    subprocess.run(
        ["pdftoppm", "-scale-to-x", "480", "-scale-to-y", "270", "steps.pdf", "chk"],
        cwd=work,
        check=True,
    )
    hues = [
        colorsys.rgb_to_hsv(*(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)))[0]
        for h in (ONE, TWO)
    ]
    low, bad = {}, []
    for g, p in enumerate(sorted(work.glob("chk-*.ppm"))):
        raw = p.read_bytes().split(b"\n", 3)[3]
        n, k, title = where[g]
        if min(raw[SAFE_Y // 4 * 480 * 3 :]) < 224:
            low.setdefault(f"frame {n} ({title})", []).append(str(k + 1))
        if g in finals and _has_stray_colour(raw, hues):
            bad.append(
                f"frame {n} ({title}): a colour off the two-hue palette: use \\one, \\two, ink or gray"
            )
        p.unlink()
    bad += [
        f"{f}: content below y={SAFE_Y} runs into the subtitles (step {', '.join(k)})"
        for f, k in low.items()
    ]
    if bad:
        sys.exit("\n".join(bad) + f"\nlook at sheet*.png in {work}")


ASS_HEADER = [
    "[Script Info]",
    "ScriptType: v4.00+",
    "PlayResX: 1920",
    "PlayResY: 1080",
    "WrapStyle: 2",
    "",
    "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
    "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
    "Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Sub,Inter Variable,44,&H001C2021,&H001C2021,&H00FCFDFD,&H00FCFDFD,"
    "0,0,0,0,100,100,0,0,1,0,0,2,110,110,30,1",
    "Style: Zh,Hiragino Sans GB,40,&H001C2021,&H001C2021,&H00FCFDFD,&H00FCFDFD,"
    "0,0,0,0,100,100,0,0,1,0,0,2,110,110,88,1",
    "",
    "[Events]",
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]


@dataclass(frozen=True)
class VoiceConfig:
    order: list[str]
    en_tempo: float
    en_gap: float
    en_qwen: str | None
    voice: str
    rate: float


@dataclass(frozen=True)
class BuildEnv:
    mod: Any
    work: pathlib.Path
    out: pathlib.Path
    cache: pathlib.Path
    voice: VoiceConfig


@dataclass(frozen=True)
class FrameBundle:
    deck: list[str]
    hand: list[str]
    chunks: list[tuple[str, str | None]]
    motions: list[tuple[Any, ...]]
    fstart: list[int]
    where: list[tuple[int, int, str]]


@dataclass(frozen=True)
class ScriptPlan:
    plan: list[tuple[Any, ...]]
    en_all: list[str]
    zh_all: list[str]


@dataclass
class TimelineState:
    audio: bytearray
    track: dict[str, bytearray]
    cues: list[tuple[float, float, str]] = field(default_factory=list)
    zcues: list[tuple[float, float, str]] = field(default_factory=list)
    durs: list[float] = field(default_factory=list)
    starts: list[float] = field(default_factory=list)
    word_total: int = 0
    t: float = LEAD


@dataclass(frozen=True)
class PassContext:
    pcm_of: dict[str, dict[str, bytes]]
    en_gap: float
    state: TimelineState


def _parse_args(argv):
    flags = {a for a in argv if a in ("--check", "--audio-only")}
    args = [a for a in argv if a not in flags]
    check_only, audio_only = "--check" in flags, "--audio-only" in flags
    script, out_arg, work_arg = args[0:3]
    voice = args[3] if len(args) > 3 else "Easton"
    rate = float(args[4]) if len(args) > 4 else 0.2
    work = pathlib.Path(work_arg).resolve()
    out = pathlib.Path(out_arg).resolve()
    return check_only, audio_only, script, out, work, voice, rate


def _voice_config(mod, voice, rate):
    order = getattr(mod, "VOICE", "en").split(
        "+"
    )  # "en", "zh", "zh+en" or "en+zh": passes per chunk
    if any(v not in ("en", "zh") for v in order):
        sys.exit(f"VOICE must be en, zh, zh+en or en+zh, not {mod.VOICE}")
    dual = len(order) == 2
    # In two-language mode the English pass is for pronunciation: slower, with longer gaps (EN_TEMPO, EN_GAP).
    en_tempo = getattr(mod, "EN_TEMPO", 0.75 if dual else 1.0)
    en_gap = getattr(mod, "EN_GAP", 0.4 if dual else SENT_GAP)
    en_qwen = getattr(
        mod, "EN_SPEAKER", None
    )  # a Qwen3 English speaker ("Aiden") instead of Phonon
    return VoiceConfig(order, en_tempo, en_gap, en_qwen, voice, rate)


def _collect_frames(frames, zh_voice, voice_name):
    deck, hand = [preamble()], [preamble(",handout")]
    chunks, motions, fstart, where = [], [], [], []
    for n, f in enumerate(frames):
        title, body, cs = f[:3]
        want = body.count(r"\pause") + 1
        if want != len(cs):
            sys.exit(f"frame {n} ({title}): {want} overlays but {len(cs)} chunks")
        mo = meta(f).get("motion")
        if mo:
            k, sec, ease = mo
            if ease not in EASE or not 0 <= k < want:
                sys.exit(f"frame {n}: bad motion {mo}")
            motions.append((n, len(chunks) + k, k, sec, ease, title, body))
        deck.append(frame_tex(title, body, f"\\tvalafter{{{mo[0]}}}" if mo else "1"))
        hand.append(frame_tex(title, body, "1"))
        fstart.append(len(chunks))
        where += [(n, k, title or "Title") for k in range(want)]
        chunks += [c if isinstance(c, tuple) else (c, None) for c in cs]
    deck.append(r"\end{document}")
    hand.append(r"\end{document}")
    if zh_voice and any(zh is None for _, zh in chunks):
        sys.exit(f"VOICE = '{voice_name}' needs a Chinese text in every chunk")
    return FrameBundle(deck, hand, chunks, motions, fstart, where)


def _build_plan(chunks):
    plan, en_all, zh_all = [], [], []
    for i, (en, zh) in enumerate(chunks):
        extra = max(
            [float(m.group(1)) for m in (PAUSE.search(en), PAUSE.search(zh or "")) if m]
            or [0.0]
        )
        en_m, en_t = mask(unpause(en).strip())
        en_s = EN_SPLIT.split(en_m)
        zh_s, zh_t = None, None
        if zh:
            zh_m, zh_t = mask(unpause(zh).strip())
            zh_s = [s for s in ZH_SPLIT.split(zh_m) if s.strip()]
            if len(zh_s) != len(en_s):
                sys.exit(
                    f"chunk {i}: {len(en_s)} English sentences but {len(zh_s)} Chinese:\n{en}\n{zh}"
                )
            zh_all += [render(s, zh_t, 0) for s in zh_s]
        en_all += [render(s, en_t, 0) for s in en_s]
        stray = [
            c
            for c in "".join(en_all[-len(en_s) :])
            if ord(c) > 127 and c not in "√−×²" and c not in SUB_SAFE
        ]
        if stray:
            sys.exit(f"chunk {i}: unsafe subtitle glyphs {stray}: {en}")
        plan.append((extra, en_s, en_t, zh_s, zh_t))
    return ScriptPlan(plan, en_all, zh_all)


def _check_style_and_budget(env, script_plan):
    line, details, errors = style.report(
        script_plan.en_all, script_plan.zh_all, getattr(env.mod, "TERMS", [])
    )
    (env.work / "style.txt").write_text(
        "\n".join(errors + details) + "\n", encoding="utf-8"
    )
    print(line)
    if errors:
        sys.exit("\n".join(errors))

    # Stop before synthesizing speech if the script has no budget or runs over MINUTES.
    budget = getattr(env.mod, "MINUTES", None)
    sec = forecast(
        script_plan.plan, env.voice.order, env.voice.en_tempo, env.voice.en_gap
    )
    if not budget:
        sys.exit(
            f"set MINUTES, the length budget at 1x: this script runs about {sec / 60:.1f} min"
        )
    print(
        f"length: about {sec / 60:.1f} min at 1x ({sec / 120:.1f} at 2x); budget {budget}"
    )
    if sec > budget * 60 * 1.05:
        sys.exit(
            f"about {sec / 60:.1f} min is over MINUTES = {budget}: cut about "
            f"{(sec / 60 - budget) / (sec / 60) * 100:.0f}% of the narration, or raise the budget on purpose"
        )


def _render_slides(work, bundle):
    log = latex(
        work, "steps", "".join(bundle.deck)
    )  # one page per reveal: the video frames
    bad = re.findall(r"Overfull \\[vh]box \(([\d.]+)pt too \w+\)", log)
    if bad:
        print("overfull boxes (pt):", bad)
    latex(
        work, "slides", "".join(bundle.hand)
    )  # one page per frame, final state: the slides to deliver
    pages = pngs(work, "steps.pdf", "p")
    if len(pages) != len(bundle.chunks):
        sys.exit(f"{len(pages)} pages vs {len(bundle.chunks)} chunks")
    finals = [g - 1 for g in bundle.fstart[1:] + [len(bundle.chunks)]]
    sheets(work, [pages[g] for g in finals])
    check_pages(work, bundle.where, set(finals))
    return pages


def _render_motions(work, motions):
    mframes = {}
    for n, g, k, sec, ease, title, body in motions:
        steps = max(2, round(sec * FPS))
        f = bezier(*EASE[ease])
        doc = [preamble()] + [
            frame_tex(title, body, f"{f(i / (steps - 1)):.4f}", f"<{k + 1}>")
            for i in range(steps)
        ]
        name = f"m{n:02d}"
        latex(work, name, "".join(doc) + r"\end{document}")
        mframes[g] = pngs(work, f"{name}.pdf", name)
        if len(mframes[g]) != steps:
            sys.exit(f"frame {n}: motion made {len(mframes[g])} pages, not {steps}")
    return mframes


def _synthesize_speech(env, plan):
    pcm_of = {}
    v = env.voice
    if "zh" in v.order:
        zh_say = [spoken(s, zt) for _, _, _, zs, zt in plan for s in zs]
        # Serena ("warm, gentle"), pitched about 10% higher: the owner's choice on 2026-11-13.
        pcm_of["zh"] = synth_qwen(
            zh_say,
            env.cache,
            getattr(env.mod, "ZH_SPEAKER", "Serena"),
            "Chinese",
            1.0,
            getattr(env.mod, "ZH_PITCH", 1.10),
        )
    if "en" in v.order:
        en_say = [spoken(s, et) for _, es, et, _, _ in plan for s in es]
        pcm_of["en"] = (
            synth_qwen(en_say, env.cache, v.en_qwen, "English", v.en_tempo)
            if v.en_qwen
            else synth_en(en_say, env.cache, v.voice, v.rate, v.en_tempo)
        )
    return pcm_of


def _append_timed_cues(cues, texts, start_t, dur):
    total = sum(len(text) for text in texts)
    cur = start_t
    for text in texts:
        d = dur * len(text) / total
        cues.append((cur, cur + d, text))
        cur += d


def _append_pass(lang, chunk_plan, ctx):
    en_s, en_t, zh_s, zh_t = chunk_plan
    st = ctx.state
    gap_s = ctx.en_gap if lang == "en" else SENT_GAP
    for j, s in enumerate(en_s):
        text = spoken(zh_s[j], zh_t) if lang == "zh" else spoken(s, en_t)
        pcm = ctx.pcm_of[lang][text]
        dur = len(pcm) / 2 / RATE_HZ
        # Both subtitle lines show the same sentence pair, timed to whichever voice speaks it.
        _append_timed_cues(
            st.cues, [render(p, en_t, 0) for p in cue_split(s, en_t)], st.t, dur
        )
        if zh_s:
            _append_timed_cues(
                st.zcues, zh_split(render(zh_s[j], zh_t, 0).strip()), st.t, dur
            )
        st.audio += pcm
        st.track[lang] += pcm + silence(0.3)
        st.t += dur
        if j < len(en_s) - 1:
            st.audio += silence(gap_s)
            st.t += gap_s


def _assemble_timeline(plan, voice_cfg, pcm_of):
    state = TimelineState(
        audio=bytearray(silence(LEAD)),
        track={
            v: bytearray() for v in voice_cfg.order
        },  # each language alone, for the transcript check
    )
    pass_ctx = PassContext(pcm_of, voice_cfg.en_gap, state)
    for i, (extra, en_s, en_t, zh_s, zh_t) in enumerate(plan):
        start = state.t if i else 0.0
        state.starts.append(start)
        state.word_total += sum(len(spoken(s, en_t).split()) for s in en_s)
        chunk_plan = (en_s, en_t, zh_s, zh_t)
        for n_pass, lang in enumerate(voice_cfg.order):
            if n_pass:
                state.audio += silence(LANG_GAP)
                state.t += LANG_GAP
            _append_pass(lang, chunk_plan, pass_ctx)
        gap = CHUNK_GAP + extra
        state.audio += silence(gap)
        state.t += gap
        state.durs.append(state.t - start)
    state.audio += silence(TAIL)
    state.durs[-1] += TAIL
    state.t += TAIL
    return state


def _write_wavs(work, order, timeline):
    for name, data in [("audio", timeline.audio)] + [
        (f"audio_{v}", timeline.track[v]) for v in order
    ]:
        with wave.open(str(work / f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE_HZ)
            w.writeframes(bytes(data))
    (work / "voice.json").write_text(json.dumps(order))


def _write_pages_manifest(work, pages, timeline, mframes):
    windows, lines = [], []
    for g, (p, d) in enumerate(zip(pages, timeline.durs)):
        mf = mframes.get(g, [])
        if not mf:
            lines.append(f"file '{p.name}'\nduration {d:.4f}\n")
            continue
        motion_dur = len(mf) / FPS
        if d < motion_dur + 0.5:
            sys.exit(
                f"chunk {g}: motion of {motion_dur:.1f}s is longer than its narration"
            )
        windows.append((timeline.starts[g], timeline.starts[g] + motion_dur))
        lines += [f"file '{q.name}'\nduration {1 / FPS:.5f}\n" for q in mf]
        lines.append(f"file '{p.name}'\nduration {d - motion_dur:.4f}\n")
    lines.append(f"file '{pages[-1].name}'\n")
    (work / "pages.txt").write_text("".join(lines))
    (work / "motion.json").write_text(json.dumps(windows))


def _write_subtitles(work, cues, zcues):
    ass = list(ASS_HEADER)
    for a, b, text in cues:
        for k, v in SUB_SAFE.items():
            text = text.replace(k, v)
        text = text.replace("{", "(").replace("}", ")")
        ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{text}")
    for a, b, text in zcues:
        ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Zh,,0,0,0,,{text}")
    (work / "subs.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")


def _write_chapters(work, mod, timeline, fstart):
    # Chapters: one per knowledge point, so a viewer can skip a part they already know.
    marks = [(0.0, "Start")]
    kps, prev = getattr(mod, "KPS", {}), None
    for n, f in enumerate(mod.FRAMES):
        k, last = meta(f).get("kp"), n == len(mod.FRAMES) - 1
        if k is not None and k != prev:
            marks.append((timeline.starts[fstart[n]], kps.get(k, f"Part {k}")))
        elif k is None and n and (last or prev is not None):
            marks.append((timeline.starts[fstart[n]], "Recap" if last else "Review"))
        prev = k
    chap = [";FFMETADATA1", f"title={getattr(mod, 'TITLE', 'Video')}"]
    for j, (a, name) in enumerate(marks):
        b = marks[j + 1][0] if j + 1 < len(marks) else timeline.t
        chap += [
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={int(a * 1000)}",
            f"END={int(b * 1000)}",
            "title=" + re.sub(r"[=;#\\\n]", " ", name),
        ]
    (work / "chapters.txt").write_text("\n".join(chap) + "\n", encoding="utf-8")


def _render_video(work, out, total_sec):
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "pages.txt",
            "-i",
            "audio.wav",
            "-i",
            "chapters.txt",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-vf",
            f"fps={FPS},subtitles=subs.ass:fontsdir={FONTS},format=yuv420p",
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-tune",
            "stillimage",
            "-g",
            "150",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            "-t",
            f"{total_sec:.3f}",
            str(out),
        ],
        cwd=work,
        check=True,
    )


def _write_learner_and_drill(work, mod):
    # The learner test: problems.md is the cold pre-test; verify.py builds the packet from the video itself.
    probs = getattr(mod, "PROBLEMS", None) or []
    (work / "problems.md").write_text(
        "# Problems\n\n"
        + "\n".join(f"{i}. {q}" for i, (q, _) in enumerate(probs, 1))
        + "\n",
        encoding="utf-8",
    )
    (work / "answers.md").write_text(
        "\n".join(f"{i}. {a}" for i, (_, a) in enumerate(probs, 1)) + "\n",
        encoding="utf-8",
    )

    title = getattr(mod, "TITLE", "Video")
    qs = getattr(mod, "QUESTIONS", {})
    drill = getattr(mod, "DRILL", None) or [q for k in sorted(qs) for q in qs[k]]
    if not drill:
        return
    bank = work / "drill"
    bank.mkdir(exist_ok=True)
    (bank / "q0.json").write_text(
        json.dumps(drill, ensure_ascii=False, indent=0), encoding="utf-8"
    )
    cfg = {
        "title": title,
        "h1": title,
        "slug": "drill",
        "parts": [[0, "Video"]],
        "footer": "Retrieval questions from the video. A miss returns four questions later.",
    }
    (bank / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
    subprocess.run(
        [
            sys.executable,
            "-I",
            str(SKILLS / "mastery-drill/scripts/build.py"),
            str(bank / "config.json"),
            "--bank",
            str(bank),
            "--out",
            str(work),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )


def main():
    check_only, audio_only, script, out, work, voice, rate = _parse_args(sys.argv[1:])
    cache = work / "tts"
    cache.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)

    mod = load(script)
    PRON.update(getattr(mod, "PRON", {}))
    voice_cfg = _voice_config(mod, voice, rate)
    env = BuildEnv(mod, work, out, cache, voice_cfg)
    check_plan(mod)
    SPINE[:] = check_spine(mod)
    check_sources(mod)

    bundle = _collect_frames(
        mod.FRAMES, "zh" in voice_cfg.order, getattr(mod, "VOICE", "en")
    )
    script_plan = _build_plan(bundle.chunks)
    _check_style_and_budget(env, script_plan)
    pages = _render_slides(work, bundle)
    mframes = {} if audio_only else _render_motions(work, bundle.motions)

    if check_only:
        print(
            f"check passed: no speech made. View sheet*.png and one frame per motion in {work}"
        )
        return

    pcm_of = _synthesize_speech(env, script_plan.plan)
    timeline = _assemble_timeline(script_plan.plan, voice_cfg, pcm_of)
    _write_wavs(work, voice_cfg.order, timeline)
    _write_pages_manifest(work, pages, timeline, mframes)
    _write_subtitles(work, timeline.cues, timeline.zcues)

    if audio_only:
        print(
            f"audio only: audio.wav and subs.ass in {work}; seconds={timeline.t:.1f} (2x: {timeline.t / 120:.1f} min)"
        )
        if FLAGGED:
            print("speech length outliers after retries:", FLAGGED)
        return

    _write_chapters(work, mod, timeline, bundle.fstart)
    _render_video(work, out, timeline.t)
    _write_learner_and_drill(work, mod)

    if FLAGGED:
        print("speech length outliers after retries:", FLAGGED)
    longest = max(len(c[2]) for c in timeline.cues)
    shortest = min(b - a for a, b, _ in timeline.cues)
    print(
        f"pages={len(pages)} cues={len(timeline.cues)} zh_cues={len(timeline.zcues)} motions={len(bundle.motions)} words={timeline.word_total} "
        f"seconds={timeline.t:.1f} (2x: {timeline.t / 120:.1f} min) longest_cue_chars={longest} shortest_cue={shortest:.2f}s"
    )


if __name__ == "__main__":
    main()
