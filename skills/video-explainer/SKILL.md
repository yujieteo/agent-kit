---
name: video-explainer
description: Author and render one narrated slide-video explainer from scratch, with natural local voices that say each point in Chinese and then in slow English (or one language), burned-in English and Chinese subtitles, chapters, and the owner's design system, built on The Math Academy Way so the viewer practises inside the video. Use this whenever the user asks for a video explainer, an explainer series, "videos per topic", videos made from a reading list, a folder of books or a lecture's slides, or a remake of existing explainer videos, even if they only say "make a video on X" or "turn this into a video". Do not use it to find existing lectures, to edit footage, or to make promotional video.
---

# Video explainer

Write the video yourself. The product is one video (slides PDF on request).

The viewer watches at 2x and wants the most mastery for the least effort. Watching is not learning; retrieval is. So the viewer answers a question at least every five minutes, and the proof is a test days later, not a passing build. Read `references/learning.md` before you plan: the evidence for each rule, and its limits.

`SKILL_DIR` is the base directory shown when this skill loads. Quote every path.

## Setup, once per machine

```bash
bash "$SKILL_DIR/scripts/setup.sh"
```

It installs the English voice (Phonon 31M) and fonttools, and makes static Inter from the site's font. Chinese narration needs Qwen3-TTS 0.6B CustomVoice (Qwen team, Apache 2.0) in `~/.local/share/video-explainer/zh-venv` (`uv pip install qwen-tts`). The transcript check needs Homebrew `whisper-cpp` with `ggml-base.en.bin`, or `ggml-small.bin` for Chinese. macOS only.

## Plan, from the exam back

Start from raw material: the assessment (rubric, past papers), the primary source with page or slide numbers, and real wrong answers. Do not follow the source's order.

1. `PROBLEMS`: 3 to 5 problems in the assessment's format, with model answers. Hold them out: practice uses other cases. Run the cold pre-test (check 5) first. Its wrong answers are the misconceptions to break.
2. Knowledge points (`KPS`, `"kp"` per frame; each is a chapter): the steps a novice takes to solve the problems, and nothing else. Each has a minimal explanation, a worked example, then practice: a question chunk ending in ` ||3` or more, then the answer with one sentence of why. Every frame but the first and last names the problems it serves (`"serves"`).
3. `MINUTES`: the length at 1x, set first. `zh+en` speaks about 60 English words a minute.
4. The spine: one sentence that holds the whole video, said early. Name its 2 to 4 parts in `SPINE = ["Path", "People", "Level"]` and mark the current part with `\spinebar{n}`. Do not build your own bar.

Then shape the knowledge points:

- Hook with a prediction the viewer makes before the answer.
- Name the main misconception and break it.
- Fade the examples: full, half, then the viewer's turn.
- Never give two confusable things one label. Contrast confusable pairs with a question that only the distinction answers.
- Reuse the same case across knowledge points (layering). A classification skill gets a fixed procedure, such as a flowchart.
- End with a mixed Review chapter (questions from every knowledge point, neighbours differ) and a recap that says when to redo Review: in two days for an exam within ten days, a week for one a month away.
- Cut sentences the next practice does not need.

**Fun:** a curiosity gap, a role for the viewer, one recurring case, small wins. Warm, plain tone; no hype.

## The script

One Python file. Read `examples/minimal.py` first; `examples/math_langlands.py` shows diagrams and tables, `examples/history_ergodicity.py` charts.

