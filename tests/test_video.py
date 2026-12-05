"""Characterization tests for definition-embedded-videos scripts (build.py and prepare.py)."""

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import types
import unittest
import wave
from pathlib import Path
from unittest import mock

SCRIPTS = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "definition-embedded-videos"
    / "scripts"
)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


build = _load("build")
prepare = _load("prepare")


class AutoSayTest(unittest.TestCase):
    def setUp(self):
        self.base_readout = set(build.READOUT)
        self.base_font = set(build.FONT)
        self.base_say = dict(build.SAY)

    def tearDown(self):
        build.READOUT.clear()
        build.READOUT.update(self.base_readout)
        build.FONT.clear()
        build.FONT.update(self.base_font)
        build.SAY.clear()
        build.SAY.update(self.base_say)

    def say(self, tex, syms=()):
        marked = build.colourise(tex, list(syms), set(), {})
        return build.auto_say(marked)

    def test_basic_math_constructs(self):
        self.assertEqual(self.say(r"\frac{a + b}{2}"), "a plus b over 2")
        self.assertEqual(
            self.say(r"\sqrt{x^2 + y^3}"), "the square root of x squared plus y cubed"
        )
        self.assertEqual(self.say(r"x^{-1} + x^n"), "x to the minus 1 plus x to the n")
        self.assertEqual(
            self.say(r"x_1 + \hat{x} + \mathbb{Q}"), "x sub 1 plus x hat plus Q"
        )
        self.assertEqual(
            self.say(r"\left(f(x) + 2(y) + a(b)\right)"),
            "f of x, plus 2 times, y, plus a times, b,",
        )
        self.assertEqual(
            self.say(r"123 + \alpha \leq \infty"), "123 plus alpha is at most infinity"
        )
        self.assertEqual(self.say(r"a \\ b"), "a . b")
        self.assertEqual(
            self.say(r"\text{hom}(x) \quad \mathrm{(1.2)}"), "hom of x, equation 1.2"
        )
        self.assertEqual(self.say(r"\begin{aligned} x = 1 \end{aligned}"), "x equals 1")

    def test_maps_readout_and_over_suffix(self):
        build.READOUT.add("maps")
        build.SAY["\\lim"] = "the limit over"
        self.assertEqual(self.say(r"f: X \to Y"), "f from X to Y")
        self.assertEqual(self.say(r"f := g(x)"), "f is defined as g of x,")
        self.assertEqual(self.say(r"a : b"), "a, b")
        self.assertEqual(
            self.say(r"i^* + i_* + V^0 + x^{-1}"),
            "i upper star plus i lower star plus V 0 plus x inverse",
        )
        self.assertEqual(self.say(r"\lim_{n} x_n"), "the limit over n, x sub n")
        self.assertEqual(self.say(r"\lim x"), "the limit x")

    def test_glossary_symbol_and_unknown_tokens(self):
        sym = build.Entry(
            r"\mathcal{O}", "sym", [], r"\mathcal{O}", "O", "the ring", [], "g:1"
        )
        self.assertEqual(self.say(r"\mathcal{O}(X)", [sym]), "O of X,")
        self.assertIsNone(self.say(r"\frac{1}"))
        self.assertIsNone(self.say(r"\unknowncmd"))
        self.assertIsNone(self.say(r"\ar[r]"))


