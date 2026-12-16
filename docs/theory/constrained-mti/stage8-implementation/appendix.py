"""Typeset the repository proofs as a self-contained LaTeX appendix via Pandoc 3."""
import re
import subprocess
import sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
url="https://github.com/AntonioAPDL/RQR-GIBBS/blob/research/mti-stage8-bridge/"
main=r"""\documentclass[11pt]{article}
\usepackage[letterpaper,left=.73in,right=.73in,top=.91in,bottom=.84in,headheight=15pt,headsep=18pt]{geometry}
\usepackage{graphicx,amsmath,amssymb,lmodern,booktabs,longtable,array,calc,amsthm,xcolor,fancyhdr,microtype}
\definecolor{ink}{HTML}{182E42}\definecolor{sea}{HTML}{006E69}\definecolor{copper}{HTML}{AE4A22}
\usepackage[colorlinks=true,linkcolor=sea,urlcolor=sea,pdftitle={MTI Stage 8 | Proofs and statistical comparisons}]{hyperref}
\pdfstringdefDisableCommands{\def\color#1{}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\sffamily\small\bfseries\color{sea}MEAN-TILTED INTERVALS}
\fancyhead[R]{\sffamily\small Stage 8 \quad / \quad Proof appendix}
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
items=[('A','theory/exact.md'),('B','theory/asymptotic.md'),('C','rates/agreement.md'),
       ('D','prior/README.md'),('E','prior/sources.md')]
for letter,file in items:
    source=BASE/file
    text=source.read_text()
    def rel(m):
        p=(source.parent/m[1]).resolve().relative_to(BASE.parents[3])
        return ']('+url+str(p)+')'
    text=re.sub(r'\]\((?!https?://)([^)]+)\)',rel,text)
    s=subprocess.run(['pandoc','-f','markdown-smart','-t','latex','--wrap=none','--no-highlight'],
                     input=text,text=True,capture_output=True,check=True).stdout
    s=s.replace('∎',r'$\square$').replace('√',r'$\surd$').replace('−','-')
    s=s.replace(r'\section{',r'\section{\sffamily ').replace(r'\subsection{',r'\subsection{\sffamily\color{sea} ')
    main+=(r'\clearpage' if letter!='A' else '')+r'{\bfseries\sffamily\color{copper}APPENDIX '+letter+r'\par}\vspace{-10pt}'+'\n'+s+'\n'
    if letter=='A': main+=(BASE/'verification.tex').read_text()
    if letter=='C':
        main+=r'''
\begin{center}
\includegraphics[width=.97\linewidth,height=.47\textheight,keepaspectratio]{shifts.pdf}
\end{center}
{\small\textbf{Fixed-input diagnostics.} The empirical and Gaussian fits use the same observations at $k=.9n$, $d=0$. Panel A measures changes in response units, scaled by $\sqrt n$. Panel B multiplies the signed changes at both endpoints by $\sqrt n$ and their respective endpoint densities for a growing precision. Whiskers span two Monte Carlo standard errors on either side of the mean. The prior center in panel B is 1 for the normal and zero for the two skewed laws. The lognormal converges slowly. Each law uses 4,000 samples at $n=500$ and 600 at $n=128{,}000$, with intermediate sizes detailed in the rates directory.}
'''
Path(sys.argv[1]).write_text(main+r'\end{document}'+'\n')
