"""Independent consistency checks of stream 505 aggregate files."""
from pathlib import Path
from math import log
import sys
import pandas as pd
import numpy as np
from scipy.special import kl_div
from transfer_laws import MIX

def check(d):
    tab=pd.read_csv(d/'transfer.csv')
    arch=pd.read_csv(d/'existence.csv')
    runs=pd.read_csv(d/'seeds.csv')
    keys=['law','n','mode','setting']
    assert len(runs)==19 and runs.draws.is_unique and runs.N.sum()==38000
    assert runs.reflected.sum()==32000
    assert len(tab)==205 and tab.N.eq(2000).all() and len(arch)==41
    assert tab.groupby(keys).size().eq(5).all() and not tab.duplicated(keys+['method']).any()
    assert set(tab.method)=={'adaptive','fixed','common','boot','zero'}
    assert tab.joint.le(tab.mass+1e-9).all() and (tab.joint+tab.above+tab.below<=1+1e-9).all()
    assert (tab.width>0).all() and (tab.p99>=tab.p90).all() and (tab.p90>=tab['median']).all()
    x=tab.set_index(keys)
    fixed=x[x.method=='fixed'].reindex(x.index)
    assert np.max(abs(x.dJ-(x.gains-x.losses)))<1e-9
    assert np.max(abs(x.dJ-(x.joint-fixed.joint)))<1e-9
    assert np.max(abs(x.dW-(x.width-fixed.width)))<1e-7
    y=arch.set_index(keys).reindex(x.index)
    for group,subset in [('full',np.ones(len(x),bool)),('menu',x.method.isin(['adaptive','fixed','common']))]:
        assert np.all(x.joint[subset]<=y[group+'_R'][subset]+1e-9)
    for a,b in [('full','guard'),('guard','menu')]:
        assert np.all(y[a+'_R']>=y[b+'_R'])
        assert np.all(y[a+'_W95'].fillna(np.inf)<=y[b+'_W95'].fillna(np.inf)+1e-9)
    def verify_ci(r,lo,hi):
        assert np.all((lo>=0)&(hi<=1)&(lo<=r)&(r<=hi))
        # CSV values have 10 significant digits. Check a rounding interval
        # in probability units because the KL derivative diverges near 1.
        for t,sign in [(lo,-1),(hi,1)]:
            use=(t>0)&(t<1)
            err=6e-11
            def dev(sh):
                x=np.clip(r[use]-sh*sign,0,1)
                p=np.clip(t[use]+sh*sign,0,1)
                return 2000*(kl_div(x,p)+kl_div(1-x,1-p))-log(2*41*8/.05)
            assert np.all(dev(-err)<=0) and np.all(dev(err)>=0)
    # The iid success probability is a convex combination of conditional probabilities.
    def mixture(df,r,lo,hi):
        verify_ci(df[r],df[lo],df[hi])
        cols=['law','n','setting']+(['method'] if 'method' in df else [])
        t=df[df.law.isin(MIX)].set_index(cols)
        a,b=(t[t['mode']==s].sort_index() for s in ['iid','none'])
        assert a.index.equals(b.index)
        p=np.array([(1-MIX[l][0])**n for l,n,*_ in a.index])
        assert np.all(a[lo]<=p*b[hi]+1-p+1e-9)
        assert np.all(a[hi]>=p*b[lo]-1e-9)
    mixture(tab,'joint','lo','hi')
    for m in ['full','guard','menu']:
        assert arch[m+'_W95'].notna().eq(arch[m+'_R']>=.95).all()
        mixture(arch,m+'_R',m+'_lo',m+'_hi')
    print('Stream 505 matched counts, projections, paired effects, conditional mixtures and KL limits.')
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    check(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