class ComposeAndHtmlTest(unittest.TestCase):
    def make_glossary(self, text):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        gpath = root / "glossary.txt"
        gpath.write_text(text)
        return root, build.Glossary(gpath)

    def test_colourise_respects_font_and_exclusions(self):
        r_sym = build.Entry("R", "sym", [], "R", "R", "a ring", [], "g:1")
        bb_r = build.Entry(
            r"\mathbb{R}",
            "sym",
            [],
            r"\mathbb{R}",
            "the reals",
            "real numbers",
            [],
            "g:2",
        )
        order = {}
        marked = build.colourise(r"\mathbb{R} + R", [bb_r, r_sym], set(), order)
        self.assertEqual(list(order), [r"\mathbb{R}", "R"])
        self.assertIsInstance(marked[0], tuple)
        self.assertEqual(marked[0][0].key, r"\mathbb{R}")

        # Inside \mathbb{R}, plain R must not match when \mathbb{R} is absent or excluded.
        order2 = {}
        marked2 = build.colourise(r"\mathbb{R}", [r_sym], set(), order2)
        self.assertEqual(order2, {})
        self.assertTrue(all(not isinstance(t, tuple) for t in marked2))

        order3 = {}
        marked3 = build.colourise(r"\mathbb{R}", [bb_r, r_sym], {r"\mathbb{R}"}, order3)
        self.assertEqual(order3, {})
        self.assertTrue(all(not isinstance(t, tuple) for t in marked3))

    def test_compose_terms_adjectives_symbols_places_and_more_beats(self):
        _, g = self.make_glossary(
            "!depth 2\n"
            "(adj) smooth = having no sharp corners | without corners\n"
            "curve; curves = a one-dimensional space made of points\n"
            "point; points = a single location\n"
            "genus = the number of holes\n"
            '$X$ "X" = a compact space\n'
        )
        # Adjective before term + noun before inline math + one-off + symbol where-clause.
        b = build.Beat(
            "prose", "A smooth curve of genus $g$ maps to $X$.", None, "1", "a.beats:1"
        )
        build.compose(b, build.ComposeContext(g, {}, {}, set(), build.Memory(g.memory)))
        kinds = [s[0] for s in b.segs]
        self.assertIn("def", kinds)
        self.assertIn("wsym", kinds)
        text, starts = build.spoken(b)
        self.assertIn("smooth curve", text)
        self.assertIn("genus g", text)
        self.assertIn(", where X is a compact space.", text)
        self.assertTrue(len(starts) >= 3)
        # Helper word "points" inside "curve"'s definition generates a "more" page with singular head.
        pages = build.more_beats(b)
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0].kind, "more")
        self.assertIn("point means a single location.", build.spoken(pages[0])[0])

        # Explicit placement with own connective (&) and one-off term.
        b2 = build.Beat(
            "prose",
            "Take {orbifold=a space with cone points} <genus: &counting the handles>.",
            None,
            "1",
            "a.beats:2",
        )
        build.compose(
            b2, build.ComposeContext(g, {}, {}, set(), build.Memory(g.memory))
        )
        text2, _ = build.spoken(b2)
        self.assertIn("orbifold, that is, a space with cone points", text2)
        self.assertIn(", counting the handles.", text2)

    def test_compose_heading_and_beat_html_and_math_jobs(self):
        _, g = self.make_glossary(
            "!depth 2\n"
            "curve = a space where $x = 0$ holds with a point\n"
            "point = a single location\n"
        )
        head = build.Beat(
            "head", "1. On $x$ [[Section one on x]]", None, "", "a.beats:1"
        )
        build.compose(head, build.ComposeContext(g, {}, {}))
        self.assertEqual(head.head_say, "Section one on x")
        self.assertEqual(head.colour, {})

        mem = build.Memory(120.0)
        b = build.Beat("prose", "A curve has $y = 1$.", None, "1", "a.beats:2")
        b.quote = True
        build.compose(b, build.ComposeContext(g, {}, {}, set(), mem))
        jobs = build.math_jobs([head, b], "PRE")
        self.assertEqual(len(jobs), 3)  # x, x = 0 inside def, y = 1

        def mathref(tex, disp, data=False):
            return ("data:image/svg+xml;base64,AA" if data else f"file:///{tex}.svg"), (
                10.0,
                8.0,
                2.0,
            )

        meta = {"title": "Doc", "source": "arXiv:0000"}
        rctx = build.BeatRenderContext(meta, 3, mathref)
        html_prose = build.beat_html(b, 1, build.BeatFrameState(0, 0.5, 1), rctx)
        self.assertIn('class="eyebrow">From the text<', html_prose)
        self.assertIn('class="t nw" style="--c:var(--c1)"', html_prose)
        self.assertIn('class="fm"', html_prose)
        self.assertIn('<span class="h">point</span>', html_prose)
        self.assertIn("--p:0.5", html_prose)

        html_head = build.beat_html(head, 0, build.BeatFrameState(0, 0, 1), rctx)
        self.assertIn("<h1>", html_head)
        self.assertIn("<img src=", html_head)

        pages = build.more_beats(b)
        html_more = build.beat_html(pages[0], 2, build.BeatFrameState(1, 0, 1), rctx)
        self.assertIn("Words in the meanings", html_more)
        self.assertIn("<b>point</b>", html_more)

    def test_read_beats_directives_context_say_and_memory(self):
        root, g = self.make_glossary(
            "!memory 10\ncurve = a one-dimensional space | 1D space\n"
        )
        (root / "01-ch.say.txt").write_text(r"\alpha + \beta => alpha plus beta" + "\n")
        (root / "01-ch.context.txt").write_text("7 curve => a smooth 1D locus\n")
        beats_file = root / "01-ch.beats"
        beats_file.write_text(
            "# My Paper\n"
            "@authors Alice and Bob\n"
            "@source arXiv:1234\n"
            "% ignored comment\n"
            "## 1. Intro\n"
            "~ Note before reading.\n"
            "A curve satisfies $\\alpha + \\beta$.\n"
            "The curve returns immediately.\n"
        )
        meta, beats = build.read_beats(beats_file, g)
        self.assertEqual(meta["title"], "My Paper")
        self.assertEqual(meta["authors"], "Alice and Bob")
        self.assertEqual(beats[0].kind, "title")
        self.assertIn("By Alice and Bob.", build.spoken(beats[0])[0])
        self.assertEqual(beats[1].kind, "head")
        self.assertEqual(beats[2].kind, "narr")
        # Line 7 uses the .context.txt override and .say.txt spoken form.
        prose1 = beats[3]
        self.assertIn("a smooth 1D locus", build.spoken(prose1)[0])
        self.assertIn("alpha plus beta", build.spoken(prose1)[0])
        # Line 8 is right after, so "curve" is already known (quiet outline, not coloured).
        prose2 = beats[4]
        self.assertEqual(prose2.known, 1)
        self.assertEqual(prose2.colour, {})


