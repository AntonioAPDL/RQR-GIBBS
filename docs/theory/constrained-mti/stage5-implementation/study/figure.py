"""Two single-law frontiers, saved as vector paths for the report."""
from pathlib import Path
import pandas as pd
import sys

D=Path(__file__).resolve().parent
F=pd.read_csv(D/'frontier.csv')
R=pd.read_csv(D/'results.csv')
def figure(law,upper):
    out=[r'\begin{tikzpicture}[x=1cm,y=1cm,font=\sffamily\footnotesize]']
    add=out.append
    def X(x): return (x-.85)/.15*13.65
    def Y(y): return (y-2)/(upper-2)*4.1
    xy=lambda x,y:f'({X(x):.4f},{Y(y):.4f})'
    for y in range(2,upper+1,2):
        add(fr'\draw[slate!19] {xy(.85,y)} -- {xy(1,y)};')
        add(fr'\node[left,slate] at {xy(.85,y)} {{{y}}};')
    for i in [85,90,95,100]:
        add(fr'\node[below,slate] at {xy(i/100,2)} {{{i}\%}};')
    add(fr'\draw[slate,densely dotted] {xy(.95,2)}--{xy(.95,upper)};')
    for key,style in [('five_fixed','ink,line width=1.2pt'),('dense_fixed','copper,dashed,line width=1pt'),
                      ('guard','sea!90!black,line width=.95pt'),('full','sea!90!black,dash pattern=on 1.2pt off 1.5pt,line width=1.1pt')]:
        pts=F.loc[F.law==law,['r',key]].dropna()
        add('\\draw['+style+'] '+' -- '.join(xy(*row) for row in pts.to_numpy())+';')
    for a in ['common','boot','zero','adaptive','dense_adaptive','fixed']:
        z=R[(R.law==law)&(R.method==a)].iloc[0]
        pt=xy(z.joint,z.width)
        if a in ['adaptive','dense_adaptive']:
            add(fr'\fill[white] {pt} circle (3.4pt);')
            if a=='adaptive': add(fr'\fill[sea] {pt} circle (2.6pt);')
            else: add(fr'\draw[sea,thick] {pt} ++(-2pt,-2pt) rectangle ++(4pt,4pt);')
        elif a=='fixed': add(fr'\fill[ink] {pt} circle (2.1pt);')
        else:
            pos={'boot':'above left','zero':'left','common':'below right'}[a]
            if a=='zero': pos='left,yshift=4pt'
            if a=='common':pos='below,yshift=-2pt'
            name={'boot':'Bootstrap','zero':'Zero','common':'Common'}[a]
            add(fr'\fill[slate] {pt} circle (1.9pt);\node[{pos},slate,font=\sffamily\scriptsize] at {pt} {{{name}}};')
    add(r'\end{tikzpicture}')
    return '\n'.join(out)+'\n'
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else D
    for key,h in [('LN',10),('Matched',14)]:
        (out/(key+'.tex')).write_text(figure(key,h))
