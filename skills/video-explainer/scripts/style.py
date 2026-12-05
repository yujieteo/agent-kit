#!/usr/bin/env python3
"""Readability checks for subtitle and question text: ASD-STE100 rules that a script can match, plus grade level.

The STE dictionary itself is not checked (it is a controlled document); long words outside TERMS stand in for it.
usage as a module: report(english_sentences, chinese_sentences, terms) -> (summary_line, details, errors)
"""

import re

PASSIVE = re.compile(
    r"\b(is|are|was|were|be|been|being)\s+(\w+ly\s+)?(\w+ed|known|seen|given|taken|shown|made|done|"
    r"found|kept|set|put|told|built|led|met|paid|sent|spent|held|brought|caught|taught|written)\b",
    re.I,
)
NOT_PASSIVE = {"tired", "needed", "based", "interested", "used"}


def syllables(word):
    w = word.lower()
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def words(s):
    return re.findall(r"[A-Za-z][A-Za-z'-]*|\d+", s)


def grade(sentences):
    ws = [w for s in sentences for w in words(s)]
    if not ws or not sentences:
        return 0.0
    syl = sum(syllables(w) for w in ws if not w.isdigit()) + sum(
        1 for w in ws if w.isdigit()
    )
    return 0.39 * len(ws) / len(sentences) + 11.8 * syl / len(ws) - 15.59


def report(en, zh, terms=()):
    terms = {t.lower() for t in terms}
    details, errors = [], []
    for s in en:
        n = len(words(s))
        if n > 25:
            errors.append(f"STE length: {n} words (descriptive max 25): {s}")
        elif n > 20:
            details.append(f"STE length: {n} words (procedural max 20): {s}")
        for m in PASSIVE.finditer(s):
            if m.group(3).lower() not in NOT_PASSIVE:
                details.append(f"STE active voice: passive '{m.group(0)}': {s}")
        ing = [
            w
            for w in words(s)
            if w.lower().endswith("ing")
            and len(w) > 4
            and w.lower() not in terms
            and w.lower()
            not in {
                "during",
                "nothing",
                "something",
                "everything",
                "anything",
                "thing",
                "things",
            }
        ]
        if ing:
            details.append(f"STE verb form: -ing {ing}: {s}")
        long = [w for w in words(s) if syllables(w) >= 4 and w.lower() not in terms]
        if long:
            details.append(f"long word {long}: {s}")
        g = grade([s])
        if g > 10:
            details.append(f"grade {g:.1f}: {s}")
    for s in zh:
        han = len(re.findall(r"[一-鿿]", s))
        if han > 32:
            details.append(f"zh long sentence ({han} characters): {s}")
    wps = sum(len(words(s)) for s in en) / max(1, len(en))
    line = (
        f"style: grade={grade(en):.1f} words_per_sentence={wps:.1f} notes={len(details)} errors={len(errors)} "
        f"(all in style.txt)"
    )
    return line, details, errors
