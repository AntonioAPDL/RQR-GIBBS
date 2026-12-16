"""Typeset the local curves and observations on common axes."""
from run import *
def draw(dest):
    c=pd.read_csv(dest/'capacity.csv')
    s=pd.read_csv(dest/'rules.csv')
    def point(x,y): return f'({(x-1.3)*10:.5f},{(y-.8)*27:.5f})'
    a=[r'\begin{tikzpicture}[font=\sffamily\footnotesize]',
       r'\fill[sea!8] (3.9501,0) rectangle (7.01058,5.4);']
    for y in (80,85,90,95,100):
        opts='copper,densely dashed' if y==95 else 'slate!26'
        a.append(fr'\draw[{opts}] (0,{(y-80)*.27})--(13,{(y-80)*.27});')
        a.append(fr'\node[left,slate] at (0,{(y-80)*.27}) {{{y}\%}};')
    for x in (1.3,1.5,1.7,1.9,2.1,2.3,2.5):
        a.append(fr'\node[below,slate] at {point(x,.8)} {{{x}}};')
    for i in (0,1):
        color=['ink','sea'][i]
        f=lambda x:ndtr(Z)*(ndtr(x)+ndtr((1+i)*x)-1)
        coords=' '.join(point(x,f(x)) for x in np.linspace(1.3,2.6,105))
        a.append(fr'\draw[{color},line width=1.3pt] plot coordinates {{{coords}}};')
        x=c if i else s[s.rule=='zero']
        for t in x[(x.n==5000)&(x.law=='EXP')].itertuples():
            pt=point(t.r,t.C if i else t.J)
            a.append(fr'\draw[{color},line width=.7pt] {point(t.r,t.lower)}--{point(t.r,t.upper)};')
            a.append(fr'\filldraw[fill=white,draw={color},line width=1.05pt] {pt} circle (2.1pt);')
    a.extend([r'\node[sea,anchor=west] at (.03,3.38) {Known law};',
              r'\node[ink,anchor=west] at (1.95,.86) {Local minimax};',
              r'\node[slate] at (6.5,-.77) {Scientific tolerance in displacement standard errors, $r$};',
              r'\end{tikzpicture}'])
    (dest/'limits.tex').write_text('\n'.join(a)+'\n')
if __name__=='__main__': draw(Path(sys.argv[1]))
