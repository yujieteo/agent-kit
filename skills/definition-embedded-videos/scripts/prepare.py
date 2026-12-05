#!/usr/bin/env python3
"""Make a draft .beats file from a transcription, mechanically. Standard library only.

  prepare.py paper.tex  --out WORK/01-name.beats [--source "arXiv:1234.5678v1"]
  prepare.py chapter.md --out WORK/07-name.beats          (text or Markdown with $...$ formulas)

The model does not retype the source: this script copies the sentences, one per line, keeps each
formula as TeX, resolves \\ref numbers, and drops citations, labels, figures and the reference list.
What is left for the writer: the glossary, the spoken forms of formulas that build.py cannot say by
itself (PREFIX.say.txt), @scope lines, and a few marks.
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

MATH_ENVS = "equation|align|eqnarray|gather|multline|displaymath|flalign|alignat"
MULTIROW = {"align", "eqnarray", "gather", "alignat", "flalign"}
THEOREMISH = {
    "thm": "Theorem",
    "theorem": "Theorem",
    "lem": "Lemma",
    "lemma": "Lemma",
    "prop": "Proposition",
    "proposition": "Proposition",
    "cor": "Corollary",
    "corollary": "Corollary",
    "defn": "Definition",
    "definition": "Definition",
    "rem": "Remark",
    "remark": "Remark",
    "example": "Example",
    "conjecture": "Conjecture",
    "claim": "Claim",
    "fact": "Fact",
    "notation": "Notation",
}
DROP_ENVS = [
    "figure",
    "figure*",
    "table",
    "table*",
    "tabular",
    "tabular*",
    "thebibliography",
    "picture",
    "minipage",
]
ABBREV = r"(?:i\.e|e\.g|cf|resp|Fig|Figs|Eq|Eqs|Thm|Prop|Cor|Lem|Def|Sect|Sec|vs|et al|etc|loc|cit|op|No|p|pp|ch|Ch|Dr|Prof|St)\.$"


def brace(s, i):
    """s[i] is '{'. Return (inside, index after the matching '}')."""
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        depth += (c == "{") - (c == "}")
        if c == "}" and depth == 0:
            return s[i + 1 : j], j + 1
        j += 1
    return s[i + 1 :], len(s)


def strip_cmd_with_arg(s, name, keep=False, repl=""):
    """Remove \\name[opt]{arg} (keep=True keeps the argument text)."""
    rx = re.compile(r"\\" + name + r"\*?\s*(?:\[[^\]]*\]\s*)*(?=\{)")
    out, pos = [], 0
    for m in rx.finditer(s):
        if m.start() < pos:
            continue
        inner, end = brace(s, m.end())
        out.append(s[pos : m.start()])
        out.append(inner if keep else repl)
        pos = end
    out.append(s[pos:])
    return "".join(out)


def roman(n):
    out = ""
    for v, r in ((10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")):
        while n >= v:
            out, n = out + r, n - v
    return out


def load(path, seen=()):
    s = path.read_text(encoding="utf-8", errors="replace")
    s = re.sub(r"(?<!\\)%.*", "", s)
    # text inside the verbatim/comment package's comment environment is not in the paper
    s = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", s, flags=re.S)
    # \texorpdfstring{tex}{plain}: keep the TeX; \num{12345} (siunitx): the digits with thin-space groups
    B = r"((?:[^{}]|\{[^{}]*\})*)"
    s = re.sub(r"\\texorpdfstring\{" + B + r"\}\{" + B + r"\}", lambda m: m.group(1), s)
    s = re.sub(
        r"\\num\{(\d+)\}",
        lambda m: (
            m.group(1)
            if len(m.group(1)) < 5
            else "{,}".join(re.findall(r"\d{1,3}(?=(?:\d{3})*$)", m.group(1)))
        ),
        s,
    )

    def inp(m):
        name = m.group(1)
        f = path.parent / (name if name.endswith(".tex") else name + ".tex")
        return load(f, seen + (path,)) if f.exists() and f not in seen else ""

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", inp, s)


_NUM_RX = re.compile(
    r"\\(section|subsection|subsubsection)(\*?)\s*(?:\[[^\]]*\])?(?=\{)|\\begin\{([A-Za-z]+\*?)\}(\[[^\]]*\])?"
    r"|\\end\{([A-Za-z]+\*?)\}|\\label\{([^}]+)\}|\\item\b(\[[^\]]*\])?|\\appendix\b|\\\\|\\(?:nonumber|notag)\b"
)
_MATH_ENV_SET = set(MATH_ENVS.split("|"))


def _parse_theorems(pre):
    thm = {}  # env -> (printed name, counter name or None, within section?)
    for m in re.finditer(
        r"\\newtheorem(\*?)\{([^}]+)\}(?:\[([^\]]+)\])?\{([^}]+)\}(?:\[([^\]]+)\])?",
        pre,
    ):
        star, env, shared, name, within = m.groups()
        thm[env] = (name, None if star else (shared or env), bool(within))
    for env, (name, ctr, _within) in list(thm.items()):
        if ctr in thm and ctr != env:
            thm[env] = (name, ctr, thm[ctr][2])
    return thm


class _Numberer:
    def __init__(self, pre, first_section):
        self.thm = _parse_theorems(pre)
        self.eq_in_sec = bool(re.search(r"\\numberwithin\{equation\}\{section\}", pre))
        self.eq_in_ssec = bool(
            re.search(
                r"\\numberwithin\{equation\}\{subsection\}|\\@addtoreset\{equation\}\{subsection\}",
                pre,
            )
        )
        self.sec = [first_section - 1, 0, 0]
        self.counters = Counter()
        self.eq = 0
        self.labels = {}
        self.stack = []
        self.appendix = False

    def secnum(self, level):
        head = chr(64 + self.sec[0]) if self.appendix else str(self.sec[0])
        return ".".join([head] + [str(x) for x in self.sec[1 : level + 1]])

    def eqnum(self):
        if self.eq_in_ssec:
            return f"{self.secnum(1)}.{self.eq}"
        return f"{self.secnum(0)}.{self.eq}" if self.eq_in_sec else str(self.eq)

    def _reset_section_counters(self, level):
        for k in range(level + 1, 3):
            self.sec[k] = 0
        if self.eq_in_ssec and level <= 1:
            self.eq = 0
        if level != 0:
            return
        for _, ctr, within in self.thm.values():
            if within:
                self.counters[ctr] = 0
        if self.eq_in_sec:
            self.eq = 0

    def on_section(self, cmd, star):
        level = ["section", "subsection", "subsubsection"].index(cmd)
        if star:
            out = f"\\{cmd}\u27e6\u27e7"
        else:
            self.sec[level] += 1
            self._reset_section_counters(level)
            out = f"\\{cmd}\u27e6{self.secnum(level)}\u27e7"
        self.stack[:] = [x for x in self.stack if x["kind"] != "sec"] + [
            {"kind": "sec", "num": self.secnum(level)}
        ]
        return out

    def _begin_theorem(self, env, base, opt):
        name, ctr, within = self.thm.get(
            env,
            (
                THEOREMISH.get(base, base.capitalize()),
                None if env.endswith("*") else base,
                True,
            ),
        )
        if ctr == "equation":
            self.eq += 1
            num = self.eqnum()
        elif ctr:
            self.counters[ctr] += 1
            num = (
                f"{self.secnum(0)}.{self.counters[ctr]}"
                if within and self.sec[0]
                else str(self.counters[ctr])
            )
        else:
            num = ""
        self.stack.append({"kind": "thm", "num": num})
        return f"\\begin{{THM}}\u27e6{(name + ' ' + num).strip()}\u27e7" + (opt or "")

    def on_begin(self, env, opt, tok, end_pos):
        base = env.rstrip("*")
        if base in _MATH_ENV_SET:
            numbered = not env.endswith("*") and base != "displaymath"
            if numbered:
                self.eq += 1
            self.stack.append(
                {
                    "kind": "math",
                    "env": base,
                    "num": self.eqnum() if numbered else None,
                    "numbered": numbered,
                    "at": end_pos,
                }
            )
            tag = (
                f"\u27e6{self.eqnum()}\u27e7"
                if numbered and base in ("equation", "multline")
                else ""
            )
            return tok + tag
        if env in self.thm or base in THEOREMISH:
            return self._begin_theorem(env, base, opt)
        if base in ("enumerate", "itemize", "description"):
            style = opt or ""
            kind = (
                "none"
                if base != "enumerate"
                else (
                    "roman"
                    if re.search(r"roman|\bi\b|\(i\)", style)
                    else "alpha"
                    if re.search(r"alph|\(a\)|\ba\b", style)
                    else "arabic"
                )
            )
            self.stack.append({"kind": "list", "style": kind, "n": 0, "num": None})
            return "\\begin{LIST}"
        if base in ("figure", "table"):  # a \label inside gets the float's own number
            self.counters[base] += 1
            self.stack.append({"kind": "float", "num": str(self.counters[base])})
            return tok
        self.stack.append({"kind": "other", "env": env})
        return tok

    def on_end(self, env, tok):
        base = env.rstrip("*")
        if self.stack and self.stack[-1]["kind"] != "sec":
            self.stack.pop()
        if env in self.thm or base in THEOREMISH:
            return "\\end{THM}"
        if base in ("enumerate", "itemize", "description"):
            return "\\end{LIST}"
        return tok

    def on_item(self, opt):
        lst = next((x for x in reversed(self.stack) if x["kind"] == "list"), None)
        if opt:
            lab = opt[1:-1]
        elif lst and lst["style"] != "none":
            lst["n"] += 1
            formatted = {
                "roman": roman(lst["n"]),
                "alpha": chr(96 + lst["n"]),
                "arabic": str(lst["n"]),
            }[lst["style"]]
            lab = f"({formatted})"
        else:
            lab = ""
        if lst:
            lst["num"] = lab.strip("()") or None
        return f"\\item\u27e6{lab}\u27e7"

    def on_row_break(self, body, start, end, tok):
        top = self.stack[-1] if self.stack else None
        if top is None:
            return tok
        # Count a row break only at brace depth 0 (not inside \substack{..}) and not trailing before \end.
        seg = (
            re.sub(r"\\[{}]", "", body[top["at"] : start])
            if top.get("at") is not None
            else ""
        )
        row = (
            top["kind"] == "math"
            and top["numbered"]
            and top["env"] in MULTIROW
            and seg.count("{") == seg.count("}")
            and not re.match(r"\s*\\end\{", body[end:])
        )
        if row:
            self.eq += 1
            top["num"] = self.eqnum()
        return tok

    def step(self, body, m):
        tok = m.group(0)
        if m.group(1):
            return self.on_section(m.group(1), m.group(2))
        if m.group(3):
            return self.on_begin(m.group(3), m.group(4), tok, m.end())
        if m.group(5):
            return self.on_end(m.group(5), tok)
        if m.group(6):
            ctx = next((x for x in reversed(self.stack) if x.get("num")), None)
            self.labels[m.group(6)] = ctx["num"] if ctx else "?"
            return ""
        if tok.startswith("\\item"):
            return self.on_item(m.group(7))
        if tok == "\\appendix":
            self.appendix, self.sec[0] = True, 0
            return ""
        if tok == "\\\\":
            return self.on_row_break(body, m.start(), m.end(), tok)
        top = self.stack[-1] if self.stack else None
        if top and top["kind"] == "math" and top["numbered"]:
            self.eq -= 1
        return ""


def number(body, pre, first_section=1):
    """Pass 1: give sections, theorems, equations and list items their numbers; return the body with
    the numbers written in, and the label table."""
    num = _Numberer(pre, first_section)
    out, pos = [], 0
    for m in _NUM_RX.finditer(body):
        out.append(body[pos : m.start()])
        pos = m.end()
        out.append(num.step(body, m))
    out.append(body[pos:])
    return "".join(out), num.labels


LETTERS = {
    "oe": "\u0153",
    "OE": "\u0152",
    "ae": "\u00e6",
    "AE": "\u00c6",
    "ss": "\u00df",
    "o": "\u00f8",
    "O": "\u00d8",
    "aa": "\u00e5",
    "AA": "\u00c5",
    "l": "\u0142",
    "L": "\u0141",
    "i": "\u0131",
}
ACCENTS = {
    "'": "\u0301",
    "`": "\u0300",
    '"': "\u0308",
    "^": "\u0302",
    "~": "\u0303",
    "c": "\u0327",
    "v": "\u030c",
}


def text_clean(t, labels, macros, unknown):
    for name in (
        "label",
        "vspace",
        "hspace",
        "phantom",
        "url",
        "bibliographystyle",
        "bibliography",
        "thanks",
        "address",
        "email",
        "date",
        "keywords",
        "subjclass",
        "pagestyle",
        "thispagestyle",
        "setcounter",
        "includegraphics",
        "caption",
        "renewcommand",
        "hypersetup",
        "index",
        "color",
    ):
        t = strip_cmd_with_arg(t, name)
    t = re.sub(
        r"~?\\cite[a-z]*\*?\s*(?:\[[^\]]*\]\s*)*\{[^}]*\}", " [\u00b7]", t
    )  # shown as [·], said as "the cited work"
    t = re.sub(
        r"\\eqref\{([^}]+)\}", lambda m: "(" + labels.get(m.group(1), "?") + ")", t
    )
    t = re.sub(
        r"\\(?:ref|autoref|cref|Cref)\{([^}]+)\}",
        lambda m: labels.get(m.group(1), "?"),
        t,
    )
    t = re.sub(r"\\href\{[^}]*\}", "", t)
    for name, body in macros.items():
        t = re.sub(r"\\" + name + r"(?![A-Za-z])\s*(?:\{\})?", lambda m: body + " ", t)
    t = re.sub(
        r"\\(['`\"^~])\s*\{?([A-Za-z])\}?|\\([cv])(?:\s*\{([A-Za-z])\}|\s+([A-Za-z]))",
        lambda m: unicodedata.normalize(
            "NFC",
            (m.group(2) or m.group(4) or m.group(5))
            + ACCENTS[m.group(1) or m.group(3)],
        ),
        t,
    )
    for name, ch in LETTERS.items():
        t = re.sub(r"\\" + name + r"(?![A-Za-z])\s*(?:\{\})?", ch, t)
    t = re.sub(r"\\S(?![A-Za-z])\s*", "Section ", t)
    t = re.sub(r"\\(?:newline|linebreak|\\)(?:\[[^\]]*\])?|\\[,;:! ]|~", " ", t)
    t = re.sub(
        r"\\(?:noindent|medskip|bigskip|smallskip|hfill|vfill|newpage|clearpage|maketitle|tableofcontents|"
        r"centering|qed|qedhere|par|indent|break|small|large|Large|normalsize|footnotesize|it|em|bf|rm|sl|sc|tt|"
        r"itshape|bfseries|scshape|upshape|quad|qquad)\b\s*",
        " ",
        t,
    )
    t = re.sub(r"\\vskip\s*[\d.]+\s*\w+", " ", t)
    t = (
        t.replace("\\%", "%")
        .replace("\\&", "&")
        .replace("\\_", "_")
        .replace("\\#", "#")
    )
    t = (
        t.replace("---", "\u2014")
        .replace("--", "\u2013")
        .replace("``", "\u201c")
        .replace("''", "\u201d")
    )
    for m in re.finditer(r"\\([A-Za-z]+)", t):
        if m.group(1) not in ("item", "begin", "end"):
            unknown[m.group(1)] += 1
    t = re.sub(
        r"\\(?!item|begin|end)[A-Za-z]+\*?\s*(?:\[[^\]]*\])?", "", t
    )  # \emph{x} -> {x}; unknown commands go
    return t.replace("{", "").replace("}", "")


def math_clean(tex, env=None):
    tex = re.sub(r"\\label\{[^}]*\}|\\(?:nonumber|notag)\b|\\tag\{[^}]*\}", "", tex)
    num = re.search(
        "\u27e6([^\u27e7]*)\u27e7", tex
    )  # the display's number, shown at its right
    tex = re.sub("\u27e6[^\u27e7]*\u27e7", "", tex)
    if env in ("align", "alignat", "flalign", "eqnarray"):
        tex = (
            "\\begin{aligned}"
            + tex.replace("&=&", "&=").replace("& = &", "&=")
            + "\\end{aligned}"
        )
    elif env in ("gather", "multline"):
        tex = "\\begin{gathered}" + tex + "\\end{gathered}"
    tex = re.sub(r"\s+", " ", tex).strip()
    return tex + (r" \qquad \mathrm{(%s)}" % num.group(1) if num else "")


def dollars(s, keep):
    """Pair up $...$ and $$...$$ with a scanner. A regex goes wrong on "$a$$b$" and on one stray dollar."""
    out, i, n, text_from = [], 0, len(s), 0
    while i < n:
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c != "$":
            i += 1
            continue
        disp = s[i : i + 2] == "$$"
        j = i + (2 if disp else 1)
        start, close = j, None
        while j < n:
            if s[j] == "\\":
                j += 2
                continue
            if disp and s[j : j + 2] == "$$":
                close = j
                break
            if not disp and s[j] == "$":
                close = j
                break
            if not disp and s[j] == "\n" and re.match(r"\n[ \t]*\n", s[j:]):
                break  # blank line inside $...$: the dollar was stray
            j += 1
        if close is None:
            i += 2 if disp else 1  # leave a stray dollar in the text
            continue
        out.append(s[text_from:i])
        out.append(keep(s[start:close], disp))
        i = text_from = close + (2 if disp else 1)
    out.append(s[text_from:])
    return "".join(out)


def sentences(par):
    """Split a paragraph into sentences. Formula placeholders (\\x00I12\\x00, \\x00D12\\x00) count as words."""
    out, start = [], 0
    for m in re.finditer(
        r"[.?!][\u201d\")\]]?\s+(?=[A-Z\u201c(\x00])|\x00D\d+\x00\s+(?=[A-Z\u201c])",
        par,
    ):
        head = par[start : m.end()].rstrip()
        if re.search(ABBREV, head) or re.search(r"(?:^|\s)[A-Z]\.$", head):
            continue
        if head.endswith("\x00") and not m.group(0).startswith("\x00"):
            continue
        out.append(head)
        start = m.end()
    tail = par[start:].strip()
    if tail:
        out.append(tail)
    return out


_META_CMDS = (
    "title",
    "author",
    "address",
    "email",
    "date",
    "thanks",
    "subjclass",
    "keywords",
    "dedicatory",
)


@dataclass(frozen=True)
class TexMeta:
    title: str
    authors: list[str]
    macros: dict[str, str]


@dataclass(frozen=True)
class TexEmitContext:
    notes: list[str]
    math: list[tuple[str, bool]]
    labels: dict[str, str]
    macros: dict[str, str]
    unknown: Counter[str]
    lines: list[str]


def _extract_tex_meta(pre, body, fallback_title):
    combined = pre + body
    m = re.search(r"\\title\s*(?:\[[^\]]*\])?\s*\{", combined)
    title = brace(combined, m.end() - 1)[0] if m else fallback_title
    authors = []
    for m in re.finditer(r"\\author\s*(?:\[[^\]]*\])?\s*\{", combined):
        a = strip_cmd_with_arg(brace(combined, m.end() - 1)[0], "thanks")
        a = re.sub(
            r"\s+",
            " ",
            re.sub(r"\\footnote\{.*?\}|\$[^$]*\$|\\\\.*", " ", a, flags=re.S),
        )  # names only: addresses follow \\
        authors += [x.strip() for x in re.split(r"\\and\b|,| and ", a) if x.strip()]
    macros = {}
    for m in re.finditer(
        r"\\(?:re)?newcommand\*?\s*\{?\\([A-Za-z]+)\}?\s*(?=\{)|\\def\s*\\([A-Za-z]+)\s*(?=\{)",
        pre,
    ):
        val = brace(pre, m.end())[0]
        val = re.sub(
            r"\\(?:it|em|rm|bf|sl|xspace|textit|emph|textrm)\b|\\/|\\ |[{}]", " ", val
        ).strip()
        if val and "\\" not in val and "$" not in val and "#" not in val:
            macros[m.group(1) or m.group(2)] = re.sub(
                r"\s+", " ", val
            )  # text shorthands such as \ie -> i.e.
    return TexMeta(title, authors, macros)


def _extract_math(body):
    math = []

    def keep(tex, disp, env=None):
        math.append((math_clean(tex, env), disp))
        return f"\x00{'D' if disp else 'I'}{len(math) - 1}\x00"

    body = re.sub(
        r"\\begin\{(" + MATH_ENVS + r")(\*?)\}(?:\{\d+\})?(.*?)\\end\{\1\2\}",
        lambda m: keep(m.group(3), True, m.group(1)),
        body,
        flags=re.S,
    )
    body = re.sub(
        r"(?<!\\)\\\[(.*?)(?<!\\)\\\]",
        lambda m: keep(m.group(1), True),
        body,
        flags=re.S,
    )
    body = re.sub(r"\\\((.*?)\\\)", lambda m: keep(m.group(1), False), body, flags=re.S)
    return dollars(body, keep), math


def _strip_non_prose(body):
    for env in DROP_ENVS:
        e = re.escape(env)
        body = re.sub(
            r"\\begin\{" + e + r"\}.*?\\end\{" + e + r"\}",
            "\n\n\x02% [" + env.rstrip("*") + " omitted here]\x02\n\n",
            body,
            flags=re.S,
        )
    for name in _META_CMDS:
        body = strip_cmd_with_arg(body, name)
    notes = []
    while m := re.search(r"\\footnote\s*(?=\{)", body):
        inner, end = brace(body, m.end())
        notes.append(inner)
        body = body[: m.start()] + f"\x03{len(notes) - 1}\x03" + body[end:]
    return body, notes


def _rewrite_structure(body):
    body = re.sub(r"\\begin\{abstract\}", "\n\n\x02## Abstract\x02\n\n", body)
    body = re.sub(
        r"\\end\{abstract\}|\\begin\{(?:center|quote|quotation|flushleft|document)\}|\\end\{(?:center|quote|quotation|flushleft)\}",
        "\n\n",
        body,
    )
    while m := re.search(
        r"\\(section|subsection|subsubsection)\u27e6([^\u27e7]*)\u27e7\s*(?=\{)", body
    ):
        inner, end = brace(body, m.end())
        prefix = (m.group(2) + " ") if m.group(2) else ""
        rep = f"\n\n\x02## {prefix}\x04{inner}\x04\x02\n\n"
        body = body[: m.start()] + rep + body[end:]
    body = re.sub(
        r"\\paragraph\*?\s*\{([^}]*)\}",
        lambda m: "\n\n" + m.group(1).rstrip(". ") + ". ",
        body,
    )
    body = re.sub(r"\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}", "", body)
    body = re.sub(
        r"\\begin\{THM\}\u27e6([^\u27e7]*)\u27e7(?:\[([^\]]*)\])?",
        lambda m: (
            "\n\n" + m.group(1) + (f" ({m.group(2)})" if m.group(2) else "") + ". "
        ),
        body,
    )
    body = re.sub(
        r"\\begin\{proof\}(?:\[([^\]]*)\])?|\\proof\b",
        lambda m: "\n\n" + ((m.group(1) or "Proof").rstrip(".") + ". "),
        body,
    )
    body = re.sub(
        r"\\end\{THM\}|\\end\{proof\}|\\endproof\b|\\begin\{LIST\}|\\end\{LIST\}",
        "\n\n",
        body,
    )
    body = re.sub(
        r"\\item\u27e6([^\u27e7]*)\u27e7",
        lambda m: "\n\n" + (m.group(1) + " " if m.group(1) else ""),
        body,
    )
    return re.sub(
        r"\\begin\{[A-Za-z*]+\}(?:\[[^\]]*\])?|\\end\{[A-Za-z*]+\}", "\n\n", body
    )


def _header_lines(meta, source, labels):
    lines = [f"# {text_clean(meta.title, labels, meta.macros, Counter()).strip()}"]
    if meta.authors:
        joined = (
            ", ".join(meta.authors[:-1])
            + (" and " if len(meta.authors) > 1 else "")
            + meta.authors[-1]
        )
        lines.append(
            "@authors " + text_clean(joined, labels, meta.macros, Counter()).strip()
        )
    if source:
        lines.append("@source " + source)
    return lines


def _restore_math(t, math):
    def inline(m):
        tex, rest = math[int(m.group(1))][0], t[m.end() : m.end() + 2]
        name = re.fullmatch(r"([A-Za-z0-9]{1,3}|\*)(\^\*)?", tex)
        if name and re.match(
            r"-[A-Za-z]", rest
        ):  # "$K$-theory" is a name, not a formula: K-theory
            return name.group(1) + ("*" if name.group(2) else "")
        return "$" + tex + "$"

    t = re.sub(r"\x00I(\d+)\x00", inline, t)
    t = re.sub(
        r"\s*\x00D(\d+)\x00\s*",
        lambda m: " $$" + math[int(m.group(1))][0] + "$$ ",
        t,
    )
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\(\s*\)|\[\s*\]", "", t)
    return re.sub(r"\s+([,.;:?!)])", r"\1", re.sub(r"([(\[])\s+", r"\1", t))


def _emit_paragraph(par, ctx):
    par = re.sub(
        r"\s+", " ", text_clean(par, ctx.labels, ctx.macros, ctx.unknown)
    ).strip()
    for sent in sentences(par):
        fn = [int(k) for k in re.findall(r"\x03(\d+)\x03", sent)]
        sent = _restore_math(re.sub(r"\x03\d+\x03", "", sent), ctx.math)
        if sent and re.search(r"[A-Za-z$]", sent):
            ctx.lines.append(sent)
        for k in fn:  # a footnote is read right after its sentence
            _emit_paragraph(ctx.notes[k], ctx)


def _emit_piece(piece, skipping, ctx):
    if piece.startswith("\x02"):
        h = piece.strip("\x02")
        if "\x04" in h:
            a, t, _ = h.split("\x04")
            h = a + _restore_math(
                text_clean(t, ctx.labels, ctx.macros, ctx.unknown), ctx.math
            )
        skipping = bool(re.search(r"acknowledg", h, re.I))  # not part of the argument
        if not skipping:
            ctx.lines.append(h)
        return skipping
    if piece and not skipping:
        _emit_paragraph(piece, ctx)
    return skipping


def _emit_tex_body(body, ctx):
    skipping = False
    for chunk in re.split(r"\n\s*\n", body):
        chunk = chunk.strip()
        if not chunk:
            continue
        ctx.lines.append("")
        for piece in re.split(r"(\x02.*?\x02)", chunk, flags=re.S):
            skipping = _emit_piece(piece.strip(), skipping, ctx)


def from_tex(path, source, first_section=1):
    s = load(path)
    s = re.sub(r"\\iffalse.*?\\fi\b", "", s, flags=re.S)
    pre, _, body = s.partition("\\begin{document}")
    body = body.split("\\end{document}")[0]
    body = re.split(
        r"\\begin\{thebibliography\}|\\bibliography\{|\\printbibliography", body
    )[0]
    meta = _extract_tex_meta(pre, body, path.stem)
    body, labels = number(body, pre, first_section)
    body, math = _extract_math(body)
    body, notes = _strip_non_prose(body)
    body = _rewrite_structure(body)
    lines = _header_lines(meta, source, labels)
    unknown = Counter()
    ctx = TexEmitContext(notes, math, labels, meta.macros, unknown, lines)
    _emit_tex_body(body, ctx)
    return lines, unknown, len(math)


def from_text(path, source):
    """A .md or .txt transcription: its headings are kept as written, with no section numbers."""
    lines, math = [], 0
    text = path.read_text(encoding="utf-8", errors="replace")
    for chunk in re.split(r"\n\s*\n", text):
        chunk = chunk.strip()
        if not chunk:
            continue
        lines.append("")
        if chunk.startswith("#"):
            first, _, body = chunk.partition("\n")
            level, _, t = first.partition(" ")
            lines.append(
                (
                    "# "
                    if level == "#" and not any(line.startswith("# ") for line in lines)
                    else "## "
                )
                + t.strip()
            )
            chunk = body.strip()
            if not chunk:
                continue
            lines.append("")
        held = []

        def keep(m):
            held.append(m.group(0))
            return (
                f"\x00{'D' if m.group(0).startswith('$$') else 'I'}{len(held) - 1}\x00"
            )

        par = re.sub(r"\$\$.*?\$\$|(?<!\\)\$.+?(?<!\\)\$", keep, chunk, flags=re.S)
        for sent in sentences(re.sub(r"\s+", " ", par)):
            lines.append(
                re.sub(
                    r"\x00[DI](\d+)\x00",
                    lambda m: re.sub(r"\s+", " ", held[int(m.group(1))]),
                    sent,
                )
            )
        math += len(held)
    if source:
        idx = next((i + 1 for i, line in enumerate(lines) if line.startswith("# ")), 0)
        lines.insert(idx, "@source " + source)
    return lines, Counter(), math


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("src", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument(
        "--source", default="", help="the @source line, e.g. arXiv:1809.09936v1"
    )
    ap.add_argument(
        "--force", action="store_true", help="overwrite an existing .beats file"
    )
    ap.add_argument(
        "--first-section",
        type=int,
        help="LaTeX only: number of the first \\section (default 1; 0 when the printed version leaves "
        "the introduction unnumbered)",
    )
    a = ap.parse_args()
    tex = a.src.suffix == ".tex"
    if a.first_section is not None and not tex:
        ap.error(
            "--first-section works only for a .tex source: a .md or .txt source keeps its headings "
            "as written and numbers no sections"
        )
    if a.out.exists() and not a.force:
        sys.exit(f"{a.out} exists. It may hold hand edits. Use --force to overwrite.")
    if tex:
        lines, unknown, nmath = from_tex(
            a.src, a.source, 1 if a.first_section is None else a.first_section
        )
    else:
        lines, unknown, nmath = from_text(a.src, a.source)
    out, blank = [], False
    for line in lines:  # one blank line between paragraphs, none doubled
        if line == "":
            blank = True
            continue
        if blank and out:
            out.append("")
        blank = False
        out.append(line)
    a.out.write_text("\n".join(out) + "\n")
    n = sum(1 for line in out if line and line[0] not in "#@%")
    print(
        f"{a.out.name}: {n} sentences, {sum(line.startswith('## ') for line in out)} headings, {nmath} formulas"
    )
    if unknown:
        print(
            "  commands dropped from the text (check the ones that carry words):",
            ", ".join(f"\\{k} x{v}" for k, v in unknown.most_common(25)),
        )


if __name__ == "__main__":
    main()
