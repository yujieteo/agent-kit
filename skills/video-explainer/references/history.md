# History, humanities and "model applied to events" videos

Read this as well as SKILL.md. Where they differ, this file wins.

Typical form: one historical case and one mathematical lens, both taught. Use real mathematics at the viewer's level and derive it on the slide.

## Sources

- Use local PDFs first. `pdftotext -f A -l B file.pdf out.txt` into the work directory. Extract only what you need and search the text; do not read whole books. A scan with no text layer cannot be used this way, so say so.
- Treat an old script or summary as a draft that may be wrong. Check its facts. The first remake series corrected real errors in the old videos.
- A proposed topic is a suggestion. If the source does not support the story, choose a closer case and say so in your report.

## Accuracy

- Every specific fact (date, number, name, event) needs a source you actually consulted, local or from the web. Name it in a dim note on the slide, such as `\dimtxt{Ammianus 31.13}`, with book and chapter when you have them.
- Ancient numbers are unreliable. Say so when you use one, and give the range when modern estimates differ.
- Where scholars disagree, say that they disagree.
- A lens is an analogy to a model. Separate three things plainly: what the source says, what the model proves, and what you infer by applying the model. No historical event "proves" a model.
- If the source cuts against the video's framing, say so in the video. Do not trim the source to fit.
- Model charts are illustrations. Every frame with a model chart carries the dim note "Model, not historical data."

## Attributing a modern author's ideas

- Do not attribute words or views to an author that you cannot source. Name the concept and its book only when you are sure.
- If the author's books are not available, say in your report that attributions come from memory or summaries. For a series built on one thinker, the title frame's second `\dimtxt` line reads like: "Uses Taleb's concepts; not his words."

## Copyright

Paraphrase modern authors and translations. A short quotation of under 15 words from a pre-1930 translation is fine, at most 3 in a video, with the source named.

## Charts

Compute with Python using a fixed seed. Paste the values in and draw with TikZ, for example `\draw plot coordinates {...}`, on a white rounded card. See `examples/history_ergodicity.py`.

## Changes to the shape

- Recap frame title: `The whole idea`.
- Next reads come from the owner's shelves or the source folder when there are any. Say "from your shelves" only for works a catalogue actually lists.
- Target 1700 to 2300 spoken words, 11 to 15 minutes. If the case supports less, end sooner and let the mathematics carry more.
