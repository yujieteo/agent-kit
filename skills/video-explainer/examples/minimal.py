# The bare script format, with every optional part. scripts/selftest.py plants faults in this file,
# so it must pass every check as it stands (build.py --check runs them without making speech).
TITLE = "Sums of odd numbers"
MINUTES = 1.5  # the length budget at 1x; the build stops a script that runs over it
# The source, next to this script: a PDF, or text with a form feed between pages. A frame that cites a page
# may say only numbers found on it, or numbers it lists as its own: {"own": ["1,200"]}.
SOURCE = "minimal_source.txt"

# Each chunk is spoken in Chinese (Serena), then again in English slowed to 75% for pronunciation.
VOICE = "zh+en"

KPS = {1: "The pattern"}

PROBLEMS = [
    (
        "What is 1 + 3 + 5 + 7 + 9 + 11?",
        "36, because it is the first 6 odd numbers, so 6 squared.",
    ),
]

TERMS = ["squared"]

FRAMES = [
    (
        None,
        r"""
\vspace{2.7cm}
\textbf{Sums of odd numbers}\\[0.15cm]
\zh{奇数之和}\\[0.15cm]
\dimtxt{One picture, one formula}
""",
        [
            (
                "Add the first few odd numbers and you always get a square.",
                "把前几个奇数相加，总会得到一个平方数。",
            ),
        ],
    ),
    (
        "The pattern",
        r"""
\[ 1+3+5=9=3^2 \]
\pause
\begin{tikzpicture}[x=3.4mm,y=3.4mm]
\foreach \i in {0,1,2} \foreach \j in {0,1,2} \fill[line] (\i,\j) rectangle +(0.9,0.9);
\begin{scope}[shift={({2*(1-\tval)},{2*(1-\tval)})}]
\foreach \j in {0,1,2} \fill[one] (3,\j) rectangle +(0.9,0.9);
\foreach \i in {0,1,2,3} \fill[one] (\i,3) rectangle +(0.9,0.9);
\end{scope}
\end{tikzpicture}
\pause
\[ \hl{1+3+\cdots+(2n-1)=n^2} \]
\pause

\hl{Practice:} what is $1+3+5+7+9+11$? \hfill \dimtxt{Page 2.}
\pause

$36=6^2$
""",
        [
            (
                "One plus 3 plus 5 is 9, and 9 is 3 squared.",
                "一加三加五等于九，九是三的平方。",
            ),
            (
                "Watch the next odd number, 7, arrive as an L of 7 squares. The 3 by 3 square becomes 4 by 4.",
                "看下一个奇数七，作为七个方块组成的L形加进来。三乘三的正方形变成四乘四。",
            ),
            (
                "In general, the first n odd numbers add up to {n^2|n squared}.",
                "一般来说，前n个奇数之和是n的平方。",
            ),
            (
                "Practice. What is the sum of the first 6 odd numbers? ||3",
                "练习。前六个奇数之和是多少？",
            ),
            ("It is 36, which is 6 squared.", "是三十六，也就是六的平方。"),
        ],
        {"serves": [1], "kp": 1, "motion": (1, 1.0, "out")},
    ),
    (
        "Review",
        r"""
\summary{The first $n$ odd numbers add up to $n^2$. \zh{前n个奇数之和是n的平方}}
""",
        [
            (
                "The first n odd numbers add up to {n^2|n squared}.",
                "前n个奇数之和是n的平方。",
            ),
        ],
    ),
]

QUESTIONS = {
    1: [
        {
            "id": "q0-1",
            "s": "What is the sum of the first n odd numbers?",
            "a": "n squared",
            "w": ["2n minus 1", "n times (n plus 1)"],
            "r": "Each odd number adds one row and one column to a square.",
            "p": "video",
        }
    ],
}
