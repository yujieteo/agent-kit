"""Characterization tests for video-explainer scripts."""

import array
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
import wave
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "video-explainer"
SCRIPTS = SKILL / "scripts"
EXAMPLES = SKILL / "examples"


def _load(name):
    spec = importlib.util.spec_from_file_location(f"ve_{name}", SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


style = _load("style")
build = _load("build")
selftest = _load("selftest")


class StyleTest(unittest.TestCase):
    def test_syllables_and_words(self):
        self.assertEqual(style.syllables("cat"), 1)
        self.assertEqual(style.syllables("a"), 1)
        self.assertEqual(style.syllables("squared"), 1)
        self.assertEqual(style.syllables("yellow"), 2)
        self.assertEqual(style.syllables("ergodicity"), 5)
        self.assertEqual(
            style.words("Don't use 3-step plans, use 12!"),
            ["Don't", "use", "3", "step", "plans", "use", "12"],
        )

    def test_grade_empty_and_nonempty(self):
        self.assertEqual(style.grade([]), 0.0)
        self.assertEqual(style.grade(["..."]), 0.0)
        simple = style.grade(["Add 1 and 2."])
        complex_s = style.grade(
            ["Ergodicity characterizes statistical ensembles comprehensively."]
        )
        self.assertLess(simple, complex_s)

    def test_report_checks_ste_rules_and_zh_length(self):
        long_26 = " ".join(["word"] * 26) + "."
        long_22 = " ".join(["word"] * 22) + "."
        en = [
            long_26,
            long_22,
            "The proof was written quickly and is based on facts.",
            "Keep running during scaling something.",
            "We study ergodicity and multiplicity.",
        ]
        zh = ["一" * 33, "简短的句子。"]
        line, details, errors = style.report(en, zh, terms=["scaling", "ergodicity"])
        self.assertEqual(len(errors), 1)
        self.assertIn("STE length: 26 words", errors[0])
        joined = "\n".join(details)
        self.assertIn("STE length: 22 words", joined)
        self.assertIn("passive 'was written'", joined)
        self.assertNotIn("passive 'is based'", joined)
        self.assertIn("STE verb form: -ing ['running']", joined)
        self.assertNotIn("'scaling'", joined)
        self.assertNotIn("'during'", joined)
        self.assertIn("long word ['multiplicity']", joined)
        self.assertNotIn("'ergodicity'", joined)
        self.assertIn("zh long sentence (33 characters)", joined)
        self.assertRegex(
            line,
            r"^style: grade=-?\d+\.\d words_per_sentence=\d+\.\d notes=\d+ errors=1 \(all in style\.txt\)$",
        )


class BuildPureHelpersTest(unittest.TestCase):
    def setUp(self):
        self.base_pron = dict(build.PRON)
        self.base_spine = list(build.SPINE)
        self.base_flagged = list(build.FLAGGED)

    def tearDown(self):
        build.PRON.clear()
        build.PRON.update(self.base_pron)
        build.SPINE = list(self.base_spine)
        build.FLAGGED[:] = self.base_flagged

    def test_mask_render_unpause_shown_spoken(self):
        masked, table = build.mask("Sum is {n^2|n squared} for {Galois|Galois}.")
        self.assertEqual(table, [("n^2", "n squared"), ("Galois", "Galois")])
        self.assertEqual(build.render(masked, table, 0), "Sum is n^2 for Galois.")
        self.assertEqual(build.render(masked, table, 1), "Sum is n squared for Galois.")
        self.assertEqual(build.spoken(masked, table), "Sum is n squared for Galwah.")
        self.assertEqual(build.unpause("Hello? ||3.5"), "Hello?")
        self.assertEqual(build.unpause(None), "")
        self.assertEqual(build.shown("Plain {x^2|x squared} ||2"), "Plain x^2")
        self.assertEqual(build.shown("Plain", 1), "")
        self.assertEqual(build.shown(("En {a|b} ||3", "中文{甲|乙} ||2"), 1), "中文甲")

    def test_cue_split_and_zh_split(self):
        short = "Short subtitle line."
        m_short, t_short = build.mask(short)
        self.assertEqual(build.cue_split(m_short, t_short), [m_short])

        long_en = (
            "When you add the first several odd numbers, "
            "the total always forms {n^2|n squared} right away on the grid."
        )
        m_long, t_long = build.mask(long_en)
        pieces = build.cue_split(m_long, t_long)
        rendered = [build.render(p, t_long, 0) for p in pieces]
        self.assertEqual(len(rendered), 2)
        self.assertTrue(all(len(p) <= build.MAX_CUE for p in rendered))
        self.assertTrue(rendered[0].endswith(","))

        short_zh = "前六个奇数之和是多少？"
        self.assertEqual(build.zh_split(short_zh), [short_zh])

        long_zh = "把前几个连续的奇数依次相加，你会发现每次都正好拼成一个更大的正方形，这就是平方数的几何意义。"
        zh_pieces = build.zh_split(long_zh)
        self.assertTrue(len(zh_pieces) >= 2)
        self.assertTrue(all(len(p) <= build.MAX_ZH for p in zh_pieces))
        self.assertEqual("".join(zh_pieces), long_zh)

        no_punct = "甲" * 40
        np_pieces = build.zh_split(no_punct)
        self.assertEqual([len(p) for p in np_pieces], [20, 20])

    def test_bezier_endpoints_and_monotonicity(self):
        for name in ("out", "inout"):
            f = build.bezier(*build.EASE[name])
            self.assertAlmostEqual(f(0.0), 0.0, places=5)
            self.assertAlmostEqual(f(1.0), 1.0, places=5)
            vals = [f(i / 10) for i in range(11)]
            self.assertTrue(all(a <= b for a, b in zip(vals, vals[1:])))

    def test_clean_pcm_silence_trim_gap_and_clamp(self):
        self.assertEqual(build.clean_pcm([0.0] * 1000), (b"", 0.0))
        # 5000 silent, 480 loud, 2400 silent (0.1s), 480 clipped loud, 5000 silent
        sig = [0.0] * 5000 + [0.5] * 480 + [0.0] * 2400 + [1.5] * 480 + [0.0] * 5000
        pcm, gap = build.clean_pcm(sig)
        self.assertGreater(len(pcm), 0)
        self.assertAlmostEqual(gap, 0.1, places=2)
        arr = array.array("h")
        arr.frombytes(pcm)
        self.assertLessEqual(max(arr), 32767)
        self.assertGreaterEqual(min(arr), -32767)
        self.assertEqual(arr[-1], 0)

    def test_zh_weight_badness_silence_and_ts(self):
        self.assertAlmostEqual(build.zh_weight("奇数ab12"), 2 + 0.7 + 1.6)
        # Short English ignores duration rate, only checks inner gap > 0.9s
        self.assertEqual(
            build.badness("Short text.", b"\x00\x00" * 10, 0.5, False), 0.0
        )
        self.assertAlmostEqual(
            build.badness("Short text.", b"\x00\x00" * 10, 1.4, False), 0.5
        )
        # Normal English within range has badness 0; extreme duration > 0
        txt = "This sentence has twenty eight characters."
        normal_pcm = b"\x00\x00" * int(len(txt) * 0.07 * build.RATE_HZ)
        slow_pcm = b"\x00\x00" * int(len(txt) * 0.25 * build.RATE_HZ)
        self.assertEqual(build.badness(txt, normal_pcm, 0.2, False), 0.0)
        self.assertGreater(build.badness(txt, slow_pcm, 0.2, False), 0.0)
        # Chinese normal vs too fast
        zh_txt = "前六个奇数之和是多少"
        zh_ok = b"\x00\x00" * int(10 * 0.25 * build.RATE_HZ)
        zh_fast = b"\x00\x00" * int(10 * 0.05 * build.RATE_HZ)
        self.assertEqual(build.badness(zh_txt, zh_ok, 0.2, True), 0.0)
        self.assertGreater(build.badness(zh_txt, zh_fast, 0.2, True), 0.0)

        self.assertEqual(len(build.silence(0.5)), 2 * int(0.5 * build.RATE_HZ))
        self.assertEqual(build.ts(0.0), "0:00:00.00")
        self.assertEqual(build.ts(65.436), "0:01:05.44")
        self.assertEqual(build.ts(3661.05), "1:01:01.05")

    def test_spinebar_preamble_frame_tex_and_meta(self):
        self.assertEqual(build.spinebar_tex([]), r"\newcommand{\spinebar}[1]{}")
        tex = build.spinebar_tex(["Path", "Level"])
        self.assertIn(r"\ifnum#1=1 \two{\textbf{Path}}", tex)
        self.assertIn(r"\ifnum#1=2 \two{\textbf{Level}}", tex)

        build.SPINE = ["A", "B"]
        pre = build.preamble(",handout")
        self.assertIn("11pt,handout]{beamer}", pre)
        self.assertIn(build.ONE, pre)
        self.assertIn(r"\ifnum#1=1 \two{\textbf{A}}", pre)

        self.assertEqual(
            build.frame_tex("Intro", "Body", "1", "<2>"),
            "\\begin{frame}<2>[t]{Intro}\n\\def\\tval{1}\nBody\n\\end{frame}\n",
        )
        self.assertEqual(
            build.frame_tex(None, "Body", "0"),
            "\\begin{frame}[t]\n\\def\\tval{0}\nBody\n\\end{frame}\n",
        )
        self.assertEqual(build.meta(("t", "b", ["c"])), {})
        self.assertEqual(build.meta(("t", "b", ["c"], {"kp": 1})), {"kp": 1})


class BuildChecksTest(unittest.TestCase):
    def _mod(self, **attrs):
        return types.SimpleNamespace(**attrs)

    def test_check_spine_valid_and_errors(self):
        m = self._mod(
            SPINE=["Path", "Level"],
            FRAMES=[("T", r"\spinebar{1} body", ["a"])],
        )
        self.assertEqual(build.check_spine(m), ["Path", "Level"])

        bad_count = self._mod(SPINE=["OnlyOne"], FRAMES=[])
        with self.assertRaisesRegex(SystemExit, "use 2 to 4"):
            build.check_spine(bad_count)

        too_long = self._mod(SPINE=["A" * 20, "B" * 20], FRAMES=[])
        with self.assertRaisesRegex(SystemExit, "under 32 characters"):
            build.check_spine(too_long)

        no_spine = self._mod(FRAMES=[("T", r"\spinebar{1}", ["a"])])
        with self.assertRaisesRegex(SystemExit, "defines no SPINE"):
            build.check_spine(no_spine)

        out_of_range = self._mod(
            SPINE=["A", "B"], FRAMES=[("T", r"\spinebar{3}", ["a"])]
        )
        with self.assertRaisesRegex(SystemExit, "SPINE has 2 labels"):
            build.check_spine(out_of_range)

    def test_check_plan_valid_and_errors(self):
        good = self._mod(
            PROBLEMS=[("Q1", "A1")],
            FRAMES=[
                (None, "title", ["intro"]),
                ("F1", "body", ["practice ||3"], {"serves": [1], "kp": 1}),
                ("Recap", "end", ["done"]),
            ],
        )
        build.check_plan(good)

        no_serves = self._mod(
            PROBLEMS=[("Q1", "A1")],
            FRAMES=[
                (None, "t", ["a"]),
                ("Mid", "b", ["c ||3"], {"kp": 1}),
                ("End", "e", ["d"]),
            ],
        )
        with self.assertRaisesRegex(SystemExit, "serves no target problem"):
            build.check_plan(no_serves)

        unserved = self._mod(
            PROBLEMS=[("Q1", "A1"), ("Q2", "A2")],
            FRAMES=[
                (None, "t", ["a"]),
                ("Mid", "b", ["c ||3"], {"serves": [1], "kp": 1}),
                ("End", "e", ["d"]),
            ],
        )
        with self.assertRaisesRegex(SystemExit, r"no frame serves problem\(s\) \[2\]"):
            build.check_plan(unserved)

        split_kp = self._mod(
            PROBLEMS=[("Q1", "A1")],
            FRAMES=[
                ("F0", "b", ["c ||3"], {"serves": [1], "kp": 1}),
                ("F1", "b", ["c ||3"], {"serves": [1], "kp": 2}),
                ("F2", "b", ["c ||3"], {"serves": [1], "kp": 1}),
            ],
        )
        with self.assertRaisesRegex(SystemExit, "knowledge point 1 is split"):
            build.check_plan(split_kp)

        no_practice = self._mod(
            PROBLEMS=[("Q1", "A1")],
            FRAMES=[
                (None, "t", ["a"]),
                ("Mid", "b", ["no pause here"], {"serves": [1], "kp": 1}),
                ("End", "e", ["d"]),
            ],
        )
        with self.assertRaisesRegex(SystemExit, "has no practice"):
            build.check_plan(no_practice)

    def test_check_sources_ranges_commas_own_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src.txt").write_text(
                "Page one has 1,200 items.\fPage two has 36 squares.\fPage three empty.",
                encoding="utf-8",
            )
            script_file = str(root / "script.py")
            good = self._mod(
                __file__=script_file,
                SOURCE="src.txt",
                FRAMES=[
                    (
                        "F1",
                        r"\dimtxt{Pages 1 to 2.}",
                        ["We count 1200 items, 36 squares, and 999 own, plus 5."],
                        {"own": ["999"]},
                    )
                ],
            )
            build.check_sources(good)

            missing = self._mod(
                __file__=script_file,
                SOURCE="src.txt",
                FRAMES=[("F1", r"\dimtxt{Page 3.}", ["The value is 36."])],
            )
            with self.assertRaisesRegex(SystemExit, "not on cited page"):
                build.check_sources(missing)

            bad_page = self._mod(
                __file__=script_file,
                SOURCE="src.txt",
                FRAMES=[("F1", r"\dimtxt{Page 9.}", ["The value is 36."])],
            )
            with self.assertRaisesRegex(SystemExit, "has 3 pages"):
                build.check_sources(bad_page)

    def test_forecast(self):
        m_en, t_en = build.mask("Add 3 and 5. Get 8.")
        m_zh, t_zh = build.mask("加三和五。得八。")
        plan = [
            (
                2.0,
                build.EN_SPLIT.split(m_en),
                t_en,
                [s for s in build.ZH_SPLIT.split(m_zh) if s],
                t_zh,
            )
        ]
        sec_en = build.forecast(plan, ["en"], 1.0, build.SENT_GAP)
        sec_both = build.forecast(plan, ["zh", "en"], 0.75, 0.4)
        self.assertGreater(sec_en, build.LEAD + build.TAIL + 2.0)
        self.assertGreater(sec_both, sec_en)

    def test_check_pages_layout_and_colour(self):
        def write_ppm(path, pixels_cb):
            buf = bytearray([255] * (480 * 270 * 3))
            pixels_cb(buf)
            path.write_bytes(b"P6\n480 270\n255\n" + bytes(buf))

        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            where = [(0, 0, "Title")]

            def fake_run_clean(cmd, cwd, check):
                def paint(buf):
                    # Allowed \one blue pixel above SAFE_Y (y=10)
                    for x in range(30):
                        off = (10 * 480 + x) * 3
                        buf[off : off + 3] = bytes((0x0D, 0x74, 0xCE))

                write_ppm(Path(cwd) / "chk-1.ppm", paint)

            with mock.patch.object(build.subprocess, "run", side_effect=fake_run_clean):
                build.check_pages(work, where, {0})

            def fake_run_low(cmd, cwd, check):
                def paint(buf):
                    off = (240 * 480 + 10) * 3
                    buf[off : off + 3] = bytes((20, 20, 20))

                write_ppm(Path(cwd) / "chk-1.ppm", paint)

            with mock.patch.object(build.subprocess, "run", side_effect=fake_run_low):
                with self.assertRaisesRegex(SystemExit, "below y=900"):
                    build.check_pages(work, where, {0})

            def fake_run_hue(cmd, cwd, check):
                def paint(buf):
                    for x in range(30):
                        off = (20 * 480 + x) * 3
                        buf[off : off + 3] = bytes((0, 180, 0))

                write_ppm(Path(cwd) / "chk-1.ppm", paint)

            with mock.patch.object(build.subprocess, "run", side_effect=fake_run_hue):
                with self.assertRaisesRegex(SystemExit, "off the two-hue palette"):
                    build.check_pages(work, where, {0})


