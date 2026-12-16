"""Draw the replication's residual distribution. Needs only pandas and TikZ."""
from pathlib import Path
import argparse

import pandas as pd

HERE=Path(__file__).resolve().parent
LABELS={"LN":"Lognormal 1.25","Matched":"Bounded match","LNlight":"Lognormal .65","EXP":"Exponential"}

def make(path):
    frame=pd.read_csv(path/"errors.csv")
    cells=frame.query("term=='resid' and method=='fit'").set_index(["law","n","scope"])
    assert len(cells)==16 and cells.q05.min()>-2 and cells.q95.max()<1.35
    lines=[r"\begin{tikzpicture}[x=1.60cm,y=.95cm,font=\sffamily\footnotesize]",
           r"\definecolor{resAll}{HTML}{006E69}",
           r"\definecolor{resNear}{HTML}{B24C21}",
           r"\definecolor{resGrey}{HTML}{496174}",
           r"\foreach \x/\lbl in {-1.5/{-1.5},-1/{-1},-.5/{-.5},0/0,.5/.5,1/1}{",
           r"\foreach \offset in {0,3.65}{",
           r" \draw[resGrey!20] (\x+\offset,0.45)--(\x+\offset,4.55);",
           r" \node[below,text=resGrey] at (\x+\offset,0.45) {$\lbl$};}}",
           r"\foreach \offset in {0,3.65}{",
           r" \draw[resGrey,densely dashed] (\offset,0.45)--(\offset,4.55);}",
           r"\node[font=\sffamily\bfseries\small] at (-.25,4.84) {$n=500$};",
           r"\node[font=\sffamily\bfseries\small] at (3.40,4.84) {$n=5{,}000$};"]
    for i,(law,label) in enumerate(LABELS.items()):
        row=4-i
        lines.append(r"\node[anchor=east] at (-2,"+str(row)+") {"+label+"};")
        for n,shift in [(500,0.),(5000,3.65)]:
            for scope,dy,col in [("all",.15,"resAll"),("boundary",-.15,"resNear")]:
                vals=cells.loc[(law,n,scope)]
                q05,q25,med,q75,q95=[f"{x+shift:.5f}" for x in vals[["q05","q25","median","q75","q95"]]]
                y=f"{row+dy:.2f}"
                lines.extend([rf"\draw[{col},line width=.85pt] ({q05},{y})--({q95},{y});",
                         rf"\draw[{col},line width=4pt] ({q25},{y})--({q75},{y});",
                         rf"\filldraw[fill=white,draw={col},line width=1pt] ({med},{y}) circle (1.7pt);"])
    lines.extend([r"\node[text=resAll] at (-.65,-.28) {All draws};",
                  r"\node[text=resNear] at (2.85,-.28) {Near the boundary ($|L|\le .25$)};",
                  r"\end{tikzpicture}"])
    (path/"residuals.tex").write_text("\n".join(lines)+"\n")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("dir",type=Path,nargs="?",default=HERE)
    make(parser.parse_args().dir)
