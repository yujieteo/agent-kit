# Producing a series

Use this after the user has approved a pilot video.

## Organize

Write one series brief in the work area. It holds what every author needs and nothing about any single video:

- the viewer's background and the ordered list of videos;
- paths for scripts, videos and work directories, as absolute quoted paths;
- which earlier videos may be cited, and how;
- any change to the shape in SKILL.md.

Give each video a two-digit number and a slug: `NN_slug.py`, `NN-slug.mp4`, work directory `tNN`. Render in the work area. Copy to the delivery folder only at the end, so a failure never leaves a half-replaced folder.

## Delegate

Give each video to one subagent, at most 4 at once, because local speech synthesis and a 16 GB machine are the bottleneck. Tell each author:

- to load this skill, then read the series brief and the example scripts;
- its number, slug and topic;
- to touch only its own script, video and work directory, and never the shared renderer or the brief;
- to pass `build.py --check` and view the sheets before any full build, and to use at most three full builds, so it finishes before it runs out of context;
- to queue full builds, one at a time on this machine: in the first series two builds at once corrupted a video;
- to wait for a long build and read the result itself before reporting;
- to report: path, duration, frames, the spine in one sentence, the verify outcome, what it computed, and any claim it could not confirm.

Tell authors that a topic in the brief is a suggestion and that the brief itself can be wrong. They should check its mathematics and facts rather than follow them. In the first series, authors caught two errors in the brief this way.

Earlier videos can be cited only if their scripts exist. Otherwise refer to the topic ("the video on etale cohomology"), never to a specific example in it. Never refer forward as if the viewer has seen a later video.

## Review each video yourself

An author's report is a claim, not proof.

- Rerun `verify.py` or read its output.
- View the contact sheets.
- Check that facts shared between videos agree, especially citations, dates and page numbers. Two authors working separately can give the same paper different details.
- Fix small problems yourself. Do not launch a new author to fix a label.

Send each finished video to the user as it passes, with one line on its spine and anything unusual the author found.

## Deliver

1. Check that every file has the expected resolution, an audio track and a sensible duration.
2. Copy to the delivery folder. When replacing, match every old filename to a new file and report any unmatched one.
3. Confirm the copies are byte-identical.
4. Keep the old source files unless told otherwise.
5. Keep the scripts and the brief next to the videos, so a later session can continue the series.

State the total count and hours, what was replaced and what is new, and the limits: audio unheard, no expert review, and which sources were secondary.