class BuildMainPipelineTest(unittest.TestCase):
    def setUp(self):
        self.base_pron = dict(build.PRON)
        self.base_spine = list(build.SPINE)
        self.base_flagged = list(build.FLAGGED)

    def tearDown(self):
        build.PRON.clear()
        build.PRON.update(self.base_pron)
        build.SPINE = list(self.base_spine)
        build.FLAGGED[:] = self.base_flagged

    def test_main_check_audio_only_and_full_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            out_mp4 = root / "out.mp4"
            script = EXAMPLES / "minimal.py"

            def fake_latex(w, name, text):
                (w / f"{name}.tex").write_text(text, encoding="utf-8")
                return ""

            def fake_pngs(w, pdf, prefix):
                if prefix == "p":
                    count = 7
                else:
                    count = 30
                paths = []
                for i in range(1, count + 1):
                    p = w / f"{prefix}-{i:02d}.png"
                    p.write_bytes(b"PNG")
                    paths.append(p)
                return paths

            def fake_synth_qwen(
                texts, cache, speaker, language="Chinese", tempo=1.0, pitch=1.0
            ):
                return {t: b"\x00\x00" * (build.RATE_HZ // 2) for t in texts}

            def fake_synth_en(texts, cache, voice, pace, tempo=1.0):
                return {t: b"\x00\x00" * (build.RATE_HZ // 2) for t in texts}

            # 1. --check mode
            with (
                mock.patch.object(
                    sys,
                    "argv",
                    ["build.py", "--check", str(script), str(out_mp4), str(work)],
                ),
                mock.patch.object(build, "latex", side_effect=fake_latex),
                mock.patch.object(build, "pngs", side_effect=fake_pngs),
                mock.patch.object(build, "sheets"),
                mock.patch.object(build, "check_pages"),
            ):
                build.main()
            self.assertTrue((work / "style.txt").exists())
            self.assertFalse((work / "audio.wav").exists())

            # 2. --audio-only mode
            with (
                mock.patch.object(
                    sys,
                    "argv",
                    ["build.py", "--audio-only", str(script), str(out_mp4), str(work)],
                ),
                mock.patch.object(build, "latex", side_effect=fake_latex),
                mock.patch.object(build, "pngs", side_effect=fake_pngs),
                mock.patch.object(build, "sheets"),
                mock.patch.object(build, "check_pages"),
                mock.patch.object(build, "synth_qwen", side_effect=fake_synth_qwen),
                mock.patch.object(build, "synth_en", side_effect=fake_synth_en),
            ):
                build.main()
            self.assertTrue((work / "audio.wav").exists())
            self.assertTrue((work / "audio_zh.wav").exists())
            self.assertTrue((work / "audio_en.wav").exists())
            self.assertEqual(
                json.loads((work / "voice.json").read_text()), ["zh", "en"]
            )
            subs = (work / "subs.ass").read_text(encoding="utf-8")
            self.assertIn("Dialogue: 0,", subs)
            self.assertIn(",Sub,,0,0,0,,", subs)
            self.assertIn(",Zh,,0,0,0,,", subs)
            with wave.open(str(work / "audio.wav"), "rb") as w:
                self.assertEqual(w.getnchannels(), 1)
                self.assertEqual(w.getframerate(), build.RATE_HZ)

            # 3. Full mode (mocking final ffmpeg and mastery-drill subprocess calls)
            with (
                mock.patch.object(
                    sys, "argv", ["build.py", str(script), str(out_mp4), str(work)]
                ),
                mock.patch.object(build, "latex", side_effect=fake_latex),
                mock.patch.object(build, "pngs", side_effect=fake_pngs),
                mock.patch.object(build, "sheets"),
                mock.patch.object(build, "check_pages"),
                mock.patch.object(build, "synth_qwen", side_effect=fake_synth_qwen),
                mock.patch.object(build, "synth_en", side_effect=fake_synth_en),
                mock.patch.object(build.subprocess, "run") as mock_sub,
            ):
                build.main()
            self.assertEqual(mock_sub.call_count, 2)
            chaps = (work / "chapters.txt").read_text(encoding="utf-8")
            self.assertIn("title=Start", chaps)
            self.assertIn("title=The pattern", chaps)
            self.assertIn("title=Recap", chaps)
            self.assertIn(
                "1. What is 1 + 3 + 5 + 7 + 9 + 11?", (work / "problems.md").read_text()
            )
            self.assertIn("1. 36,", (work / "answers.md").read_text())
            self.assertTrue((work / "drill" / "q0.json").exists())
            self.assertTrue((work / "drill" / "config.json").exists())
            motion_wins = json.loads((work / "motion.json").read_text())
            self.assertEqual(len(motion_wins), 1)

    def test_main_validation_errors(self):
        cases = [
            (
                'VOICE = "fr"\nMINUTES = 1\nFRAMES = [("T", "b", ["Hi."])]\n',
                "VOICE must be",
            ),
            (
                'VOICE = "zh"\nMINUTES = 1\nFRAMES = [("T", "b", ["Hi."])]\n',
                "needs a Chinese text",
            ),
            (
                'MINUTES = 1\nFRAMES = [("T", r"a \\pause b", ["Only one."])]\n',
                "2 overlays but 1 chunks",
            ),
            (
                'MINUTES = 1\nFRAMES = [("T", "a", ["One."], {"motion": (5, 1.0, "out")})]\n',
                "bad motion",
            ),
            (
                'MINUTES = 1\nFRAMES = [("T", "a", [("One. Two.", "只有一句。")])]\n',
                "2 English sentences but 1 Chinese",
            ),
            (
                'MINUTES = 1\nFRAMES = [("T", "a", ["You get a carré."])]\n',
                "unsafe subtitle glyphs",
            ),
            (
                'FRAMES = [("T", "a", ["Short sentence."])]\n',
                "set MINUTES",
            ),
        ]
        for body, want in cases:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                script = root / "bad.py"
                script.write_text(body, encoding="utf-8")
                with mock.patch.object(
                    sys,
                    "argv",
                    [
                        "build.py",
                        "--check",
                        str(script),
                        str(root / "o.mp4"),
                        str(root / "w"),
                    ],
                ):
                    with self.assertRaisesRegex(SystemExit, want):
                        build.main()


class ZhTtsCliTest(unittest.TestCase):
    def test_zh_tts_writes_resampled_float32(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stubs = root / "stubs"
            stubs.mkdir()
            (stubs / "numpy.py").write_text(
                "import array\n"
                "float32 = 'f'\n"
                "class _Arr:\n"
                "    def __init__(self, vals): self.vals = list(vals)\n"
                "    def __len__(self): return len(self.vals)\n"
                "    def astype(self, _): return self\n"
                "    def tofile(self, path):\n"
                "        a = array.array('f', self.vals)\n"
                "        with open(path, 'wb') as f: f.write(a.tobytes())\n"
                "def asarray(vals, dtype=None): return _Arr(vals)\n"
                "def linspace(a, b, n): return [a + (b - a) * i / max(1, n - 1) for i in range(n)]\n"
                "def arange(n): return list(range(n))\n"
                "def interp(xs, xp, fp): return _Arr([float(x) for x in xs])\n",
                encoding="utf-8",
            )
            (stubs / "torch.py").write_text(
                "float32 = 'f32'\n"
                "class _Mps:\n"
                "    @staticmethod\n"
                "    def is_available(): return False\n"
                "class backends:\n"
                "    mps = _Mps()\n"
                "def manual_seed(_): pass\n",
                encoding="utf-8",
            )
            (stubs / "qwen_tts.py").write_text(
                "class Qwen3TTSModel:\n"
                "    @classmethod\n"
                "    def from_pretrained(cls, *a, **kw): return cls()\n"
                "    def generate_custom_voice(self, **kw):\n"
                "        sr = 12000 if kw['text'] == 'resample' else 24000\n"
                "        return [[0.25, 0.5, 0.75, 1.0]], sr\n",
                encoding="utf-8",
            )
            out1 = root / "a.f32"
            out2 = root / "b.f32"
            spec = root / "jobs.json"
            spec.write_text(
                json.dumps(
                    {
                        "speaker": "Serena",
                        "language": "Chinese",
                        "jobs": [
                            {"text": "native", "out": str(out1)},
                            {"text": "resample", "out": str(out2)},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["PYTHONPATH"] = str(stubs)
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "zh_tts.py"), str(spec)],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(res.stdout.splitlines(), ["1/2", "2/2"])
            a1 = array.array("f")
            a1.frombytes(out1.read_bytes())
            a2 = array.array("f")
            a2.frombytes(out2.read_bytes())
            self.assertEqual(len(a1), 4)
            self.assertEqual(len(a2), 8)


class SelftestContractTest(unittest.TestCase):
    def test_judge_and_minimal_fault_patterns(self):
        missed = []
        selftest.judge("hit", 1, "STE length exceeded", "STE length", missed)
        self.assertEqual(missed, [])
        selftest.judge("miss", 0, "ok", "STE length", missed)
        self.assertEqual(missed, ["miss"])

        clean = (EXAMPLES / "minimal.py").read_text(encoding="utf-8")
        for name, old, _, _ in selftest.SCRIPT_FAULTS:
            self.assertEqual(
                clean.count(old),
                1,
                f"fault {name!r} pattern {old!r} missing in minimal.py",
            )
        self.assertEqual(clean.count(selftest.SWAP[0]), 1)


class VerifyCliTest(unittest.TestCase):
    def _run_verify(
        self, tmp, *, missing_cue=False, lingering=False, bad_timing=False, bad_en=False
    ):
        root = Path(tmp)
        work = root / "work"
        work.mkdir()
        bin_dir = root / "bin"
        bin_dir.mkdir()
        home_dir = root / "home"
        whisper_dir = home_dir / ".local/share/video-explainer/whisper"
        whisper_dir.mkdir(parents=True)
        (whisper_dir / "ggml-base.en.bin").write_bytes(b"m")
        (whisper_dir / "ggml-small.bin").write_bytes(b"m")

        script = root / "tiny.py"
        script.write_text(
            'VOICE = "zh+en"\n'
            "FRAMES = [\n"
            '    ("F1", "body", [("Two plus 3 is 5.", "二加三等于五。")]),\n'
            '    ("F2", "body", [("Done now.", "好了。")]),\n'
            "]\n",
            encoding="utf-8",
        )
        video = root / "v.mp4"
        video.write_bytes(b"MP4")
        (work / "audio.wav").write_bytes(b"WAV")
        (work / "audio_en.wav").write_bytes(b"WAV")
        (work / "audio_zh.wav").write_bytes(b"WAV")
        (work / "problems.md").write_text("# Problems\n1. Q?\n", encoding="utf-8")
        (work / "pages.txt").write_text(
            "file 'p-1.png'\nduration 2.0000\nfile 'p-2.png'\nduration 2.0000\nfile 'p-2.png'\n",
            encoding="utf-8",
        )
        (work / "motion.json").write_text("[[1.8, 2.3]]", encoding="utf-8")
        (work / "subs.ass").write_text(
            "[Events]\n"
            "Dialogue: 0,0:00:00.50,0:00:01.50,Sub,,0,0,0,,Two plus 3 is 5.\n"
            "Dialogue: 0,0:00:02.50,0:00:03.50,Sub,,0,0,0,,Done now.\n"
            "Dialogue: 0,0:00:00.50,0:00:01.50,Zh,,0,0,0,,二加三等于五。\n",
            encoding="utf-8",
        )

        # Fake ffmpeg writes synthetic 4fps band.gray (480x25) and top.gray (192x88)
        ffmpeg_py = bin_dir / "ffmpeg"
        ffmpeg_py.write_text(
            "#!/usr/bin/env python3\n"
            "import pathlib, sys\n"
            "out = pathlib.Path(sys.argv[-1])\n"
            "if out.name == 'band.gray':\n"
            "    fs = 480 * 25\n"
            "    frames = []\n"
            "    for i in range(16):\n"
            "        t = i / 4\n"
            f"        dark = (0.5 <= t <= 1.5 and not {missing_cue!r}) or (2.5 <= t <= 3.5)\n"
            f"        if {lingering!r} and i == 8:\n"
            "            dark = True\n"
            "        val = 100 if dark else 255\n"
            "        frames.append(bytes([val] * fs))\n"
            "    out.write_bytes(b''.join(frames))\n"
            "elif out.name == 'top.gray':\n"
            "    fs = 192 * 88\n"
            "    frames = []\n"
            "    for i in range(16):\n"
            "        # Motion window [1.8, 2.3]: changes at i=8 (2.0s) and i=9 (2.25s) collapse to one change\n"
            f"        if {bad_timing!r}:\n"
            "            val = 0 if i < 4 else 100\n"
            "        else:\n"
            "            val = 0 if i < 8 else (50 if i == 8 else 100)\n"
            "        frames.append(bytes([val] * fs))\n"
            "    out.write_bytes(b''.join(frames))\n"
            "else:\n"
            "    out.write_bytes(b'OK')\n",
            encoding="utf-8",
        )
        ffmpeg_py.chmod(0o755)

        whisper_py = bin_dir / "whisper-cli"
        en_heard = (
            "wrong completely different words here"
            if bad_en
            else "2 plus three is five. Done now."
        )
        whisper_py.write_text(
            "#!/usr/bin/env python3\n"
            "import pathlib, sys\n"
            "of = sys.argv[sys.argv.index('-of') + 1]\n"
            "is_zh = '-l' in sys.argv\n"
            f"txt = '二加三等于五好了' if is_zh else {en_heard!r}\n"
            "pathlib.Path(of + '.txt').write_text(txt, encoding='utf-8')\n",
            encoding="utf-8",
        )
        whisper_py.chmod(0o755)

        env = os.environ.copy()
        env["PATH"] = f"{bin_dir}:{env['PATH']}"
        env["HOME"] = str(home_dir)
        res = subprocess.run(
            [
                sys.executable,
                "-I",
                str(SCRIPTS / "verify.py"),
                str(script),
                str(video),
                str(work),
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        return res, work

    def test_verify_clean_and_fault_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            res, work = self._run_verify(tmp)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("verify passed", res.stdout)
            self.assertIn("cues=2 missing=0 lingering=0", res.stdout)
            self.assertIn("slide_changes detected=1 expected=1", res.stdout)
            self.assertIn("transcript en: word_error_rate=0.000", res.stdout)
            self.assertIn("transcript zh: character_error_rate=0.000", res.stdout)
            learner = (work / "learner.md").read_text(encoding="utf-8")
            self.assertIn("01.png", learner)
            self.assertIn("02.png", learner)
            self.assertIn("1. Q?", learner)

        with tempfile.TemporaryDirectory() as tmp:
            res, _ = self._run_verify(tmp, missing_cue=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("missing=1", res.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            res, _ = self._run_verify(tmp, lingering=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("lingering=1", res.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            res, _ = self._run_verify(tmp, bad_timing=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("timing:", res.stderr)

        with tempfile.TemporaryDirectory() as tmp:
            res, _ = self._run_verify(tmp, bad_en=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("speech:", res.stderr)


if __name__ == "__main__":
    unittest.main()
