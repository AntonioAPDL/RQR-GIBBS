"""Validate stress summaries and independently locate population optima."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import ndtri, stdtrit
from scipy.optimize import brentq
from run import D, MIX, H, phi, density, tails, moments, poly, METHODS

def optimum(law,c,e):
    def q(u):
        if law=="contact":
            return poly.Q(u)
        if law=="normal":
            return ndtri(u)
        if law=="t3":
            return stdtrit(3,u)
        if law=="LN":
            return np.exp(H*ndtri(u))
        if law=="mirror":
            return -np.exp(H*ndtri(1-u))
        return brentq(lambda x: tails(law,x)[0]-u,-20.,40.)
    def shift(u):
        return (tails(law,q(u+c))[2]-tails(law,q(u))[2])/c
    def slope(u):
        return 1/density(law,q(u+c))-1/density(law,q(u))
    lo,hi = 1e-8,1-c-1e-8
    start = .15 if law=="contact" else brentq(slope,lo,hi)
    z = shift(start)
    u = start
    regime = "slack"
    if abs(z)>e+1e-10:
        u = brentq(lambda a: shift(a)-np.sign(z)*e,lo,hi)
        assert -np.sign(z)*slope(u)>0
        regime = "lower" if z<0 else "upper"
    elif abs(z)>=e-1e-10:
        assert abs(slope(u))<1e-9
        regime = "contact"
    a,b = q(u),q(u+c)
    if law in MIX:
        assert b-a<4
        assert q(c)>1 and q(1-c)<-1
        assert -3<a<-1 and 1<b<3
    assert abs(shift(u))<=e+1e-8
    assert abs(tails(law,b)[0]-tails(law,a)[0]-c)<1e-8
    return dict(regime=regime,unrestricted_D=z,u=u,L=a,U=b,D=shift(u),slope=slope(u),
                width=(b-a)/moments(law)[1])

def check(out):
    def read(name):
        return pd.read_csv(out/(name+".csv"))
    tab = read("cells")
    groups = read("conditions")
    pair = read("pair")
    assert len(tab)==168 and len(groups)==72 and len(pair)==32
    assert tab.attempts.sum()==195000 and tab.errors.sum()==0 and tab.infroots.sum()==0
    assert pair.attempts.sum()==96000 and (pair.returned==pair.attempts).all()
    assert (tab.attempts==tab.returns).all() and set(tab.method)==set(METHODS)
    assert (tab.joint==np.round(tab.rate*tab.attempts)).all()
    assert (tab.meanpass+tab.low+tab.high==tab.attempts).all()
    assert (tab.joint<=tab[["mass","meanpass"]].min(axis=1)).all()
    assert (tab.rate.between(tab.lo,tab.hi)).all()
    assert np.allclose(tab.gains-tab.losses,tab.attempts*tab["diff"])
    assert tab.query("law=='LN' and n==100").rate.max() < .914302
    z = tab[tab.stream.eq("iid")&tab.law.isin(MIX)]
    by = ['law','scenario','method']
    for col in ['joint','attempts','clip','mass','meanpass','full','gains','losses']:
        assert z.groupby(by)[col].sum().equals(groups.groupby(by)[col].sum())
    g = []
    for r in tab.query("stream=='iid' and method=='common'").itertuples():
        g.append(dict(law=r.law,n=r.n,c=r.c,e=r.e,scenario=r.scenario,**optimum(r.law,r.c,r.e)))
    x = pd.DataFrame(g)
    assert not x.duplicated(['law','n','scenario']).any()
    assert x.query('law=="rare010" and scenario=="e05"').iloc[0].regime=="lower"
    x.to_csv(out/'activity.csv',index=False,float_format='%.10g')
    print("195,000 stress decisions and 96,000 coupled decisions accounted for.")
    print(x[['law','n','scenario','regime','D','width']].to_string(index=False))

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]) if len(sys.argv)>1 else D)
