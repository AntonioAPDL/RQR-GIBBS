"""One decomposition at equal .95 requirements. Conditional policy values are LP estimates."""
from pathlib import Path
import sys
import pandas as pd

def draw(source):
    oracle=pd.read_csv(source/'oracle.csv').groupby('domain').cost95.max()
    lp=pd.read_csv(source/'envelope.csv').query("goal=='target95'").set_index('family').value
    lines=[r'\begin{tikzpicture}[x=0.87cm,y=1cm,font=\small\sffamily]']
    for x in range(0,11,2):
        lines.append(fr'\draw[slate!18] ({x},.35)--({x},4.45);\node[below,slate] at ({x},.35) {{{x}}};')
    for i,(domain,label,family) in enumerate([
        ('guard','Old band','old'), ('plugin','Fitted correlation','plug'),
        ('rate','Rate expansion','rate'),('out','Relative expansion','out'),('full','Full profile',None)]):
        y=4.13-i*.88
        v=oracle[domain]
        lines.append(fr'\node[left,ink] at (-.15,{y}) {{{label}}};')
        lines.append(fr'\fill[sea] (0,{y-.15}) rectangle ({v:.6f},{y+.15});')
        lines.append(fr'\node[left,white,font=\sffamily\footnotesize] at ({v:.6f},{y}) {{{v:.2f}}};')
        if family:
            c=lp[family]
            assert c>v
            lines.append(fr'\fill[ink] ({v:.6f},{y-.15}) rectangle ({c:.6f},{y+.15});')
            lines.append(fr'\node[right,ink] at ({c:.6f},{y}) {{{c:.2f}}};')
        else:
            lines.append(fr'\node[right,slate,font=\sffamily\footnotesize] at ({v+.1:.6f},{y}) {{Oracle only}};')
    lines += [r'\node[slate,font=\footnotesize\sffamily] at (5,-.39) {Larger mean width over the two laws (SD)};',r'\end{tikzpicture}']
    (source/'decomposition.tex').write_text('\n'.join(lines)+'\n')


if __name__=='__main__': draw(Path(sys.argv[1]))