- `FRAMES`: `(title, latex_body, [chunks], meta)`. Number of `\pause` + 1 = number of chunks. `meta`: `serves`, `kp`, `motion`, `own`.
- A chunk is `"english"` or `("english", "中文")`, one Chinese sentence (。？！) per English sentence.
- `VOICE = "zh+en"` (the owner's default for bilingual work) says each chunk in Chinese, then in English. The English pass is for pronunciation: Easton slowed to 75% (`EN_TEMPO`), with longer gaps. The Chinese voice is Serena, pitched 10% higher (`ZH_PITCH` 1.10). The owner chose both by ear; keep them. `"zh"` or `"en"` gives one language. Subtitles follow whichever voice speaks.
- `TITLE`, `MINUTES`, `SOURCE`, `KPS`, `PROBLEMS`, `QUESTIONS` (mastery-drill format, written to `drill.html`), `TERMS` (allowed long words), `PRON`.

**Words.** English follows ASD-STE100 where a script can check it: sentences of 20 words or fewer, active voice, no -ing verb forms, one idea each, common words. Keep the reading grade as low as the terms allow; read `style.txt`. Write what is spoken ("x cubed"); `{shown|spoken}` splits subtitle from speech. Chinese uses short sentences, common words and standard WHO or textbook terms. In Chinese narration, say exam terms in English once, then in Chinese ("human mobility，人员流动").

## Design

The look is teoyujie.org: its tokens, Inter, a light page, one left-aligned column, one text size, hierarchy by weight and gray. Take values from the served `style.css`.

**Colour is restrained and means one thing.** Two hues: `\one{}` blue and `\two{}` orange. Give each one meaning for the whole video and say it once. Everything else is ink or gray. Never let colour carry meaning alone.

**Pictures carry ideas (dual coding).** Use `\icon[colour]{name}` (plane, cart, phone, sun, coins, person, family, block, clinic, system, thermo, virus, globe), white `card` shapes, flowcharts for decisions, and tables on cards. One picture per knowledge point at least. Label illustrations "A picture, not data".

**Motion explains**, after Emil Kowalski's skills (github.com/emilkowalski/skills at `a81dbca`: `animate`, `choreograph`). Animate only what the viewer must see change: travel along a path, accumulation, cause then effect, a move between levels. Reveals are cuts, because they happen dozens of times. One lead mover per frame; supports move less and start at different times. `{"motion": (chunk, seconds, "out" | "inout")}` eases `\tval` from 0 to 1: "out" for arriving, "inout" for moving on screen, 0.8 to 1.6 s at 1x. Start the narration of that chunk with "Watch".

Macros: `\hl{}`, `\dimtxt{}`, `\zh{}`, `\one{}`, `\two{}`, `\summary{}`, `\quoteline{}` (at most 2), `\spinebar{}`, `\icon{}`. In scripts, no `\Huge`, `\Large`, `\textcolor` or `\begin{center}`.

## Accuracy

State only facts in the source or confirmed, with the slide or page in a dim note (`\dimtxt{Slide 12.}`). With `SOURCE` set (a PDF, or text with form feeds), the build stops a frame that cites a page and says a number the page lacks. Compute every other number and list it in the frame's `"own"`. A practice question has one defensible answer.

## Build

```bash
PY=~/.local/share/video-explainer/venv/bin/python
"$PY" -I "$SKILL_DIR/scripts/build.py" --check script.py "out.mp4" "$WORK" 2>&1 | grep -v CoreText | tail -8
"$PY" -I "$SKILL_DIR/scripts/build.py" script.py "out.mp4" "$WORK" 2>&1 | grep -v CoreText | tail -8
python3 -I "$SKILL_DIR/scripts/verify.py" script.py "out.mp4" "$WORK"
```

`--check` takes seconds and makes no speech. Repeat it until it passes and you have viewed every `sheet*.png` and one frame per motion. Then build in full, in the background, one build at a time, with a separate `$WORK` per video. `--audio-only` stops before the video. Deliver `slides.pdf` (one page per frame); `steps.pdf` has one page per reveal.

## Checks other than you

1. **`--check`:** plan, sentence length, forecast against `MINUTES`, numbers against `SOURCE`, glyphs, nothing below y=900, two hues. Inspect the overfull boxes it lists.
2. **verify.py:** cues drawn, none lingering, slides change on time, speech heard; exit 1 on a fault. Read `heard_diff_zh.txt` and `heard_diff_en.txt` and fix misread names and terms. A word lost at the start of a sentence means a soft onset: start that sentence with a short word.
3. **selftest.py** (run with `$PY` after any change to the scripts) plants one fault per check and fails if one gets through. A new check, or an owner correction, needs a planted fault.
4. **Source audit:** a fresh subagent checks every claim, translation and practice answer against the source, without your reasoning.
5. **Learner gain,** on a different model. Before you write: a fresh subagent answers `problems.md` cold. After verify: another gets only `learner.md`, made from the video's frames and heard words. A third marks both against `answers.md`, blind. Fix the video where the second fails.
6. **The owner, days later:** a sheet of held-out questions in the exam's format. The owner's score without notes is the result. Ask for it.

## Series

Pilot one video; get a yes first. Then read `references/batch.md`; for history, `references/history.md`.

## Report

State duration against `MINUTES`, spine, problems, chapters, each check's outcome with pre and post marks per problem, and what is unconfirmed: the audio unheard, the learner a model, no expert review, no owner score yet.