class PrepareNumberTest(unittest.TestCase):
    def test_sections_appendix_math_theorems_lists_and_floats(self):
        pre = (
            r"\numberwithin{equation}{subsection}"
            r"\newtheorem{thm}{Theorem}[section]"
            r"\newtheorem{lem}[thm]{Lemma}"
            r"\newtheorem*{rem}{Remark}"
        )
        body = (
            r"\section{Intro}\label{sec:intro}"
            "\n"
            r"\subsection{Setup}\label{sec:setup}"
            "\n"
            r"\begin{thm}\label{t:1}Claim.\end{thm}"
            "\n"
            r"\begin{lem}\label{l:1}Helper.\end{lem}"
            "\n"
            r"\begin{rem}Unnumbered.\end{rem}"
            "\n"
            r"\begin{equation}\label{e:1}a=b\end{equation}"
            "\n"
            r"\begin{align}\label{e:2}\substack{a\\b}=c\\\nonumber d=e\\\label{e:3}f=g\\\end{align}"
            "\n"
            r"\begin{enumerate}[(i)]\item\label{i:1}First\item[custom]Second\end{enumerate}"
            "\n"
            r"\begin{figure}\label{fig:1}pic\end{figure}"
            "\n"
            r"\appendix"
            "\n"
            r"\section{Extra}\label{sec:app}"
            "\n"
            r"\section*{Starred}"
            "\n"
        )
        out, labels = prepare.number(body, pre, first_section=1)
        self.assertEqual(labels["sec:intro"], "1")
        self.assertEqual(labels["sec:setup"], "1.1")
        self.assertEqual(labels["t:1"], "1.1")
        self.assertEqual(labels["l:1"], "1.2")
        self.assertEqual(labels["e:1"], "1.1.1")
        self.assertEqual(labels["e:2"], "1.1.2")
        # Row 2 had \nonumber, so row 3 gets 1.1.3 and trailing \\ before \end does not bump it.
        self.assertEqual(labels["e:3"], "1.1.3")
        self.assertEqual(labels["i:1"], "i")
        self.assertEqual(labels["fig:1"], "1")
        self.assertEqual(labels["sec:app"], "A")
        self.assertIn("\\begin{THM}\u27e6Theorem 1.1\u27e7", out)
        self.assertIn("\\begin{THM}\u27e6Remark\u27e7", out)
        self.assertIn("\\item\u27e6(i)\u27e7", out)
        self.assertIn("\\item\u27e6custom\u27e7", out)
        self.assertIn("\\section\u27e6\u27e7", out)

    def test_brace_handles_escapes_and_nesting(self):
        self.assertEqual(prepare.brace(r"{a \{b\} {c}} tail", 0), (r"a \{b\} {c}", 13))
        self.assertEqual(prepare.brace("{unclosed", 0), ("unclosed", 9))


