MINUTES = 12  # the length budget at 1x
FRAMES = [
    (
        None,
        r"""
\vspace{2.7cm}
\textbf{The Langlands program}\\[0.15cm]
\dimtxt{Two sources, one conjugacy class}\\[0.15cm]
\dimtxt{Follows class field theory and modular forms}
""",
        [
            "The Langlands program says that two different kinds of objects produce the same numbers at almost every prime. One kind comes from Galois groups. The other kind comes from analysis on groups. This video gives you the dictionary. It also shows why a strange object, the dual group, must appear.",
        ],
    ),
    (
        "A polynomial and a q-series",
        r"""
\vspace*{-0.6cm}
\[ x^3-x-1\bmod p,\qquad N_p=\#\{\text{roots in }\F_p\} \]
\pause
\[ f=q\prod_{n\ge1}(1-q^n)(1-q^{23n})=q-q^2-q^3+q^6+q^8-q^{13}-q^{16}+\cdots \]
\pause
\[ \hl{N_p=a_p+1}\qquad(p\ne23) \]
\pause
\vspace{0.1cm}
\renewcommand\arraystretch{1.25}
\begin{tabular}{l|*{6}{p{0.9cm}}}
$p$ & $2$ & $3$ & $5$ & $7$ & $13$ & $59$\\\hline
$N_p$ & $0$ & $0$ & $1$ & $1$ & $0$ & $3$\\
$a_p$ & $-1$ & $-1$ & $0$ & $0$ & $-1$ & $2$
\end{tabular}
""",
        [
            "Take the polynomial x cubed minus x minus 1. Reduce it mod p. Count its roots in the field with p elements. Call the count {N_p|N p}.",
            "Now expand this infinite product. Its first coefficients are all 0, 1, or minus 1.",
            "For every prime except 23, the number of roots is the coefficient plus 1.",
            "Check the table. At 2 and 3, there are no roots, and the coefficient is minus 1. At 5 and 7, there is one root, and the coefficient is 0. At 59, all three roots appear for the first time, and the coefficient is 2. A computer check confirms every prime below 400. No congruence condition on p can predict this, because the splitting field is not abelian.",
        ],
    ),
    (
        "Why it is true",
        r"""
\[ K=\text{splitting field},\qquad \Gal(K/\Q)\cong S_3 \]
\pause
\[ \rho:S_3\hookrightarrow GL_2(\C),\qquad \operatorname{tr}\rho:\ e\mapsto2,\ \ (12)\mapsto0,\ \ (123)\mapsto-1 \]
\pause
\[ N_p=\#\mathrm{Fix}(\Frob_p)=\operatorname{tr}\rho(\Frob_p)+1 \]
\pause
\[ \hl{\operatorname{tr}\rho(\Frob_p)=a_p(f)} \]
\dimtxt{$f$ has weight $1$, level $23$, and character $\left(\frac{-23}{\cdot}\right)$.}
""",
        [
            "The splitting field has Galois group {S_3|S 3}, the symmetries of the three roots.",
            "{S_3|S 3} has a faithful two-dimensional representation. Its trace is 2 at the identity, 0 at a transposition, and minus 1 at a three-cycle.",
            "Frobenius at p permutes the roots. Its fixed points are the roots in the field with p elements. The permutation representation is the trivial representation plus rho. So the number of fixed points is the trace of rho, plus 1.",
            "The form f has weight 1 and level 23. Its Hecke eigenvalue at p is the trace of Frobenius. This is a nonabelian reciprocity law. Video one gave the abelian case. The program says that this pattern is universal.",
        ],
    ),
    (
        "The whole program in one picture",
        r"""
\vspace{0.1cm}
\begin{tikzpicture}
\fill[white,draw=line,rounded corners=1mm,line width=.1mm] (0,0) rectangle (13.3,3.3);
\node[align=center] (g) at (2.4,1.65) {Galois\\representation\\[0.6mm]$\rho$};
\node[align=center] (c) at (6.65,1.65) {\hl{a conjugacy class}\\[0.6mm]in $\hat G$, at each\\good prime $p$};
\node[align=center] (a) at (10.9,1.65) {Automorphic\\representation\\[0.6mm]$\pi$ of $G$};
\draw[->,dim,line width=.2mm] (g) -- node[above,font=\small]{$\Frob_p$} (c);
\draw[->,dim,line width=.2mm] (a) -- node[above,font=\small]{Satake} (c);
\end{tikzpicture}
\pause
\vspace{0.2cm}

$GL_1$: class field theory.\quad $GL_2$ over $\Q$: modularity, in the right conditions.
""",
        [
            "Here is the whole program in one picture. A Galois representation gives a conjugacy class at each unramified prime: the image of Frobenius. An automorphic representation also gives a conjugacy class at each unramified prime: its Satake parameter. The conjecture says that the classes match.",
            "For {GL(1)|G L 1}, this statement is class field theory. For {GL(2)|G L 2} over Q, in the right conditions, it is modularity, and you just saw one example. Next we define the right side of the picture.",
        ],
    ),
    (
        "Automorphic representations",
        r"""
\[ G\text{ reductive}:\ GL_n,\ SO_n,\ Sp_{2n},\dots\qquad \text{functions on }G(\Q)\backslash G(\Ad_\Q) \]
\pause
\[ \pi=\bigotimes\nolimits'_v\,\pi_v,\qquad \pi_p^{\,G(\Z_p)}\ne0\ \text{ for almost all }p \]
\pause
\begin{tabular}{ll}
$GL_1$ & Hecke characters (video 1)\\
$GL_2$ & modular forms and Maass forms (video 2)
\end{tabular}
""",
        [
            "Let G be a reductive group. Consider functions on G of Q, under G of the adeles. G of the adeles acts on these functions by translation on the right.",
            "An irreducible piece of this action is an automorphic representation. It factors as a tensor product over all places. At almost all primes, the local factor is unramified. That means it has a vector fixed by G of {Z_p|Z p}.",
            "You already know two cases. For {GL(1)|G L 1}, these are Hecke characters. For {GL(2)|G L 2}, these are modular forms and Maass forms.",
        ],
    ),
    (
        "The Satake isomorphism",
        r"""
\[ K=G(\Z_p),\qquad \mathcal H_p=C_c(K\backslash G(\Q_p)/K)\quad\text{is commutative} \]
\pause
\[ \pi_p^{\,K}=\C v\quad\Longrightarrow\quad\text{a character }\mathcal H_p\to\C \]
\pause
\[ K\backslash G(\Q_p)/K\ \leftrightarrow\ X_*(T)/W,\qquad \hl{\mathcal H_p\cong\C[X_*(T)]^W} \]
\pause
\[ \C[X_*(T)]=\text{functions on the torus }\hat T\text{ with }X^*(\hat T)=X_*(T) \]
\[ \mathcal H_p\to\C\quad\leftrightarrow\quad\hl{\text{a semisimple class }c_p(\pi)\text{ in }\hat G} \]
""",
        [
            "Fix a prime. Let K be G of {Z_p|Z p}. The Hecke algebra is the compactly supported functions on G of {Q_p|Q p} that are K-invariant on both sides. This algebra is commutative.",
            "The K-fixed vectors of an unramified representation form a line. So the Hecke algebra acts on that line by a character. That character determines the representation.",
            "The double cosets correspond to cocharacters of a torus, up to the Weyl group. So the Hecke algebra has the size of the Weyl invariants in the group ring of cocharacters. Satake's theorem says they are isomorphic as rings.",
            "Now read that group ring as functions. It is the ring of functions on a torus whose characters are the cocharacters of G. That torus is not in G. It belongs to another group, G hat. So a character of the Hecke algebra is a semisimple conjugacy class in G hat. Nobody chose the dual group. The computation produces it.",
        ],
    ),
    (
        "The dual group",
        r"""
\[ (X^*,\Phi,X_*,\Phi^\vee)\quad\leadsto\quad(X_*,\Phi^\vee,X^*,\Phi) \]
\pause
\vspace{0.05cm}
\renewcommand\arraystretch{1.25}
\begin{tabular}{l|*{6}{p{1.25cm}}}
$G$ & $GL_n$ & $SL_n$ & $PGL_n$ & $SO_{2n+1}$ & $Sp_{2n}$ & $SO_{2n}$\\\hline
$\hat G$ & $GL_n$ & $PGL_n$ & $SL_n$ & $Sp_{2n}$ & $SO_{2n+1}$ & $SO_{2n}$
\end{tabular}
\pause
\vspace{0.3cm}

\[ \hl{\pi_1(G)=X^*(Z(\hat G))} \]
""",
        [
            "Reductive groups are classified by root data: characters, roots, cocharacters, and coroots. Swap the two halves. That defines G hat, a complex reductive group.",
            "The table shows the result. {GL(n)|G L n} is self-dual. {SL(n)|S L n} and {PGL(n)|P G L n} swap. Odd orthogonal and symplectic groups swap, because the swap exchanges long and short roots.",
            "One fact to keep. The fundamental group of G is the character group of the center of G hat. So {SL(n)|S L n}, which is simply connected, has a dual with trivial center.",
        ],
    ),
    (
        "Check it on cases you know",
        r"""
\[ GL_1:\quad \mathcal H_p=\C[x^{\pm1}],\qquad c_p(\chi)=\chi(p) \]
\pause
\[ GL_2:\quad \mathbf 1_{K\operatorname{diag}(p,1)K}\ \mapsto\ p^{1/2}(x_1+x_2) \]
\[ \operatorname{tr}c_p(\pi_f)=\frac{a_p}{p^{(k-1)/2}} \]
\pause
\[ k=1:\quad\hl{\operatorname{tr}c_p(\pi_f)=a_p=\operatorname{tr}\rho(\Frob_p)} \]
""",
        [
            "Check this on cases you know. For {GL(1)|G L 1}, the double cosets are the powers of p. The Satake parameter is the value of the character at p. That is Frobenius from video one.",
            "For {GL(2)|G L 2}, the Hecke operator at p maps to p to the one half, times the sum of the two diagonal entries. So the class has trace {a_p|ay p} divided by p to the k minus 1 over 2. That is the rescaling from video two.",
            "Now return to the opening example. The weight is 1, so k minus 1 is 0, and no rescaling occurs. The Satake class has the same trace as Frobenius. The picture holds exactly.",
        ],
    ),
    (
        "One form, many L-functions",
        r"""
\[ r:\hat G\to GL_m,\qquad L(s,\pi,r)=\prod_p\det\big(1-r(c_p)\,p^{-s}\big)^{-1} \]
\pause
\[ c_p=\{\alpha,\alpha^{-1}\},\quad r=\mathrm{Sym}^2:\quad\{\alpha^2,\,1,\,\alpha^{-2}\} \]
\pause
\quoteline{Conjecture: every $L(s,\pi,r)$ continues, with a functional equation.}
""",
        [
            "Any representation r of G hat gives an L-function. Take the class at p, apply r, and form the determinant. One automorphic representation has many L-functions.",
            "Take {GL(2)|G L 2} and the symmetric square. Eigenvalues alpha and alpha inverse become alpha squared, 1, and alpha to the minus 2. That is an Euler factor of degree 3.",
            "Langlands conjectured that every such L-function has analytic continuation and a functional equation. This is one reason he introduced the dual group. Most cases remain open.",
        ],
    ),
    (
        "Functoriality",
        r"""
\[ \phi:\hat H\to\hat G\quad\Longrightarrow\quad\pi_H\leadsto\pi_G,\qquad \hl{c_p(\pi_G)=\phi(c_p(\pi_H))} \]
\pause
\[ \mathrm{Sym}^2:GL_2\leadsto GL_3\qquad\dimtxt{Gelbart--Jacquet, 1978} \]
\pause
\[ \mathrm{Sym}^n\pi\text{ automorphic for all }n\quad\Longrightarrow\quad|\alpha_p|^n<p^{1/2}\quad\Longrightarrow\quad\hl{|\alpha_p|=1} \]
\pause
\dimtxt{Newton--Thorne: all $n$ for holomorphic forms without CM. Maass forms: open.}
""",
        [
            "The strongest form of the program is functoriality. A homomorphism of dual groups should transfer automorphic representations, and it should move the classes by that homomorphism. This implies the L-function conjecture, because it reduces every case to {GL(m)|G L m}.",
            "The symmetric square is a homomorphism from {GL(2)|G L 2} to {GL(3)|G L 3}. Gelbart and Jacquet proved that transfer in 1978. Their paper is in your list.",
            "Here is why functoriality has force. Suppose every symmetric power is automorphic. Take a bound of Jacquet and Shalika for a cusp form on {GL(m)|G L m}. Its Satake parameters have size less than p to the one half. Apply it to the n-th symmetric power. Then alpha to the n has size less than p to the one half. Let n grow. Alpha has size 1. That is the Ramanujan conjecture.",
            "Newton and Thorne proved these transfers for holomorphic forms without complex multiplication. For Maass forms, both the transfers and Ramanujan remain open.",
        ],
    ),
    (
        "Ramified primes: parameters",
        r"""
\[ \phi:W_{\Q_p}\times SL_2(\C)\to{}^LG,\qquad\text{unramified: }\phi(\Frob_p)=c_p \]
\pause
\[ \text{Irr}\,G(\Q_p)\to\{\phi\}\qquad\hl{GL_n:\text{ a bijection}}\qquad\dimtxt{Harris--Taylor, Henniart} \]
\pause
\vspace{0.05cm}
\renewcommand\arraystretch{1.2}
\begin{tabular}{l|l}
$GL_2(\Q_p)$ & parameter\\\hline
principal series & sum of two characters\\
Steinberg & nontrivial monodromy\\
supercuspidal & irreducible of dimension $2$
\end{tabular}
""",
        [
            "At ramified primes, a single class is not enough. The replacement is a Langlands parameter. It is a homomorphism from the Weil group times {SL(2)|S L 2} into the L-group. The L-group is G hat, extended by Galois when G is not split. The Weil group keeps only integer powers of Frobenius, so complex representations can see it. The {SL(2)|S L 2} factor records monodromy.",
            "The local Langlands correspondence maps irreducible representations to parameters. For {GL(n)|G L n} it is a bijection. Harris and Taylor proved this, and Henniart gave another proof.",
            "For {GL(2)|G L 2}, there are three kinds. Principal series match sums of two characters. Steinberg matches nontrivial monodromy. Supercuspidals match irreducible two-dimensional representations. The level 11 curve from video two has split multiplicative reduction at 11. So its form is Steinberg at 11, and its parameter has nontrivial monodromy.",
        ],
    ),
    (
        "Packets",
        r"""
\[ \text{Beyond }GL_n:\quad\text{fibers are finite }\hl{L\text{-packets }\Pi_\phi} \]
\pause
\[ \pi\big|_{SL_2(F)}=\pi_1\oplus\cdots\oplus\pi_r\quad\text{share one parameter into }PGL_2(\C) \]
\pause
\[ \Pi_\phi\ \leftrightarrow\ \widehat{S_\phi},\qquad S_\phi=\pi_0\big(\mathrm{Cent}(\phi,\hat G)/Z(\hat G)^\Gamma\big) \]
\dimtxt{For tempered $\phi$ and quasi-split $G$.}
""",
        [
            "Beyond {GL(n)|G L n}, the correspondence is not injective. Its fibers are finite sets, called L-packets.",
            "Here is the simplest cause. Restrict an irreducible representation of {GL(2)|G L 2} to {SL(2)|S L 2}. It can break into pieces. The pieces share one parameter, because the dual of {SL(2)|S L 2} is {PGL(2)|P G L 2}, and {PGL(2)|P G L 2} cannot see a twist.",
            "A finite group built from the centralizer of the parameter indexes each packet. To make that precise, you need a choice of rigidifying data. That is the role of the rigid inner forms in Kaletha's paper, in your list. Kaletha and Taibi survey the local conjecture.",
        ],
    ),
    (
        "The rest of the spectrum",
        r"""
\[ L^2=L^2_{\text{cusp}}\oplus L^2_{\text{res}}\oplus L^2_{\text{cont}} \]
\pause
\[ E_{12}\ \leftrightarrow\ 1\oplus\chi_{\mathrm{cyc}}^{11},\qquad\Delta\bmod691\text{ falls on this point} \]
\pause
\[ \mathbf 1_{GL_2}:\ c_p=\{p^{1/2},p^{-1/2}\}\qquad\hl{\psi:L_F\times SL_2\to{}^LG}\qquad\dimtxt{Arthur} \]
""",
        [
            "The spectrum contains more than cusp forms. Cuspidal representations are the atoms. Eisenstein series build the continuous spectrum from smaller Levi subgroups. Their residues give the rest of the discrete spectrum. Langlands proved this decomposition. The Delorme paper and Garrett's notes in your list treat it.",
            "You have seen one effect. {E_12|E 12} corresponds to 1 plus the 11th power of the cyclotomic character, a reducible parameter. Delta mod 691 lands on that point. The congruence in video two is a cusp form that meets an Eisenstein series.",
            "Now a residual example. The trivial representation of {GL(2)|G L 2} is automorphic. Its Satake parameters are p to the one half and p to the minus one half. So the Ramanujan bound fails for it. Arthur adds a second {SL(2)|S L 2} to the parameter to record this. With that, he classified the discrete spectrum of symplectic and orthogonal groups.",
        ],
    ),
    (
        "What is known",
        r"""
\vspace{0.05cm}
\renewcommand\arraystretch{1.22}
\begin{tabular}{l|l}
$GL_1$, number fields & class field theory\\
$GL_n$, local & Harris--Taylor, Henniart\\
elliptic curves over $\Q$ & Wiles, Taylor, Breuil, Conrad, Diamond\\
odd $2$-dimensional, $\Q$ & Khare--Wintenberger, Serre's conjecture\\
classical groups & Arthur, 2013\\
$GL_n$, function fields & L.\ Lafforgue, 2002\\
any $G$, function fields & V.\ Lafforgue: automorphic to parameter
\end{tabular}
\pause
\vspace{0.25cm}

\quoteline{Number fields, general $G$: open.}
""",
        [
            "Here is the current state. {GL(1)|G L 1} is class field theory. Local {GL(n)|G L n} is known. Over Q, elliptic curves are modular, and Khare and Wintenberger proved Serre's conjecture on two-dimensional odd representations mod p. Arthur handled classical groups. Over function fields, Laurent Lafforgue proved {GL(n)|G L n}, and Vincent Lafforgue built parameters from automorphic forms for every reductive group.",
            "Over number fields and general groups, the global correspondence remains open.",
        ],
    ),
    (
        "How the proofs work",
        r"""
\vspace{0.05cm}
\renewcommand\arraystretch{1.22}
\begin{tabular}{l|l}
Shimura varieties & automorphic $\to$ Galois, through cohomology\\
trace formula & transfer between groups\\
modularity lifting & Galois $\to$ automorphic\\
converse theorems & $L$-functions $\to$ automorphic
\end{tabular}
\pause
\vspace{0.3cm}

\dimtxt{Your list: Shimura varieties and trace formulas are later sections.}
""",
        [
            "Four tools do most of the work. The cohomology of Shimura varieties produces Galois representations from automorphic forms. The trace formula compares two groups and proves transfers. Modularity lifting goes from Galois to automorphic. Converse theorems build an automorphic form from good L-functions.",
            "Your list has separate sections for Shimura varieties and trace formulas. Later videos can cover those two.",
        ],
    ),
    (
        "Where recent work goes",
        r"""
\vspace{0.05cm}
\quoteline{Match categories, not only points.}
\vspace{0.15cm}
\pause

Zhu: representations $\leftrightarrow$ coherent sheaves on the stack of parameters
\pause

\vspace{0.15cm}
Prasanna--Venkatesh: one form in many degrees $\leftrightarrow$ motivic cohomology of the adjoint motive
\pause

\vspace{0.15cm}
Calegari--Venkatesh: Jacquet--Langlands for torsion classes
""",
        [
            "Recent work in your list changes the target. It matches categories, and not only points.",
            "Zhu proposes that a category of representations matches coherent sheaves on the stack of Langlands parameters. Feng and Harris survey these derived structures.",
            "Prasanna and Venkatesh consider a form that appears in several cohomological degrees. They propose that motivic cohomology of the adjoint motive explains that range.",
            "Calegari and Venkatesh ask for a Jacquet-Langlands correspondence for torsion classes, on Bianchi three-manifolds. Geometric Langlands is a separate section of your list.",
        ],
    ),
    (
        "Test yourself",
        r"""
\vspace{0.05cm}
\textbf{1.} What is the dual group of $SO_5$?
\pause

\hl{$Sp_4$.}
\pause

\vspace{0.2cm}
\textbf{2.} $a_{13}(f)=-1$. How many roots does $x^3-x-1$ have mod $13$?
\pause

\hl{$0$. Frobenius is a $3$-cycle.}
\pause

\vspace{0.2cm}
\textbf{3.} $c_p=\{\alpha,\alpha^{-1}\}$. What is the class of $\mathrm{Sym}^3\pi$?
\pause

\hl{$\{\alpha^3,\alpha,\alpha^{-1},\alpha^{-3}\}$, of degree $4$.}
""",
        [
            "Answer before I do. What is the dual group of {SO(5)|S O 5}? ||2.5",
            "{Sp(4)|S P 4}. Odd orthogonal and symplectic groups swap.",
            "Next. The coefficient {a_13|ay 13} of our form is minus 1. How many roots does the polynomial have mod 13? ||2.5",
            "None, because the roots number {a_p|ay p} plus 1. Frobenius is a three-cycle.",
            "Last. The class at p is alpha and alpha inverse. What is the class of the third symmetric power? ||2.5",
            "Alpha cubed, alpha, alpha inverse, and alpha to the minus 3. The Euler factor has degree 4.",
        ],
    ),
    (
        "The whole subject",
        r"""
\vspace{0.05cm}
\summary{%
1. Galois and automorphic objects give a \textbf{conjugacy class} at good primes.\\[0.5mm]
2. \textbf{Satake}: the Hecke algebra is the class functions on $\hat G$.\\[0.5mm]
3. \textbf{The dual group} swaps roots and coroots.\\[0.5mm]
4. Each representation of $\hat G$ gives an \textbf{L-function}.\\[0.5mm]
5. Each map of dual groups should give a \textbf{transfer}.\\[0.5mm]
6. Bad primes need \textbf{parameters and packets}.}
\pause
\vspace{0.1cm}

\dimtxt{Good next reads from your list: Buzzard and Gee; Bump; Arthur on Langlands.}
""",
        [
            "The whole subject, in six lines. Galois and automorphic objects each give a conjugacy class at good primes. Satake says the Hecke algebra is the class functions on G hat. The dual group swaps roots and coroots. Each representation of G hat gives an L-function. Each map of dual groups should give a transfer. And bad primes need parameters and packets.",
            "Good next reads from your list are Buzzard and Gee for the precise conjecture, and Bump for {GL(2)|G L 2}. Arthur's account of Langlands is also useful. The annotation in your list points to its penultimate section. Kaletha and Taibi, Feng and Harris, and Prasanna and Venkatesh are harder. Return to them later.",
        ],
    ),
]
