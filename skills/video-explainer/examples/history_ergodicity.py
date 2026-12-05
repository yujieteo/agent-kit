MINUTES = 13  # the length budget at 1x
PRON = {
    "Saleh": "Sah-leh",
    "Saleh's": "Sah-leh's",
    "Ammianus": "Ammy-ay-nus",
    "Taleb": "Tah-leb",
    "Taleb's": "Tah-leb's",
    "Gell-Mann": "Gell Man",
    "Jovian": "Joe-vee-an",
    "Jovian's": "Joe-vee-an's",
    "Valens": "Vay-lenz",
    "Birkhoff": "Birk-hoff",
    "Birkhoff's": "Birk-hoff's",
    "Meier": "My-er",
    "Scarre": "Scar",
}

FRAMES = [
    (
        None,
        r"""
\vspace{2.7cm}
\textbf{The emperor's average}\\[0.15cm]
\dimtxt{Ergodicity: the office and the holder}\\[0.15cm]
\dimtxt{Uses Taleb's concepts; not his words.}
""",
        [
            "Of 69 Roman rulers, 43 died by violence. Yet the office went on being filled for centuries. This video explains why both facts can stand together. The tool is ergodicity. It is the difference between an average over many people and an average along one life. Every model here is an illustration. None of them is evidence about Rome.",
        ],
    ),
    (
        "A dangerous job",
        r"""
\vspace*{-0.3cm}
\[ \hl{43\text{ of }69}\ \text{rulers died violently:}\quad 43/69=62\% \]
\dimtxt{Saleh, Palgrave Communications 5 (2019), article 155. Unified empire, Augustus to Theodosius (d.\ 395). Senate-confirmed rulers only.}
\pause

\vspace{0.3cm}
Violent means assassination, suicide, or combat.
\pause

\vspace{0.3cm}
Still free of violent death: \ after $3$ years $\hl{64\%}$, \ after $7$ years $\hl{50\%}$.

\dimtxt{Kaplan-Meier estimates. Natural deaths are censored, so these are not raw shares. Ancient causes of death are not always certain.}
""",
        [
            "Joseph Saleh, an engineer at Georgia Tech, studied the 69 rulers of the unified Roman Empire. His list runs from Augustus to Theodosius. It counts only rulers the senate confirmed. Of the 69, 43 died by violence. That is 62 percent.",
            "Violent here means assassination, suicide, or death in combat.",
            "He used the tools of reliability engineering. After 3 years in office, the chance of not yet having met a violent death is 64 percent. After 7 years, it is 50 percent. A natural death counts as a censored observation, the way a machine removed from a test is censored. So these numbers are not raw shares of the 69.",
        ],
    ),
    (
        "A coin you can check by hand",
        r"""
\vspace*{-0.2cm}
\[ W\mapsto 1.5\,W\ \ \text{(heads)}\qquad W\mapsto 0.6\,W\ \ \text{(tails)}\qquad W_0=1 \]
\pause
\vspace{0.1cm}
\renewcommand\arraystretch{1.25}
\begin{tabular}{l|*{4}{p{1.5cm}}}
two flips & HH & HT & TH & TT\\\hline
$W_2$ & $2.25$ & $0.90$ & $0.90$ & $0.36$
\end{tabular}
\pause
\[ \text{mean}=\tfrac14(2.25+0.9+0.9+0.36)=\hl{1.1025}=1.05^2 \]
\pause
\[ \text{median}=\hl{0.90}\qquad\text{three of the four paths lose} \]
""",
        [
            "Here is a toy gamble, unrelated to Rome. Each round a fair coin multiplies your stake by {1.5|1 point 5} or by {0.6|point 6}.",
            "Two flips give four paths. Heads twice gives {2.25|2 point 2 5}. One of each gives {0.9|point 9}, in either order. Tails twice gives {0.36|point 3 6}.",
            "Average the four. You get {1.1025|1 point 1 0 2 5}, which is {1.05|1 point 0 5} squared. The expected stake grows 5 percent each round.",
            "But the median is {0.9|point 9}. Three paths out of four lose money. One win and one loss together multiply you by {0.9|point 9}, in either order.",
        ],
    ),
    (
        "The spine",
        r"""
\vspace{0.3cm}
\quoteline{An average over the holders of an office is not an average along one holder's life.}
\pause

\vspace{0.4cm}
\hl{Ensemble average}: across many people, at one time.

\hl{Time average}: along one path, over many times.
\pause

\vspace{0.4cm}
\hl{Ergodic} means the two agree. When they do not, the ensemble number describes the office, and it does not describe the path.
""",
        [
            "Here is the spine of this video. The average over everyone who holds a position is not the average along the life of one person who holds it.",
            "An ensemble average runs across many people at one moment. A time average runs along one path, over many moments.",
            "We call a process ergodic when the two averages agree. When they disagree, the ensemble number describes the office. It does not describe what happens along any single path.",
        ],
    ),
    (
        "A hundred flips",
        r"""
\vspace{0.05cm}
\begin{tikzpicture}
\fill[white,draw=line,rounded corners=1mm,line width=.1mm] (0,0) rectangle (13.3,3.5);
\draw[dim,line width=.15mm] (1.1,0.4) -- (12.9,0.4);
\draw[dim,line width=.15mm] (1.1,0.4) -- (1.1,3.3);
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.15) (2.28,2.13) (2.52,2.24) (2.75,2.36) (2.99,2.22) (3.22,2.07) (3.46,1.93) (3.70,2.04) (3.93,2.03) (4.17,2.01) (4.40,2.00) (4.64,1.86) (4.88,1.97) (5.11,2.08) (5.35,2.07) (5.58,2.18) (5.82,2.17) (6.06,2.15) (6.29,2.01) (6.53,1.87) (6.76,1.85) (7.00,1.71) (7.24,1.69) (7.47,1.81) (7.71,1.92) (7.94,1.91) (8.18,1.76) (8.42,1.62) (8.65,1.61) (8.89,1.72) (9.12,1.83) (9.36,1.82) (9.60,1.80) (9.83,1.66) (10.07,1.64) (10.30,1.50) (10.54,1.49) (10.78,1.47) (11.01,1.46) (11.25,1.31) (11.48,1.30) (11.72,1.41) (11.96,1.40) (12.19,1.38) (12.43,1.37) (12.66,1.48) (12.90,1.60)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.02) (2.28,2.00) (2.52,1.86) (2.75,1.85) (2.99,1.83) (3.22,1.82) (3.46,1.80) (3.70,1.79) (3.93,1.64) (4.17,1.63) (4.40,1.74) (4.64,1.86) (4.88,1.71) (5.11,1.83) (5.35,1.81) (5.58,1.67) (5.82,1.53) (6.06,1.38) (6.29,1.37) (6.53,1.35) (6.76,1.47) (7.00,1.32) (7.24,1.31) (7.47,1.17) (7.71,1.02) (7.94,1.14) (8.18,1.25) (8.42,1.24) (8.65,1.22) (8.89,1.21) (9.12,1.06) (9.36,1.05) (9.60,1.03) (9.83,1.02) (10.07,1.13) (10.30,0.99) (10.54,0.97) (10.78,0.83) (11.01,0.69) (11.25,0.67) (11.48,0.79) (11.72,0.90) (11.96,0.89) (12.19,0.87) (12.43,0.86) (12.66,0.97) (12.90,0.83)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.02) (2.28,2.00) (2.52,2.12) (2.75,2.10) (2.99,2.09) (3.22,1.94) (3.46,1.93) (3.70,1.91) (3.93,1.77) (4.17,1.76) (4.40,1.61) (4.64,1.47) (4.88,1.46) (5.11,1.31) (5.35,1.43) (5.58,1.41) (5.82,1.27) (6.06,1.38) (6.29,1.37) (6.53,1.48) (6.76,1.47) (7.00,1.45) (7.24,1.44) (7.47,1.55) (7.71,1.66) (7.94,1.65) (8.18,1.63) (8.42,1.62) (8.65,1.73) (8.89,1.85) (9.12,1.83) (9.36,1.82) (9.60,1.80) (9.83,1.79) (10.07,1.77) (10.30,1.76) (10.54,1.62) (10.78,1.60) (11.01,1.59) (11.25,1.57) (11.48,1.56) (11.72,1.41) (11.96,1.53) (12.19,1.38) (12.43,1.24) (12.66,1.10) (12.90,1.08)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.18) (1.81,2.16) (2.04,2.27) (2.28,2.26) (2.52,2.24) (2.75,2.10) (2.99,2.09) (3.22,2.07) (3.46,2.06) (3.70,2.04) (3.93,1.90) (4.17,1.89) (4.40,1.87) (4.64,1.98) (4.88,1.97) (5.11,1.95) (5.35,1.94) (5.58,1.92) (5.82,2.04) (6.06,2.15) (6.29,2.14) (6.53,2.12) (6.76,1.98) (7.00,2.09) (7.24,2.21) (7.47,2.19) (7.71,2.31) (7.94,2.29) (8.18,2.28) (8.42,2.26) (8.65,2.25) (8.89,2.10) (9.12,2.09) (9.36,2.07) (9.60,2.19) (9.83,2.04) (10.07,2.03) (10.30,2.01) (10.54,2.00) (10.78,2.11) (11.01,2.10) (11.25,2.21) (11.48,2.07) (11.72,1.93) (11.96,1.78) (12.19,1.64) (12.43,1.75) (12.66,1.74) (12.90,1.60)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.15) (2.28,2.13) (2.52,1.99) (2.75,1.97) (2.99,1.96) (3.22,1.94) (3.46,1.93) (3.70,1.79) (3.93,1.77) (4.17,1.76) (4.40,1.87) (4.64,1.73) (4.88,1.71) (5.11,1.57) (5.35,1.56) (5.58,1.54) (5.82,1.53) (6.06,1.51) (6.29,1.50) (6.53,1.61) (6.76,1.47) (7.00,1.32) (7.24,1.31) (7.47,1.17) (7.71,1.15) (7.94,1.14) (8.18,1.12) (8.42,1.11) (8.65,1.09) (8.89,1.08) (9.12,0.93) (9.36,0.92) (9.60,1.03) (9.83,0.89) (10.07,0.75) (10.30,0.60) (10.54,0.72) (10.78,0.83) (11.01,0.82) (11.25,0.93) (11.48,0.92) (11.72,0.77) (11.96,0.89) (12.19,0.87) (12.43,0.86) (12.66,0.84) (12.90,0.96)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.27) (2.28,2.39) (2.52,2.24) (2.75,2.23) (2.99,2.22) (3.22,2.20) (3.46,2.19) (3.70,2.17) (3.93,2.28) (4.17,2.14) (4.40,2.13) (4.64,2.24) (4.88,2.35) (5.11,2.34) (5.35,2.32) (5.58,2.44) (5.82,2.42) (6.06,2.28) (6.29,2.14) (6.53,2.12) (6.76,2.24) (7.00,2.35) (7.24,2.33) (7.47,2.45) (7.71,2.56) (7.94,2.55) (8.18,2.66) (8.42,2.77) (8.65,2.89) (8.89,2.87) (9.12,2.86) (9.36,2.97) (9.60,2.96) (9.83,2.81) (10.07,2.80) (10.30,2.66) (10.54,2.64) (10.78,2.50) (11.01,2.61) (11.25,2.60) (11.48,2.45) (11.72,2.31) (11.96,2.17) (12.19,2.03) (12.43,2.01) (12.66,2.00) (12.90,1.98)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.30) (1.81,2.42) (2.04,2.53) (2.28,2.52) (2.52,2.37) (2.75,2.36) (2.99,2.34) (3.22,2.46) (3.46,2.31) (3.70,2.43) (3.93,2.41) (4.17,2.40) (4.40,2.38) (4.64,2.37) (4.88,2.23) (5.11,2.34) (5.35,2.20) (5.58,2.18) (5.82,2.17) (6.06,2.15) (6.29,2.01) (6.53,1.99) (6.76,1.98) (7.00,1.96) (7.24,1.95) (7.47,1.94) (7.71,1.92) (7.94,2.03) (8.18,2.15) (8.42,2.26) (8.65,2.37) (8.89,2.49) (9.12,2.34) (9.36,2.33) (9.60,2.32) (9.83,2.30) (10.07,2.29) (10.30,2.27) (10.54,2.13) (10.78,2.11) (11.01,2.10) (11.25,2.21) (11.48,2.20) (11.72,2.18) (11.96,2.30) (12.19,2.41) (12.43,2.39) (12.66,2.25) (12.90,2.24)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.05) (1.81,2.03) (2.04,2.02) (2.28,2.00) (2.52,1.99) (2.75,1.85) (2.99,1.96) (3.22,1.94) (3.46,1.80) (3.70,1.79) (3.93,1.77) (4.17,1.89) (4.40,1.74) (4.64,1.86) (4.88,1.97) (5.11,1.95) (5.35,2.07) (5.58,1.92) (5.82,2.04) (6.06,2.02) (6.29,2.01) (6.53,1.99) (6.76,1.98) (7.00,1.96) (7.24,1.95) (7.47,1.94) (7.71,2.05) (7.94,2.16) (8.18,2.28) (8.42,2.26) (8.65,2.37) (8.89,2.36) (9.12,2.47) (9.36,2.46) (9.60,2.32) (9.83,2.30) (10.07,2.41) (10.30,2.40) (10.54,2.38) (10.78,2.37) (11.01,2.36) (11.25,2.34) (11.48,2.33) (11.72,2.44) (11.96,2.42) (12.19,2.28) (12.43,2.27) (12.66,2.25) (12.90,2.11)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.16) (2.04,2.15) (2.28,2.13) (2.52,2.12) (2.75,2.10) (2.99,2.09) (3.22,2.20) (3.46,2.31) (3.70,2.43) (3.93,2.28) (4.17,2.14) (4.40,2.26) (4.64,2.37) (4.88,2.35) (5.11,2.34) (5.35,2.45) (5.58,2.31) (5.82,2.29) (6.06,2.41) (6.29,2.39) (6.53,2.38) (6.76,2.36) (7.00,2.35) (7.24,2.33) (7.47,2.45) (7.71,2.43) (7.94,2.29) (8.18,2.28) (8.42,2.13) (8.65,2.12) (8.89,2.23) (9.12,2.22) (9.36,2.33) (9.60,2.44) (9.83,2.43) (10.07,2.54) (10.30,2.53) (10.54,2.51) (10.78,2.37) (11.01,2.48) (11.25,2.60) (11.48,2.71) (11.72,2.70) (11.96,2.68) (12.19,2.79) (12.43,2.78) (12.66,2.64) (12.90,2.62)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.18) (1.81,2.03) (2.04,2.02) (2.28,2.13) (2.52,1.99) (2.75,1.97) (2.99,2.09) (3.22,1.94) (3.46,1.93) (3.70,2.04) (3.93,2.03) (4.17,2.14) (4.40,2.00) (4.64,1.86) (4.88,1.97) (5.11,1.83) (5.35,1.94) (5.58,1.80) (5.82,1.78) (6.06,1.77) (6.29,1.62) (6.53,1.74) (6.76,1.72) (7.00,1.58) (7.24,1.57) (7.47,1.55) (7.71,1.54) (7.94,1.52) (8.18,1.51) (8.42,1.49) (8.65,1.61) (8.89,1.59) (9.12,1.58) (9.36,1.56) (9.60,1.55) (9.83,1.53) (10.07,1.52) (10.30,1.50) (10.54,1.49) (10.78,1.47) (11.01,1.46) (11.25,1.31) (11.48,1.43) (11.72,1.54) (11.96,1.53) (12.19,1.38) (12.43,1.24) (12.66,1.23) (12.90,1.21)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.05) (1.81,2.03) (2.04,2.15) (2.28,2.13) (2.52,2.12) (2.75,2.23) (2.99,2.34) (3.22,2.33) (3.46,2.44) (3.70,2.43) (3.93,2.54) (4.17,2.53) (4.40,2.51) (4.64,2.50) (4.88,2.35) (5.11,2.34) (5.35,2.32) (5.58,2.44) (5.82,2.42) (6.06,2.54) (6.29,2.65) (6.53,2.64) (6.76,2.62) (7.00,2.48) (7.24,2.46) (7.47,2.45) (7.71,2.43) (7.94,2.42) (8.18,2.28) (8.42,2.26) (8.65,2.12) (8.89,2.23) (9.12,2.22) (9.36,2.07) (9.60,1.93) (9.83,2.04) (10.07,2.03) (10.30,2.01) (10.54,2.00) (10.78,1.99) (11.01,1.84) (11.25,1.96) (11.48,1.94) (11.72,2.05) (11.96,2.04) (12.19,1.90) (12.43,1.88) (12.66,2.00) (12.90,1.98)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.27) (2.28,2.26) (2.52,2.24) (2.75,2.23) (2.99,2.09) (3.22,2.07) (3.46,2.06) (3.70,2.04) (3.93,1.90) (4.17,1.76) (4.40,1.74) (4.64,1.73) (4.88,1.84) (5.11,1.70) (5.35,1.68) (5.58,1.80) (5.82,1.65) (6.06,1.51) (6.29,1.50) (6.53,1.61) (6.76,1.47) (7.00,1.58) (7.24,1.57) (7.47,1.42) (7.71,1.54) (7.94,1.39) (8.18,1.38) (8.42,1.36) (8.65,1.35) (8.89,1.33) (9.12,1.32) (9.36,1.18) (9.60,1.16) (9.83,1.15) (10.07,1.13) (10.30,1.12) (10.54,1.23) (10.78,1.34) (11.01,1.33) (11.25,1.19) (11.48,1.30) (11.72,1.29) (11.96,1.27) (12.19,1.26) (12.43,1.24) (12.66,1.23) (12.90,1.34)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.16) (2.04,2.27) (2.28,2.26) (2.52,2.24) (2.75,2.10) (2.99,1.96) (3.22,1.82) (3.46,1.93) (3.70,1.91) (3.93,1.90) (4.17,1.76) (4.40,1.74) (4.64,1.60) (4.88,1.71) (5.11,1.70) (5.35,1.81) (5.58,1.67) (5.82,1.53) (6.06,1.64) (6.29,1.75) (6.53,1.61) (6.76,1.47) (7.00,1.58) (7.24,1.57) (7.47,1.55) (7.71,1.54) (7.94,1.52) (8.18,1.38) (8.42,1.36) (8.65,1.35) (8.89,1.33) (9.12,1.32) (9.36,1.30) (9.60,1.16) (9.83,1.15) (10.07,1.13) (10.30,1.25) (10.54,1.36) (10.78,1.47) (11.01,1.59) (11.25,1.44) (11.48,1.43) (11.72,1.41) (11.96,1.40) (12.19,1.26) (12.43,1.24) (12.66,1.10) (12.90,0.96)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.27) (2.28,2.13) (2.52,2.12) (2.75,2.10) (2.99,1.96) (3.22,2.07) (3.46,2.06) (3.70,2.04) (3.93,2.03) (4.17,1.89) (4.40,1.87) (4.64,1.86) (4.88,1.84) (5.11,1.95) (5.35,1.81) (5.58,1.67) (5.82,1.65) (6.06,1.64) (6.29,1.62) (6.53,1.74) (6.76,1.85) (7.00,1.84) (7.24,1.82) (7.47,1.81) (7.71,1.79) (7.94,1.91) (8.18,2.02) (8.42,2.13) (8.65,1.99) (8.89,1.98) (9.12,1.96) (9.36,2.07) (9.60,1.93) (9.83,2.04) (10.07,1.90) (10.30,1.76) (10.54,1.62) (10.78,1.60) (11.01,1.59) (11.25,1.57) (11.48,1.68) (11.72,1.67) (11.96,1.66) (12.19,1.51) (12.43,1.63) (12.66,1.61) (12.90,1.72)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.45) (1.57,2.30) (1.81,2.16) (2.04,2.15) (2.28,2.00) (2.52,1.86) (2.75,1.85) (2.99,1.70) (3.22,1.82) (3.46,1.93) (3.70,2.04) (3.93,1.90) (4.17,1.76) (4.40,1.74) (4.64,1.86) (4.88,1.84) (5.11,1.70) (5.35,1.56) (5.58,1.67) (5.82,1.65) (6.06,1.77) (6.29,1.75) (6.53,1.74) (6.76,1.72) (7.00,1.58) (7.24,1.69) (7.47,1.81) (7.71,1.92) (7.94,1.78) (8.18,1.63) (8.42,1.62) (8.65,1.73) (8.89,1.72) (9.12,1.83) (9.36,1.82) (9.60,1.80) (9.83,1.79) (10.07,1.77) (10.30,1.76) (10.54,1.62) (10.78,1.73) (11.01,1.84) (11.25,1.96) (11.48,1.81) (11.72,1.67) (11.96,1.78) (12.19,1.90) (12.43,1.88) (12.66,2.00) (12.90,1.98)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.30) (1.81,2.42) (2.04,2.27) (2.28,2.26) (2.52,2.24) (2.75,2.10) (2.99,2.22) (3.22,2.07) (3.46,2.19) (3.70,2.30) (3.93,2.16) (4.17,2.14) (4.40,2.13) (4.64,2.11) (4.88,2.10) (5.11,2.08) (5.35,2.07) (5.58,2.05) (5.82,2.04) (6.06,2.15) (6.29,2.27) (6.53,2.38) (6.76,2.36) (7.00,2.48) (7.24,2.33) (7.47,2.45) (7.71,2.43) (7.94,2.29) (8.18,2.40) (8.42,2.39) (8.65,2.25) (8.89,2.10) (9.12,2.09) (9.36,2.20) (9.60,2.32) (9.83,2.17) (10.07,2.29) (10.30,2.40) (10.54,2.26) (10.78,2.11) (11.01,2.10) (11.25,2.21) (11.48,2.20) (11.72,2.31) (11.96,2.30) (12.19,2.41) (12.43,2.27) (12.66,2.12) (12.90,2.11)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.30) (1.81,2.42) (2.04,2.53) (2.28,2.64) (2.52,2.76) (2.75,2.74) (2.99,2.86) (3.22,2.71) (3.46,2.70) (3.70,2.56) (3.93,2.41) (4.17,2.40) (4.40,2.38) (4.64,2.50) (4.88,2.61) (5.11,2.47) (5.35,2.45) (5.58,2.31) (5.82,2.42) (6.06,2.54) (6.29,2.52) (6.53,2.51) (6.76,2.36) (7.00,2.35) (7.24,2.21) (7.47,2.19) (7.71,2.18) (7.94,2.16) (8.18,2.15) (8.42,2.26) (8.65,2.25) (8.89,2.36) (9.12,2.47) (9.36,2.46) (9.60,2.44) (9.83,2.43) (10.07,2.41) (10.30,2.53) (10.54,2.51) (10.78,2.37) (11.01,2.36) (11.25,2.34) (11.48,2.33) (11.72,2.31) (11.96,2.42) (12.19,2.41) (12.43,2.52) (12.66,2.51) (12.90,2.49)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.27) (2.28,2.26) (2.52,2.37) (2.75,2.36) (2.99,2.47) (3.22,2.59) (3.46,2.70) (3.70,2.81) (3.93,2.80) (4.17,2.78) (4.40,2.90) (4.64,2.88) (4.88,2.74) (5.11,2.72) (5.35,2.84) (5.58,2.82) (5.82,2.94) (6.06,2.79) (6.29,2.78) (6.53,2.76) (6.76,2.75) (7.00,2.86) (7.24,2.72) (7.47,2.58) (7.71,2.69) (7.94,2.80) (8.18,2.79) (8.42,2.90) (8.65,3.02) (8.89,3.00) (9.12,2.99) (9.36,2.84) (9.60,2.83) (9.83,2.69) (10.07,2.67) (10.30,2.66) (10.54,2.64) (10.78,2.63) (11.01,2.61) (11.25,2.60) (11.48,2.71) (11.72,2.70) (11.96,2.81) (12.19,2.79) (12.43,2.78) (12.66,2.76) (12.90,2.75)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.29) (2.04,2.40) (2.28,2.26) (2.52,2.24) (2.75,2.36) (2.99,2.34) (3.22,2.33) (3.46,2.31) (3.70,2.30) (3.93,2.16) (4.17,2.01) (4.40,1.87) (4.64,1.86) (4.88,1.97) (5.11,1.95) (5.35,1.94) (5.58,1.92) (5.82,1.91) (6.06,1.77) (6.29,1.88) (6.53,1.87) (6.76,1.72) (7.00,1.71) (7.24,1.69) (7.47,1.68) (7.71,1.54) (7.94,1.52) (8.18,1.38) (8.42,1.36) (8.65,1.35) (8.89,1.33) (9.12,1.19) (9.36,1.18) (9.60,1.03) (9.83,1.02) (10.07,0.88) (10.30,0.99) (10.54,1.10) (10.78,1.22) (11.01,1.20) (11.25,1.19) (11.48,1.30) (11.72,1.29) (11.96,1.27) (12.19,1.13) (12.43,1.11) (12.66,1.10) (12.90,1.08)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.18) (1.81,2.16) (2.04,2.02) (2.28,1.87) (2.52,1.86) (2.75,1.72) (2.99,1.57) (3.22,1.43) (3.46,1.42) (3.70,1.40) (3.93,1.52) (4.17,1.50) (4.40,1.61) (4.64,1.60) (4.88,1.58) (5.11,1.57) (5.35,1.43) (5.58,1.41) (5.82,1.27) (6.06,1.25) (6.29,1.24) (6.53,1.22) (6.76,1.21) (7.00,1.20) (7.24,1.31) (7.47,1.17) (7.71,1.28) (7.94,1.14) (8.18,0.99) (8.42,1.11) (8.65,1.22) (8.89,1.33) (9.12,1.45) (9.36,1.43) (9.60,1.29) (9.83,1.15) (10.07,1.13) (10.30,1.12) (10.54,0.97) (10.78,0.83) (11.01,0.82) (11.25,0.80) (11.48,0.92) (11.72,0.90) (11.96,1.01) (12.19,0.87) (12.43,0.86) (12.66,0.84) (12.90,0.96)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.45) (1.57,2.30) (1.81,2.16) (2.04,2.02) (2.28,2.13) (2.52,2.12) (2.75,1.97) (2.99,1.96) (3.22,1.94) (3.46,1.80) (3.70,1.66) (3.93,1.64) (4.17,1.63) (4.40,1.74) (4.64,1.86) (4.88,1.84) (5.11,1.83) (5.35,1.81) (5.58,1.92) (5.82,1.91) (6.06,1.90) (6.29,1.75) (6.53,1.87) (6.76,1.98) (7.00,1.96) (7.24,1.82) (7.47,1.94) (7.71,1.79) (7.94,1.78) (8.18,1.89) (8.42,1.88) (8.65,1.99) (8.89,1.85) (9.12,1.70) (9.36,1.69) (9.60,1.67) (9.83,1.79) (10.07,1.90) (10.30,1.76) (10.54,1.87) (10.78,1.86) (11.01,1.71) (11.25,1.70) (11.48,1.68) (11.72,1.54) (11.96,1.53) (12.19,1.38) (12.43,1.50) (12.66,1.48) (12.90,1.47)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.02) (2.28,1.87) (2.52,1.99) (2.75,1.85) (2.99,1.70) (3.22,1.56) (3.46,1.54) (3.70,1.66) (3.93,1.64) (4.17,1.76) (4.40,1.74) (4.64,1.60) (4.88,1.71) (5.11,1.70) (5.35,1.56) (5.58,1.67) (5.82,1.65) (6.06,1.77) (6.29,1.75) (6.53,1.74) (6.76,1.72) (7.00,1.71) (7.24,1.57) (7.47,1.55) (7.71,1.54) (7.94,1.39) (8.18,1.25) (8.42,1.24) (8.65,1.09) (8.89,1.21) (9.12,1.06) (9.36,1.05) (9.60,1.03) (9.83,1.02) (10.07,1.13) (10.30,1.12) (10.54,0.97) (10.78,0.96) (11.01,0.94) (11.25,0.93) (11.48,0.79) (11.72,0.64) (11.96,0.50) (12.19,0.49) (12.43,0.47) (12.66,0.46) (12.90,0.57)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.43) (1.81,2.42) (2.04,2.53) (2.28,2.52) (2.52,2.50) (2.75,2.36) (2.99,2.34) (3.22,2.46) (3.46,2.44) (3.70,2.43) (3.93,2.41) (4.17,2.27) (4.40,2.26) (4.64,2.24) (4.88,2.35) (5.11,2.47) (5.35,2.45) (5.58,2.44) (5.82,2.42) (6.06,2.41) (6.29,2.27) (6.53,2.25) (6.76,2.11) (7.00,1.96) (7.24,1.95) (7.47,1.81) (7.71,1.79) (7.94,1.78) (8.18,1.89) (8.42,1.88) (8.65,1.99) (8.89,1.98) (9.12,1.96) (9.36,1.82) (9.60,1.80) (9.83,1.66) (10.07,1.52) (10.30,1.63) (10.54,1.49) (10.78,1.60) (11.01,1.59) (11.25,1.57) (11.48,1.56) (11.72,1.67) (11.96,1.53) (12.19,1.51) (12.43,1.50) (12.66,1.48) (12.90,1.47)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.40) (2.28,2.39) (2.52,2.50) (2.75,2.61) (2.99,2.47) (3.22,2.33) (3.46,2.31) (3.70,2.43) (3.93,2.54) (4.17,2.40) (4.40,2.51) (4.64,2.37) (4.88,2.35) (5.11,2.21) (5.35,2.07) (5.58,2.05) (5.82,2.04) (6.06,2.15) (6.29,2.14) (6.53,1.99) (6.76,1.85) (7.00,1.71) (7.24,1.57) (7.47,1.68) (7.71,1.79) (7.94,1.78) (8.18,1.89) (8.42,1.88) (8.65,1.86) (8.89,1.85) (9.12,1.96) (9.36,1.82) (9.60,1.80) (9.83,1.79) (10.07,1.90) (10.30,2.01) (10.54,1.87) (10.78,1.73) (11.01,1.84) (11.25,1.70) (11.48,1.68) (11.72,1.54) (11.96,1.53) (12.19,1.64) (12.43,1.75) (12.66,1.74) (12.90,1.60)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.45) (1.57,2.30) (1.81,2.42) (2.04,2.27) (2.28,2.13) (2.52,2.24) (2.75,2.10) (2.99,2.09) (3.22,2.20) (3.46,2.06) (3.70,2.04) (3.93,2.16) (4.17,2.14) (4.40,2.26) (4.64,2.24) (4.88,2.23) (5.11,2.34) (5.35,2.32) (5.58,2.31) (5.82,2.17) (6.06,2.15) (6.29,2.01) (6.53,1.99) (6.76,1.98) (7.00,1.84) (7.24,1.82) (7.47,1.68) (7.71,1.66) (7.94,1.52) (8.18,1.51) (8.42,1.49) (8.65,1.35) (8.89,1.33) (9.12,1.32) (9.36,1.30) (9.60,1.42) (9.83,1.40) (10.07,1.39) (10.30,1.37) (10.54,1.23) (10.78,1.22) (11.01,1.20) (11.25,1.06) (11.48,0.92) (11.72,0.90) (11.96,1.01) (12.19,1.13) (12.43,1.11) (12.66,1.23) (12.90,1.08)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.15) (2.28,2.13) (2.52,1.99) (2.75,1.85) (2.99,1.83) (3.22,1.82) (3.46,1.80) (3.70,1.79) (3.93,1.77) (4.17,1.63) (4.40,1.61) (4.64,1.60) (4.88,1.46) (5.11,1.44) (5.35,1.30) (5.58,1.28) (5.82,1.27) (6.06,1.13) (6.29,1.11) (6.53,1.22) (6.76,1.21) (7.00,1.32) (7.24,1.18) (7.47,1.04) (7.71,0.89) (7.94,1.01) (8.18,0.99) (8.42,0.98) (8.65,0.96) (8.89,1.08) (9.12,0.93) (9.36,0.92) (9.60,0.90) (9.83,0.76) (10.07,0.62) (10.30,0.60) (10.54,0.59) (10.78,0.57) (11.01,0.43) (11.25,0.42) (11.48,0.40) (11.72,0.40) (11.96,0.40) (12.19,0.40) (12.43,0.40) (12.66,0.46) (12.90,0.57)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.16) (2.04,2.02) (2.28,2.13) (2.52,2.12) (2.75,2.10) (2.99,2.09) (3.22,2.07) (3.46,2.06) (3.70,2.04) (3.93,2.16) (4.17,2.14) (4.40,2.13) (4.64,2.24) (4.88,2.10) (5.11,2.08) (5.35,2.07) (5.58,2.05) (5.82,2.04) (6.06,2.15) (6.29,2.27) (6.53,2.38) (6.76,2.36) (7.00,2.48) (7.24,2.46) (7.47,2.45) (7.71,2.43) (7.94,2.55) (8.18,2.40) (8.42,2.52) (8.65,2.50) (8.89,2.62) (9.12,2.47) (9.36,2.46) (9.60,2.57) (9.83,2.56) (10.07,2.67) (10.30,2.53) (10.54,2.51) (10.78,2.50) (11.01,2.36) (11.25,2.21) (11.48,2.20) (11.72,2.18) (11.96,2.30) (12.19,2.41) (12.43,2.39) (12.66,2.51) (12.90,2.37)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.05) (1.81,2.03) (2.04,2.02) (2.28,2.00) (2.52,2.12) (2.75,1.97) (2.99,2.09) (3.22,1.94) (3.46,1.93) (3.70,1.79) (3.93,1.64) (4.17,1.50) (4.40,1.49) (4.64,1.47) (4.88,1.46) (5.11,1.31) (5.35,1.43) (5.58,1.41) (5.82,1.40) (6.06,1.51) (6.29,1.62) (6.53,1.61) (6.76,1.59) (7.00,1.71) (7.24,1.69) (7.47,1.68) (7.71,1.79) (7.94,1.78) (8.18,1.63) (8.42,1.75) (8.65,1.61) (8.89,1.72) (9.12,1.70) (9.36,1.56) (9.60,1.42) (9.83,1.40) (10.07,1.39) (10.30,1.50) (10.54,1.49) (10.78,1.34) (11.01,1.33) (11.25,1.19) (11.48,1.17) (11.72,1.29) (11.96,1.40) (12.19,1.26) (12.43,1.37) (12.66,1.35) (12.90,1.34)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.19) (1.57,2.18) (1.81,2.16) (2.04,2.15) (2.28,2.13) (2.52,2.24) (2.75,2.36) (2.99,2.34) (3.22,2.33) (3.46,2.19) (3.70,2.17) (3.93,2.16) (4.17,2.14) (4.40,2.13) (4.64,2.11) (4.88,2.23) (5.11,2.08) (5.35,2.07) (5.58,2.05) (5.82,2.17) (6.06,2.02) (6.29,1.88) (6.53,1.74) (6.76,1.59) (7.00,1.45) (7.24,1.57) (7.47,1.55) (7.71,1.54) (7.94,1.65) (8.18,1.76) (8.42,1.75) (8.65,1.86) (8.89,1.72) (9.12,1.83) (9.36,1.82) (9.60,1.80) (9.83,1.92) (10.07,1.77) (10.30,1.89) (10.54,1.87) (10.78,1.99) (11.01,1.97) (11.25,1.96) (11.48,1.81) (11.72,1.80) (11.96,1.78) (12.19,1.90) (12.43,1.75) (12.66,1.61) (12.90,1.72)};
\draw[dim,opacity=.5,line width=.12mm] plot coordinates {(1.10,2.33) (1.34,2.32) (1.57,2.30) (1.81,2.29) (2.04,2.27) (2.28,2.26) (2.52,2.24) (2.75,2.36) (2.99,2.47) (3.22,2.46) (3.46,2.44) (3.70,2.30) (3.93,2.16) (4.17,2.01) (4.40,2.00) (4.64,2.11) (4.88,2.23) (5.11,2.08) (5.35,2.07) (5.58,2.05) (5.82,1.91) (6.06,1.90) (6.29,2.01) (6.53,1.99) (6.76,1.98) (7.00,1.96) (7.24,1.95) (7.47,1.81) (7.71,1.66) (7.94,1.65) (8.18,1.63) (8.42,1.75) (8.65,1.73) (8.89,1.72) (9.12,1.70) (9.36,1.69) (9.60,1.55) (9.83,1.66) (10.07,1.64) (10.30,1.63) (10.54,1.62) (10.78,1.60) (11.01,1.59) (11.25,1.70) (11.48,1.68) (11.72,1.80) (11.96,1.66) (12.19,1.64) (12.43,1.75) (12.66,1.61) (12.90,1.60)};
\draw[line width=.4mm] plot coordinates {(1.10,2.33) (1.69,2.37) (2.28,2.40) (2.87,2.44) (3.46,2.47) (4.05,2.50) (4.64,2.54) (5.23,2.57) (5.82,2.61) (6.41,2.64) (7.00,2.67) (7.59,2.71) (8.18,2.74) (8.77,2.78) (9.36,2.81) (9.95,2.85) (10.54,2.88) (11.13,2.91) (11.72,2.95) (12.31,2.98) (12.90,3.02)};
\draw[dim,line width=.4mm,dashed] plot coordinates {(1.10,2.33) (1.69,2.30) (2.28,2.26) (2.87,2.22) (3.46,2.19) (4.05,2.15) (4.64,2.11) (5.23,2.08) (5.82,2.04) (6.41,2.00) (7.00,1.96) (7.59,1.93) (8.18,1.89) (8.77,1.85) (9.36,1.82) (9.95,1.78) (10.54,1.74) (11.13,1.71) (11.72,1.67) (12.31,1.63) (12.90,1.60)};
\node[font=\small] at (0.72,0.4) {$10^{-6}$};
\node[font=\small] at (0.82,1.37) {$10^{-3}$};
\node[font=\small] at (0.82,3.3) {$10^{3}$};
\node[font=\small] at (12.5,3.2) {mean};
\node[font=\small] at (11.9,0.72) {typical (dashed)};
\node[font=\small] at (7,0.16) {flips, $0$ to $100$; $30$ sample paths, fixed seed};
\end{tikzpicture}
\dimtxt{Model, not historical data.}
\pause

\vspace{0.1cm}
$E[W_{100}]=1.05^{100}=\hl{131.5}$\qquad typical $=0.9^{50}=\hl{0.00515}$
\pause

$P(W_{100}>1)=P(\#\text{heads}\ge56)=\hl{13.6\%}$
""",
        [
            "Run the gamble for 100 flips. The chart uses a log scale. It shows 30 sample paths from one fixed seed. The solid line is the mean. The dashed line is the typical path.",
            "The mean after 100 flips is {1.05|1 point 0 5} to the 100, which is {131.5|131 point 5}. The typical player has 50 wins and 50 losses. That is {0.9|point 9} to the 50, about 5 thousandths of the starting stake.",
            "To finish ahead you need at least 56 heads. Only {13.6|13 point 6} percent of players get there. So the average player gets rich, and the typical player is ruined.",
        ],
    ),
    (
        "Where the average lives",
        r"""
\vspace*{-0.3cm}
\[ E[W_{100}]=\sum_{k}\binom{100}{k}2^{-100}\,1.5^{k}\,0.6^{100-k} \]
\pause
\[ \text{normalized, the terms are Binomial}(100,p'),\quad p'=\frac{\tfrac12\cdot1.5}{1.05}=\frac57\approx\hl{0.714} \]
\pause
$k\ge65$ heads: \ $\hl{0.18\%}$ of players, \ $\hl{93.5\%}$ of the mean.
\pause

\vspace{0.3cm}
Simulated with $10^6$ players: sample mean $\hl{77.9}$, \ true mean $131.5$.

\dimtxt{Top 1\% of the million hold 97\% of the wealth. Model, not historical data.}
""",
        [
            "Where does the mean come from? Write it as a sum over the number of heads.",
            "Each term weights a binomial probability by the wealth at the end. Normalize the weights. They form a binomial law with win chance 5 sevenths, about 71 percent. So the mean is built from paths with roughly 71 heads.",
            "Players with at least 65 heads are {0.18|point 1 8} percent of everyone. They hold {93.5|93 point 5} percent of the mean.",
            "I simulated a million players. The sample mean came out at {77.9|77 point 9}, far below the true {131.5|131 point 5}. Even a million players barely see the paths that carry the mean. The top 1 percent hold 97 percent of the wealth.",
        ],
    ),
    (
        "Jensen's gap",
        r"""
\vspace*{-0.2cm}
\[ \log E[X]=\log1.05=\hl{+0.0488} \]
\pause
\[ E[\log X]=\tfrac12\log0.9=\hl{-0.0527} \]
\pause
\[ \log\text{ strictly concave}\ \Longrightarrow\ E[\log X]<\log E[X] \]
\pause
\[ \tfrac1n\log W_n\ \xrightarrow{\text{a.s.}}\ E[\log X]<0\qquad\text{so}\quad W_n\to0\ \text{a.s.},\quad E[W_n]\to\infty \]
""",
        [
            "Call X the multiplier for one round. The ensemble growth rate per round is the log of the mean of X. That is {0.0488|point 0 4 8 8}.",
            "The growth rate along a path is the mean of the log. It is one half of the log of {0.9|point 9}, which is minus {0.0527|point 0 5 2 7}.",
            "The two differ by Jensen's inequality. The log is strictly concave, so the mean of the log lies strictly below the log of the mean. The gap is {0.1015|point 1 0 1 5}.",
            "By the strong law of large numbers, one over n times log W n tends to the negative number almost surely. So wealth tends to 0 almost surely, and its expectation tends to infinity. Both statements are true. They answer different questions.",
        ],
    ),
    (
        "What ergodic means here",
        r"""
\vspace*{-0.2cm}
\[ T:(\Omega,\mu)\to(\Omega,\mu)\ \text{preserving }\mu,\ \ \text{every invariant set has measure }0\text{ or }1 \]
\pause
\[ \tfrac1n\sum_{k<n}f(T^kx)\ \xrightarrow{\text{a.e.}}\ \int f\,d\mu\qquad\text{(Birkhoff, for }f\in L^1) \]
\pause
The coin shift is ergodic. Take $f=\log X$: this gives $-0.0527$.

$W_n$ is not of the form $f(T^nx)$ for a fixed $f$, so the theorem says nothing about the mean of $W_n$.
\pause

\vspace{0.1cm}
\dimtxt{Peters and Gell-Mann, Chaos 26 (2016): use the observable whose time average equals its expectation.}
""",
        [
            "Here is the precise definition. A measure-preserving map T is ergodic when every invariant set has measure 0 or 1.",
            "Birkhoff's theorem then says that the time average of an integrable function converges almost everywhere to its space average.",
            "The shift on coin sequences is ergodic. Apply the theorem to the log of the multiplier and you get minus {0.0527|point 0 5 2 7}. Wealth itself is not a fixed function of the shifted sequence, so the theorem does not touch it.",
            "So when writers call wealth non-ergodic, they mean this. The expected growth factor is not the growth you meet along a path. The log of the growth factor is the observable that matches. Ole Peters and Murray Gell-Mann make this the rule for evaluating a gamble.",
        ],
    ),
    (
        "Betting a fraction",
        r"""
\vspace{0.05cm}
\begin{tikzpicture}
\fill[white,draw=line,rounded corners=1mm,line width=.1mm] (0,0) rectangle (13.3,3.4);
\draw[dim,line width=.15mm] (1.1,0.4) -- (12.9,0.4);
\draw[dim,line width=.15mm] (1.1,0.4) -- (1.1,3.2);
\draw[dim,line width=.1mm,dashed] (1.1,2.71) -- (12.9,2.71);
\draw[line width=.4mm] plot coordinates {(1.10,2.71) (1.34,2.75) (1.57,2.79) (1.81,2.82) (2.04,2.84) (2.28,2.87) (2.52,2.89) (2.75,2.91) (2.99,2.92) (3.22,2.94) (3.46,2.94) (3.70,2.95) (3.93,2.95) (4.17,2.95) (4.40,2.95) (4.64,2.94) (4.88,2.94) (5.11,2.92) (5.35,2.91) (5.58,2.89) (5.82,2.87) (6.06,2.84) (6.29,2.82) (6.53,2.79) (6.76,2.75) (7.00,2.71) (7.24,2.67) (7.47,2.63) (7.71,2.58) (7.94,2.53) (8.18,2.48) (8.42,2.43) (8.65,2.37) (8.89,2.30) (9.12,2.24) (9.36,2.17) (9.60,2.09) (9.83,2.02) (10.07,1.94) (10.30,1.85) (10.54,1.77) (10.78,1.67) (11.01,1.58) (11.25,1.48) (11.48,1.38) (11.72,1.27) (11.96,1.16) (12.19,1.05) (12.43,0.93) (12.66,0.81) (12.90,0.68)};
\fill (4.05,2.95) circle (0.07);
\fill (7.0,2.71) circle (0.07);
\fill (12.9,0.68) circle (0.07);
\node[font=\small] at (4.05,3.2) {$f=\tfrac14$};
\node[font=\small] at (7.35,2.97) {$f=\tfrac12$};
\node[font=\small] at (12.4,1.05) {$f=1$};
\node[font=\small] at (0.7,2.71) {$0$};
\node[font=\small] at (7,0.16) {fraction $f$ of wealth staked each round};
\end{tikzpicture}
\dimtxt{Model, not historical data.}
\pause

\vspace{0.1cm}
$g(f)=\tfrac12\log(1+0.5f)+\tfrac12\log(1-0.4f)$
\pause

$\hl{g(\tfrac14)=+0.0062}$, \ \ $g(\tfrac12)=0$, \ \ $g(1)=-0.0527$
""",
        [
            "Now stake only a fraction f of your wealth each round. Keep the rest aside. The chart shows the growth rate along a path as a function of f.",
            "The formula is one half log of 1 plus {0.5|point 5} f, plus one half log of 1 minus {0.4|point 4} f.",
            "Set the derivative to zero and f is one quarter. The growth rate there is {0.0062|point 0 0 6 2} per round, and it is positive. At f equals one half the growth is exactly 0, because 1 point 2 5 times point 8 is 1. Stake everything and you return to minus {0.0527|point 0 5 2 7}. The same coin gives wealth or ruin, depending on the stake.",
        ],
    ),
    (
        "Death is absorbing",
        r"""
\vspace*{-0.3cm}
\[ P(X=0)=q>0\ \Longrightarrow\ E[\log X]=-\infty \]
\pause
\[ P=\begin{pmatrix}1-h&h\\0&1\end{pmatrix}\qquad h=1-0.5^{1/7}=\hl{9.43\%} \]
\pause
\[ P^{7}=\begin{pmatrix}0.5&0.5\\0&1\end{pmatrix}\qquad P^{20}=\begin{pmatrix}0.138&0.862\\0&1\end{pmatrix} \]
\pause
\dimtxt{Chain chosen so that $h$ matches Saleh's 7-year value. Not a claim that Roman risk was constant.}

Holder: alive $\to0$ a.s.\qquad Office: refilled at once, so it stays occupied.
""",
        [
            "Now let the outcome be the end of the game. If the multiplier can be 0 with any positive probability, the log is minus infinity with that probability. The growth rate along a path is then minus infinity. No upside repairs it.",
            "Model a reign as a two-state chain, with states alive and dead. Dead is absorbing, meaning you can never leave it. Pick a constant yearly hazard h so that 7 years gives one half. Then h is {9.43|9 point 4 3} percent. A hazard is a chance of death per year for those still alive.",
            "Raise the matrix to the seventh power and you get the one half by construction. Raise it to the 20th power, and {13.8|13 point 8} percent are still alive.",
            "Every path ends in the absorbing state. But add a rule, that when a holder dies another takes the seat. Then the seat stays filled forever. The office is a renewal process. Its ensemble average says the seat is occupied. Its holder is a path heading to one state.",
        ],
    ),
    (
        "One office, four holders",
        r"""
\vspace{0.05cm}
\begin{tikzpicture}
\fill[white,draw=line,rounded corners=1mm,line width=.1mm] (0,0) rectangle (13.3,3.55);
\draw[dim,line width=.3mm] (0.6,3.1) -- (13.0,3.1);
\node[font=\small,fill=white,inner sep=1pt] at (7,3.1) {the office: filled again each time};
\draw[line width=.5mm] (0.6,2.5) -- (1.0,2.5);
\node[font=\small] at (1.0,2.5) {$\times$};
\node[font=\small,anchor=west] at (1.2,2.55) {Julian: spear wound, 363};
\draw[line width=.5mm] (1.0,1.95) -- (1.76,1.95);
\node[font=\small] at (1.76,1.95) {$\times$};
\node[font=\small,anchor=west] at (1.95,1.95) {Jovian: found dead at night, 364; cause reported in conflicting ways};
\draw[line width=.5mm] (1.76,1.4) -- (10.12,1.4);
\node[font=\small] at (10.12,1.4) {$\times$};
\node[font=\small,fill=white,inner sep=1pt] at (6,1.4) {Valentinian: collapse during an audience, 375};
\draw[line width=.5mm] (1.76,0.85) -- (12.4,0.85);
\node[font=\small] at (12.4,0.85) {$\times$};
\node[font=\small,fill=white,inner sep=1pt] at (7,0.85) {Valens: killed at Adrianople, 378; two accounts of how};
\node[font=\small,dim] at (1.0,0.3) {363};
\node[font=\small,dim] at (1.76,0.3) {364};
\node[font=\small,dim] at (10.12,0.3) {375};
\node[font=\small,dim] at (12.4,0.3) {378};
\end{tikzpicture}
\pause

\vspace{0.1cm}
\dimtxt{Ammianus 25.3, 25.10, 30.6, 31.13 (trans.\ Yonge, 1894). 375: Britannica; Yonge's running head has 374.}
\pause

``Scarcely one-third of the whole army escaped.'' \ \dimtxt{Ammianus 31.13. Ancient figures are unreliable.}
""",
        [
            "Here is one short stretch of the office, from Ammianus, a historian of this period. Julian takes a spear wound in 363 and dies in his tent. Jovian is chosen and is found dead the next winter. Valentinian collapses during an audience with envoys in 375. His brother Valens dies at Adrianople in 378.",
            "Ammianus writes that reports about Jovian's death differed, and that no inquiry was held. So the record itself can be uncertain. For Valens, he gives two accounts. In one, an arrow kills him and the body is never found. In the other, he burns in a cottage. Ammianus is sure only that Valens had no regular funeral. Valentinian's collapse reads as natural. A count of violent deaths should not include it.",
            "Ammianus says scarcely one third of the army escaped at Adrianople. Ancient numbers are unreliable, so take that as his fraction and not a count. Four holders in 15 years, and the office was refilled each time. That sequence is the source. The next step is the model.",
        ],
    ),
    (
        "The bathtub",
        r"""
\vspace{0.05cm}
\begin{tikzpicture}[yscale=0.88]
\fill[white,draw=line,rounded corners=1mm,line width=.1mm] (0,0) rectangle (13.3,3.4);
\draw[dim,line width=.15mm] (1.1,0.4) -- (12.9,0.4);
\draw[dim,line width=.15mm] (1.1,0.4) -- (1.1,3.2);
\draw[line width=.45mm] plot coordinates {(1.49,2.59) (1.69,2.26) (1.89,2.06) (2.08,1.92) (2.28,1.81) (2.48,1.72) (2.67,1.65) (2.87,1.59) (3.07,1.54) (3.26,1.50) (3.46,1.46) (3.66,1.42) (3.85,1.39) (4.05,1.36) (4.25,1.33) (4.44,1.31) (4.64,1.29) (4.84,1.27) (5.03,1.25) (5.23,1.23) (5.43,1.21) (5.62,1.19) (5.82,1.18) (6.02,1.16) (6.21,1.15) (6.41,1.14) (6.61,1.12) (6.80,1.11) (7.00,1.10) (7.20,1.09) (7.39,1.08) (7.59,1.07) (7.79,1.06) (7.98,1.05) (8.18,1.05) (8.38,1.04) (8.57,1.04) (8.77,1.03) (8.97,1.03) (9.16,1.04) (9.36,1.04) (9.56,1.05) (9.75,1.07) (9.95,1.09) (10.15,1.12) (10.34,1.16) (10.54,1.22) (10.74,1.29) (10.93,1.38) (11.13,1.48) (11.33,1.61) (11.52,1.77) (11.72,1.94) (11.92,2.14) (12.11,2.34) (12.31,2.54) (12.51,2.71) (12.70,2.83) (12.90,2.87)};
\node[font=\small] at (0.75,0.4) {$0$};
\node[font=\small] at (0.72,1.93) {$10\%$};
\node[font=\small] at (5.03,0.2) {$5$};
\node[font=\small] at (8.97,0.2) {$10$};
\node[font=\small] at (12.9,0.2) {$15$};
\node[font=\small] at (7,0.2) {years in office};
\node[font=\small] at (8.3,3.0) {fitted hazard of violent death};
\end{tikzpicture}
\dimtxt{Saleh's mixture Weibull fit, Eq.~5, $t$ from $0.5$ to $15$. Model, not historical data.}
\pause

\vspace{0.1cm}
Published values: \ years $0$--$3$: $\hl{13.8\%}$ a year; \ years $3$--$7$: $\hl{6.0\%}$ a year.

\dimtxt{From $(1-h)^{\Delta t}=$ survivor ratio. The fit runs above these: $S(3)=0.71$, $S(7)=0.56$.}
""",
        [
            "Saleh's fit gives this hazard. It starts high, falls to about 4 percent near year 10, then climbs to about 16 percent near year 15. Saleh calls the shape bathtub-like. The high start resembles early failure of a component. The rise after year 12 resembles wear-out.",
            "You can check the early part yourself from the two published values. From year 0 to year 3 survival falls to {0.64|point 6 4}. That is {13.8|13 point 8} percent a year. From year 3 to 7, the ratio is {0.78|point 7 8}, or 6 percent a year. Note that the fitted curve runs above these points, at 71 and 56 percent. I use the fit only for its shape.",
        ],
    ),
    (
        "Can a holder escape?",
        r"""
\vspace*{-0.3cm}
\[ S_n=\prod_{t=1}^n(1-h_t)\qquad \lim S_n>0\iff\sum_t h_t<\infty \]
\pause
\[ h_t=\frac1{t+1}:\quad S_n=\frac1{n+1}\to0 \]
\pause
\[ h_t=\frac1{(t+1)^2}:\quad S_n=\frac{n+2}{2(n+1)}\to\hl{\tfrac12} \]
\pause
Bathtub floor $\approx4\%$, not $0$: \ \hl{exposure to a floor is a slow certainty}.

\dimtxt{Inference: natural death usually ends the exposure first. The theorem is about the model.}
""",
        [
            "Here is the payoff. Let the yearly hazard change with time. Survival after n years is the product of 1 minus h t. That product stays positive in the limit exactly when the hazards sum to a finite number. Take this with each hazard below 1.",
            "Take hazard 1 over t plus 1. The product telescopes to 1 over n plus 1. It tends to 0, slowly.",
            "Take hazard 1 over t plus 1 squared. The product telescopes to n plus 2 over 2 n plus 2. It tends to one half. Half the holders escape forever.",
            "The fitted floor of the bathtub is about 4 percent. A hazard bounded below sums to infinity, so survival tends to 0 in the model. A real emperor usually dies of old age first, so the model only bounds the risk of staying. This is my inference, not Saleh's claim.",
        ],
    ),
    (
        "Three layers",
        r"""
\vspace{0.05cm}
\hl{Source}: \ $43$ of $69$; Saleh's survival values; Ammianus's accounts.
\pause

\vspace{0.15cm}
\hl{Model proves}: \ Jensen, almost sure limits, absorption, the $\sum h_t$ criterion.
\pause

\vspace{0.15cm}
\hl{Inference}: \ the office's average need not describe a holder's path.
\pause

\vspace{0.25cm}
$43/69$: \ 95\% interval \ $\hl{51\%\text{ to }73\%}$ \ \dimtxt{(Wilson; treats the 69 as an i.i.d.\ sample, which they are not).}

\dimtxt{Saleh excludes failed claimants, and notes this survivor bias makes the numbers likely conservative.}
""",
        [
            "Keep three layers apart. The first layer is what the sources say. Saleh counts 43 of 69, gives survival values, and Ammianus reports these deaths.",
            "The second layer is what mathematics proves. Jensen's inequality, the almost sure limits, absorption, and the sum criterion are theorems about models.",
            "The third layer is what I infer by applying the model to Rome. The office's average need not describe a holder's life. Rome does not prove this, and the model does not need Rome.",
            "Two warnings about the numbers. Treat the 69 as a sample. Then the 62 percent has a 95 percent interval from 51 to 73 percent. But rulers are not independent draws. And Saleh excludes failed claimants who never got senate confirmation. He notes that this survivor bias makes his numbers likely conservative.",
        ],
    ),
    (
        "Taleb's version",
        r"""
\vspace{0.2cm}
\hl{Ruin and ergodicity}: Taleb, \textit{Skin in the Game}, chapter 19 (``The Logic of Risk Taking'').

\dimtxt{Contrast there, paraphrased: 100 people at a casino once, against one person there 100 times.}
\pause

\vspace{0.3cm}
Here: many people in one office, against one person in it for many years.
\pause

\vspace{0.3cm}
\hl{Also}: \textit{Statistical Consequences of Fat Tails} \ \dimtxt{(on your shelves)}.
""",
        [
            "Taleb sets out this concept in Skin in the Game, chapter 19, called The Logic of Risk Taking. He contrasts a hundred people going once to a casino with one person going a hundred times. Ruin ends the sequence for the person who goes back. I am paraphrasing, and the example is his.",
            "The office of emperor is that contrast with a throne in place of a table. The 69 are the crowd of people. One holder is the single path. Taleb does not, as far as I know, apply this to Roman emperors. That application is mine.",
            "Statistical Consequences of Fat Tails, also on your shelves, is his technical treatment of why ordinary averages can mislead.",
        ],
    ),
    (
        "Test yourself",
        r"""
\vspace{0.05cm}
\textbf{1.} A coin multiplies by $2$ or by $0.4$. Mean growth? Growth along a path?
\pause

\hl{Mean $1.2$; path $\sqrt{0.8}\approx0.894$ per round, so ruin.}
\pause

\vspace{0.2cm}
\textbf{2.} $S(3)=0.64$, $S(7)=0.50$. Alive at year $3$: chance of reaching year $7$?
\pause

\hl{$0.50/0.64=78\%$.}
\pause

\vspace{0.2cm}
\textbf{3.} Hazard $h_t=1/(t+1)^2$. Do some holders escape forever?
\pause

\hl{Yes: $S_n\to\tfrac12$, because $\sum h_t<\infty$.}
""",
        [
            "Answer before I do. A coin multiplies your stake by 2 or by {0.4|point 4}. What is the mean multiplier, and what is the growth along a path? ||2.5",
            "The mean is {1.2|1 point 2}. Along a path it is the square root of {0.8|point 8}, about {0.894|point 8 9 4}. The stake shrinks.",
            "Next. Survival is {0.64|point 6 4} at 3 years and one half at 7 years. You have survived 3 years. What is the chance you reach 7? ||2.5",
            "Divide. {0.50|Point 5} over {0.64|point 6 4} is 78 percent.",
            "Last. The hazard at time t is 1 over t plus 1 squared. Do some holders escape forever? ||2.5",
            "Yes. The product tends to one half, because the hazards have a finite sum.",
        ],
    ),
    (
        "The whole idea",
        r"""
\vspace{0.05cm}
\summary{%
1. \textbf{Ensemble} and \textbf{time} averages can differ.\\[0.5mm]
2. A $1.5$ or $0.6$ coin: mean \textbf{up 5\%}, typical path \textbf{down}.\\[0.5mm]
3. \textbf{Jensen}: $E\log X<\log E X$; growth along a path is $E\log X$.\\[0.5mm]
4. The mean lives on \textbf{rare paths}.\\[0.5mm]
5. Ruin is \textbf{absorbing}; survival needs $\sum h_t<\infty$.\\[0.5mm]
6. Rome: $43$ of $69$. The \textbf{office} persisted; the \textbf{holders} did not.}
\pause
\vspace{0.1cm}

\dimtxt{Next reads from your shelves: Ammianus, The Later Roman Empire; Scarre, Chronicle of the Roman Emperors; Grant, The Roman Emperors (edition not visible in the catalogue). Harder: Statistical Consequences of Fat Tails.}
""",
        [
            "The whole idea, in six lines. Ensemble and time averages can differ. A coin with {1.5|1 point 5} and {0.6|point 6} has a mean that rises and a typical path that falls. Jensen's inequality explains the gap, and growth along a path is the mean of the log. The mean lives on rare paths. Ruin is absorbing, and escape needs summable hazards. And in Rome, the office persisted while most of its holders did not.",
            "Good next reads from your shelves are Ammianus, The Later Roman Empire, for how these deaths were reported, and Scarre, Chronicle of the Roman Emperors. Grant, The Roman Emperors, is also on your shelves, though the catalogue cannot see which edition. Saleh's paper is short and worth reading. Statistical Consequences of Fat Tails is harder. Return to it later.",
        ],
    ),
]
