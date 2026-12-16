"""Verify all saved summaries without loading the study solver."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import rel_entr

def check(path):
    def get(stem):
        return pd.read_csv(path/(stem+'.csv'))
    f,s,z,k=map(get,['frozen','standalone','transforms','keys'])
    assert len(f)==60 and len(s)==360 and len(z)==432 and len(k)==12
    assert set(s.budget)=={'zero','plugin','two'} and set(f.budget)=={'frozenC'}
    assert (k.stream==904).all() and k.inputs.nunique()==k.outputs.nunique()==12
    assert k.N.sum()==180000
    for t,expected in [(s,{500:20000,5000:10000}),(f,{500:2000,5000:600})]:
        assert (t.N==t.n.map(expected)).all()
        assert (t.k==t.n.map({500:467,5000:4555})).all()
        assert (t.w99>=t.w95).all() and (t.max_width>=t.w99).all()
        assert (t.joint+t.mass_fail+t.low+t.high-t.both-1).abs().max()<5.e-9
        assert (t.ambiguous==0).all()
        ix=['law','n','ratio','budget']
        g=t.merge(t[t.arm=='E'][ix+['joint','width']],on=ix,suffixes=('','_E'))
        assert len(g)==len(t)
        assert (g.joint-g.joint_E-g.jdiff).abs().max()<5.e-9
        assert (g.width-g.width_E-g.wdiff).abs().max()<5.e-8
        assert ((t.lower<=t.joint)&(t.joint<=t.upper)).all()
        for bound in [t.lower,t.upper]:
            kl=rel_entr(t.joint,bound)+rel_entr(1-t.joint,1-bound)
            interior=(bound>0)&(bound<1)
            assert np.max(abs((kl*t.N)[interior]-np.log(840/.05)))<5.e-5
        code=np.where(t.lower>=.95,'pass',np.where(t.upper<.95,'fail','open'))
        assert (code==t.gate).all()
    assert (s.joint*s.N-np.rint(s.joint*s.N)).abs().max()<1.e-6
    good=z[(z.arm!='C0')|(z.origin==0)]
    assert (good.max_sd<1.e-8).all() and (good.changed==0).all()
    print('Verified 420 rates and paired summaries, 12 stream keys and 432 affine transformation summaries.')

if __name__=='__main__':
    check(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent)
