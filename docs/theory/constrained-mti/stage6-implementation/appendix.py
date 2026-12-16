"""Typeset the repository proofs as a self-contained LaTeX appendix via Pandoc 3."""
import re
import subprocess
import sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
url="https://github.com/AntonioAPDL/RQR-GIBBS/blob/research/mti-stage6-outward/docs/theory/constrained-mti/"
main=r"""\documentclass[11pt]{article}
\usepackage[letterpaper,left=.82in,right=.82in,top=.91in,bottom=.84in,headheight=15pt,headsep=18pt]{geometry}
\usepackage{amsmath,amssymb,lmodern,booktabs,amsthm,xcolor,fancyhdr,microtype}
\definecolor{ink}{HTML}{182E42}\definecolor{sea}{HTML}{006E69}\definecolor{copper}{HTML}{AE4A22}
\usepackage[colorlinks=true,linkcolor=sea,urlcolor=sea,pdftitle={MTI Stage 6 | Proofs and statistical comparisons}]{hyperref}
\pdfstringdefDisableCommands{\def\color#1{}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\sffamily\small\bfseries\color{sea}MEAN-TILTED INTERVALS}
\fancyhead[R]{\sffamily\small Stage 6 \quad / \quad Proof appendix}
\fancyfoot[L]{\sffamily\small\color{sea}December 2026}
\fancyfoot[R]{\sffamily\bfseries\thepage}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt plus 1pt minus 1pt}
\setcounter{secnumdepth}{0}
\setlength{\emergencystretch}{2em}
\providecommand{\tightlist}{\setlength{\itemsep}{0pt}\setlength{\parskip}{0pt}}
\widowpenalty=9000\clubpenalty=9000
\allowdisplaybreaks[1]
\raggedbottom
\begin{document}\color{ink}
"""
items=[('A','theory/guard.md'),('B','theory/minimax.md'),('C','theory/minimax-uniqueness.md'),
       ('D','theory/deployment.md'),('E','dual/README.md')]
for letter,file in items:
    source=BASE/file
    text=source.read_text()
    def rel(m):
        p=(source.parent/m[1]).resolve().relative_to(BASE.parent)
        return ']('+url+str(p)+')'
    text=re.sub(r'\]\((?!https?://)([^)]+)\)',rel,text)
    text=re.sub(r'(?m)^\| Law .*?(?:\n\|.*)+$',r'TABLEHERE',text)
    s=subprocess.run(['pandoc','-f','markdown-smart','-t','latex','--wrap=none','--no-highlight'],
                     input=text,text=True,capture_output=True,check=True).stdout
    s=s.replace('TABLEHERE',r"""\begin{center}\small
\begin{tabular}{@{}lrrrrrr@{}}\toprule
Law & $\rho$ & $\tau$ & Guard gap & Fitted gain & Remaining gap & Recovered\\ \midrule
LN & .329735 &1.682446&20.1991&.1290&20.0701&.639\%\\
Matched&.312183&1.683172&38.2499&.2244&38.0254&.587\%\\\bottomrule
\end{tabular}\end{center}""")
    s=s.replace(r'\section{',r'\section{\sffamily ').replace(r'\subsection{',r'\subsection{\sffamily\color{sea} ')
    for title in ('5. How much of the oracle gap is recovered?', 'Interpretation for this experiment'):
        prefix=r'\subsection{\sffamily\color{sea} '+title
        s=s.replace(prefix,r'\clearpage '+prefix)
    main+=(r'\clearpage' if letter!='A' else '')+r'{\bfseries\sffamily\color{copper}APPENDIX '+letter+r'\par}\vspace{-10pt}'+'\n'+s+'\n'
Path(sys.argv[1]).write_text(main+r'\end{document}'+'\n')