def _write_pcm_wav(path, frames, rate=24000, channels=1, sampwidth=2):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(sampwidth)
        w.setframerate(rate)
        w.writeframes(b"\0\0" * frames * channels)


class BuildChapterTest(unittest.TestCase):
    def make_work(self, glossary_text, beats_name, beats_text):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        work = Path(tmp.name)
        gpath = work / "glossary.txt"
        gpath.write_text(glossary_text)
        bpath = work / beats_name
        bpath.write_text(beats_text)
        return work, bpath, build.Glossary(gpath)

    def make_args(self, **overrides):
        base = {
            "lint": False,
            "formulas": False,
            "narration": False,
            "context_todo": False,
            "engine": "say",
            "voice": "Samantha",
            "motion": "full",
            "jobs": 2,
        }
        base.update(overrides)
        return types.SimpleNamespace(**base)

    def test_lint_mode_narration_context_todo_warnings_and_formulas(self):
        work, bpath, g = self.make_work(
            "!memory 0\n"
            "alpha = a first symbol\n"
            "beta = a second symbol\n"
            "gamma = a third symbol\n"
            "delta = a fourth symbol\n"
            "epsilon = a fifth symbol\n",
            "01-demo.beats",
            "# Demo Title\n"
            "@authors Alice\n"
            "## 1. Section\n"
            "See alpha beta gamma delta epsilon $x + 1$.\n",
        )
        # Line 4 overrides alpha with a vague and overlong (>30 words) meaning.
        overlong = "a kind of " + " ".join(["word"] * 32)
        (work / "01-demo.context.txt").write_text(f"4 alpha => {overlong}\n")
        # Stale say.todo.txt must be cleaned up when no unsaid formulas remain.
        stale_todo = work / "01-demo.say.todo.txt"
        stale_todo.write_text("stale\n")

        seen_math = {}

        def fake_build_math(jobs, mdir, pre, n):
            seen_math["jobs"] = jobs
            return {k: (10.0, 8.0, 2.0) for k in jobs}, len(jobs)

        buf = io.StringIO()
        args = self.make_args(
            lint=True, narration=True, context_todo=True, formulas=True
        )
        with (
            mock.patch.object(build, "build_math", side_effect=fake_build_math),
            contextlib.redirect_stdout(buf),
        ):
            build.build_chapter(bpath, g, args, work)

        out = buf.getvalue()
        self.assertFalse(stale_todo.exists())
        self.assertTrue((work / ".cache" / "CACHEDIR.TAG").exists())
        self.assertEqual(len(seen_math["jobs"]), 1)
        self.assertIn("The limit for a first meaning is 30.", out)
        self.assertIn("'kind of' is a sign of a loose description.", out)
        self.assertIn("still have more than 4 terms", out)
        self.assertIn("formulas compile", out)

        ctodo = work / "01-demo.context.todo.txt"
        self.assertTrue(ctodo.exists())
        ctodo_text = ctodo.read_text()
        self.assertIn("4 beta => ", ctodo_text)
        self.assertNotIn("4 alpha => ", ctodo_text)

        narr = (work / "01-demo.narration.txt").read_text()
        self.assertIn("[4] ", narr)

        # When all due entries are overridden, --context-todo removes an existing .context.todo.txt.
        (work / "01-demo.context.txt").write_text(
            "4 alpha => first\n"
            "4 beta => second\n"
            "4 gamma => third\n"
            "4 delta => fourth\n"
            "4 epsilon => fifth\n"
        )
        with contextlib.redirect_stdout(io.StringIO()):
            build.build_chapter(
                bpath, g, self.make_args(lint=True, context_todo=True), work
            )
        self.assertFalse(ctodo.exists())

    def test_problems_and_unsaid_formulas_fail_in_lint_and_build(self):
        work, bpath, g = self.make_work(
            "curve = a one-dimensional space\n",
            "01-bad.beats",
            "# Bad\nTake $\\frac{1}$ and <missing>.\n",
        )
        buf = io.StringIO()
        with (
            contextlib.redirect_stdout(buf),
            self.assertRaises(SystemExit) as cm_lint,
        ):
            build.build_chapter(bpath, g, self.make_args(lint=True), work)
        self.assertIn("01-bad.beats is not ready to build", str(cm_lint.exception))
        self.assertTrue((work / "01-bad.say.todo.txt").exists())
        self.assertIn(r"\frac{1} => ", (work / "01-bad.say.todo.txt").read_text())
        self.assertIn("need a spoken form", buf.getvalue())
        self.assertIn("<missing>", buf.getvalue())

        with (
            contextlib.redirect_stdout(io.StringIO()),
            self.assertRaises(SystemExit) as cm_build,
        ):
            build.build_chapter(bpath, g, self.make_args(lint=False), work)
        self.assertIn("fix the beats above", str(cm_build.exception))

    def test_full_build_pipeline_outputs_and_mux_commands(self):
        work, bpath, g = self.make_work(
            "!depth 2\n"
            "!memory 0\n"
            "curve = a space made of points\n"
            "point; points = a single location\n"
            "alpha = a first symbol\n"
            "beta = a second symbol\n"
            "gamma = a third symbol\n"
            "delta = a fourth symbol\n"
            "epsilon = a fifth symbol\n",
            "01-full.beats",
            "# Demo = Title; One\n"
            "@authors Alice\n"
            "@source Test\n"
            "## 1. Intro\n"
            "A curve satisfies $x + 1 = 2$.\n"
            "Here alpha and beta meet gamma, while delta and epsilon stay apart.\n",
        )
        (work / "preamble.tex").write_text("% empty preamble\n")

        def fake_build_audio(jobs, adir, args, njobs):
            # Make the first audio clip > HOLD (8.0s) so .ffconcat splits its hold.
            for idx, h in enumerate(jobs):
                _write_pcm_wav(adir / f"{h}.wav", frames=24000 * (9 if idx == 0 else 1))
            return len(jobs)

        def fake_build_math(jobs, mdir, pre, njobs):
            mdir.mkdir(parents=True, exist_ok=True)
            for k in jobs:
                (mdir / f"{k}.svg").write_bytes(b"<svg></svg>")
            return {k: (12.0, 8.0, 2.0) for k in jobs}, len(jobs)

        cmds = []

        def fake_run(cmd, **kwargs):
            cmds.append(cmd)
            if cmd[0] == "bun":
                payload = json.loads(Path(cmd[2]).read_text())
                fdir = Path(cmd[3])
                self.assertTrue(len(payload) > 0)
                for item in payload:
                    (fdir / f"{item['id']}.png").write_bytes(b"png")
                return subprocess.CompletedProcess(cmd, 0)
            return subprocess.CompletedProcess(cmd, 0)

        buf = io.StringIO()
        with (
            mock.patch.object(build, "build_audio", side_effect=fake_build_audio),
            mock.patch.object(build, "build_math", side_effect=fake_build_math),
            mock.patch.object(build.subprocess, "run", side_effect=fake_run),
            contextlib.redirect_stdout(buf),
        ):
            build.build_chapter(
                bpath, g, self.make_args(lint=False, motion="full"), work
            )

        cache, out = work / ".cache", work / "out"
        self.assertTrue((cache / "CACHEDIR.TAG").exists())
        self.assertFalse((cache / "01-full.wav").exists())
        self.assertEqual(list(cache.glob("frames-*.json")), [])

        ffconcat = (cache / "01-full.ffconcat").read_text().splitlines()
        self.assertEqual(ffconcat[0], "ffconcat version 1.0")
        self.assertIn("duration 8.0000", ffconcat)
        self.assertTrue(ffconcat[-1].startswith("file "))

        srt = (out / "01-full.srt").read_text()
        self.assertIn("1\n00:00:", srt)
        self.assertIn(" --> ", srt)

        ffmeta = (cache / "01-full.ffmeta").read_text()
        self.assertIn(";FFMETADATA1", ffmeta)
        self.assertIn(r"title=Demo \= Title\; One", ffmeta)
        self.assertIn("artist=Alice", ffmeta)
        self.assertIn("title=Start", ffmeta)
        self.assertIn("title=1. Intro", ffmeta)

        self.assertEqual([c[0] for c in cmds], ["bun", "ffmpeg", "ffmpeg"])
        self.assertTrue(cmds[1][-1].endswith("01-full.mp4"))
        self.assertTrue(cmds[2][-1].endswith("01-full.m4a"))
        summary = buf.getvalue()
        self.assertIn("01-full.mp4:", summary)
        self.assertIn("real time", summary)

    def test_build_chapter_rejects_bad_wav_and_renderer_failure(self):
        work, bpath, g = self.make_work("", "01-err.beats", "# Err\nHello world.\n")

        def bad_audio(jobs, adir, args, njobs):
            for h in jobs:
                _write_pcm_wav(adir / f"{h}.wav", frames=1600, rate=16000)
            return len(jobs)

        with (
            mock.patch.object(build, "build_audio", side_effect=bad_audio),
            mock.patch.object(build, "build_math", return_value=({}, 0)),
            self.assertRaises(SystemExit) as cm_wav,
        ):
            build.build_chapter(bpath, g, self.make_args(lint=False), work)
        self.assertIn("unexpected audio format", str(cm_wav.exception))

        def good_audio(jobs, adir, args, njobs):
            for h in jobs:
                _write_pcm_wav(adir / f"{h}.wav", frames=2400, rate=24000)
            return len(jobs)

        with (
            mock.patch.object(build, "build_audio", side_effect=good_audio),
            mock.patch.object(build, "build_math", return_value=({}, 0)),
            mock.patch.object(
                build.subprocess,
                "run",
                return_value=subprocess.CompletedProcess(["bun"], 1),
            ),
            self.assertRaises(SystemExit) as cm_bun,
        ):
            build.build_chapter(bpath, g, self.make_args(lint=False), work)
        self.assertIn("the frame renderer failed", str(cm_bun.exception))


