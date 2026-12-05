"""Characterization tests for definition-embedded-videos scripts (build.py and prepare.py)."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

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
        build.compose(b, g, {}, {}, set(), build.Memory(g.memory))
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
        build.compose(b2, g, {}, {}, set(), build.Memory(g.memory))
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
        build.compose(head, g, {}, {})
        self.assertEqual(head.head_say, "Section one on x")
        self.assertEqual(head.colour, {})

        mem = build.Memory(120.0)
        b = build.Beat("prose", "A curve has $y = 1$.", None, "1", "a.beats:2")
        b.quote = True
        build.compose(b, g, {}, {}, set(), mem)
        jobs = build.math_jobs([head, b], "PRE")
        self.assertEqual(len(jobs), 3)  # x, x = 0 inside def, y = 1

        def mathref(tex, disp, data=False):
            return ("data:image/svg+xml;base64,AA" if data else f"file:///{tex}.svg"), (
                10.0,
                8.0,
                2.0,
            )

        meta = {"title": "Doc", "source": "arXiv:0000"}
        html_prose = build.beat_html(b, meta, 1, 3, 0, 0.5, 1, mathref)
        self.assertIn('class="eyebrow">From the text<', html_prose)
        self.assertIn('class="t nw" style="--c:var(--c1)"', html_prose)
        self.assertIn('class="fm"', html_prose)
        self.assertIn('<span class="h">point</span>', html_prose)
        self.assertIn("--p:0.5", html_prose)

        html_head = build.beat_html(head, meta, 0, 3, 0, 0, 1, mathref)
        self.assertIn("<h1>", html_head)
        self.assertIn("<img src=", html_head)

        pages = build.more_beats(b)
        html_more = build.beat_html(pages[0], meta, 2, 3, 1, 0, 1, mathref)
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


if __name__ == "__main__":
    unittest.main()