class PrepareFromTexTest(unittest.TestCase):
    def test_from_tex_full_document_pipeline(self):
        tex = (
            r"\documentclass{article}"
            "\n"
            r"\newcommand{\ie}{\emph{i.e.}}"
            "\n"
            r"\newcommand{\RR}{\mathbb{R}}"
            "\n"
            r"\newtheorem{thm}{Theorem}[section]"
            "\n"
            r"\iffalse Ignored block. \fi"
            "\n"
            r"\title{On $K$-theory\thanks{Grant}}"
            "\n"
            r"\author{Alice\thanks{T} \\ Univ A}"
            "\n"
            r"\author{Bob \and Carol, Dave}"
            "\n"
            r"\begin{document}"
            "\n"
            r"\begin{abstract}"
            "\n"
            r"We study $K$-theory and $C^*$-algebras."
            "\n"
            r"\end{abstract}"
            "\n"
            r"\section{About $x$}\label{s:1}"
            "\n"
            r"\addcontentsline{toc}{section}{About}"
            "\n"
            r"\paragraph{Note.} First sentence\footnote{Footnote via \ie\ Theorem~\ref{t:1}.}. "
            r"Second sentence with \(z = 3\) and \mysterycmd{kept}."
            "\n"
            r"\begin{thm}[Main]\label{t:1}"
            "\n"
            r"We have \[y = 2\] and \begin{align} a &= b \\ c &= d \end{align} plus $$w = 4$$."
            "\n"
            r"\end{thm}"
            "\n"
            r"\begin{proof}[Sketch]"
            "\n"
            r"\begin{enumerate}[(a)]"
            "\n"
            r"\item First step."
            "\n"
            r"\item Second step."
            "\n"
            r"\end{enumerate}"
            "\n"
            r"\end{proof}"
            "\n"
            r"\begin{figure}diagram\end{figure}"
            "\n"
            r"\section*{Acknowledgements}"
            "\n"
            r"Thanks to everyone."
            "\n"
            r"\section{After}"
            "\n"
            r"Final remark about $x + 1$."
            "\n"
            r"\begin{thebibliography}{9}"
            "\n"
            r"\bibitem{a} Ref."
            "\n"
            r"\end{thebibliography}"
            "\n"
            r"\end{document}"
            "\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "paper.tex"
            p.write_text(tex)
            lines, unknown, nmath = prepare.from_tex(
                p, source="arXiv:0000.0000", first_section=1
            )

        self.assertEqual(lines[0], "# On $K$-theory")
        self.assertEqual(lines[1], "@authors Alice, Bob, Carol and Dave")
        self.assertEqual(lines[2], "@source arXiv:0000.0000")
        joined = "\n".join(lines)
        self.assertIn("## Abstract", lines)
        self.assertIn("We study K-theory and C*-algebras.", lines)
        self.assertIn("## 1 About $x$", lines)
        self.assertIn("Note.", lines)
        self.assertIn("First sentence.", lines)
        # Footnote is emitted right after its sentence, expanding \ie and \ref{t:1}.
        idx_first = lines.index("First sentence.")
        self.assertEqual(lines[idx_first + 1], "Footnote via i.e. Theorem 1.1.")
        self.assertIn("Second sentence with $z = 3$ and kept.", lines)
        self.assertIn("Theorem 1.1 (Main).", joined)
        self.assertIn("$$y = 2$$", joined)
        self.assertIn(r"$$\begin{aligned} a &= b \\ c &= d \end{aligned}$$", joined)
        self.assertIn("$$w = 4$$", joined)
        self.assertIn("Sketch.", joined)
        self.assertIn("(a) First step.", lines)
        self.assertIn("(b) Second step.", lines)
        self.assertIn("% [figure omitted here]", lines)
        # Acknowledgements skipped; subsequent section restored; bibliography excluded.
        self.assertNotIn("Thanks to everyone.", joined)
        self.assertIn("## 2 After", lines)
        self.assertIn("Final remark about $x + 1$.", lines)
        self.assertNotIn("Ref.", joined)
        self.assertEqual(unknown["mysterycmd"], 1)
        self.assertEqual(nmath, 8)


if __name__ == "__main__":
    unittest.main()
