"""Independent Python reconstruction of the twelve published response laws."""
from pathlib import Path
from fractions import Fraction
import json
import hashlib
import sys

import numpy as np
import pandas as pd
from scipy import stats as st
from scipy.integrate import quad_vec
from scipy.special import ndtr, ndtri, gammainc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parents[1] / 'stage2'))
from scan_check import required, confidence

CONFIG = ROOT / 'application/config'
SOURCE = CONFIG / 'mti_skewness_publication_20261122.json'
PUBLISH = json.loads(SOURCE.read_text())
EXT = ROOT / PUBLISH['study_config']
SPEC = json.loads(EXT.read_text())
BASE = ROOT / SPEC['validation_config']
GRID = ROOT / PUBLISH['evidence_dir']
ADDED = GRID / 'added_cells.csv'
ORIGINAL = ROOT / PUBLISH['historical_evidence'] / 'simulation_cells.csv'
COMBINED = ROOT / 'figures/data/mti_gibbs_skewness_20261122/combined_cells.csv'
PRIMARY = GRID / 'primary_cells.csv'
ORACLE = GRID / 'population_content_references.csv'
IDS = PUBLISH['law_order']
LAWS = {s['dgp_id']: s for s in json.loads(BASE.read_text())['dgps']}
EXTRA = {s['id']: s for s in SPEC['laws'] if not s['conditional']}
REPS = 32
SEED = [31071963, 301]


class Law:
    """Raw CDF, partial first moment and quantiles, standardized for fitting."""
    def __init__(self, key):
        self.key = key
        self.spec = (LAWS | EXTRA)[key]
        v = self.spec
        fam = v['family']
        self.family = fam
        if fam == 'normal':
            d = st.norm()
        elif fam == 'standardized_student_t':
            d = st.t(v['df'])
        elif fam == 'centered_exponential':
            d = st.expon(scale=1/v['rate'])
        elif fam == 'standardized_asymmetric_laplace':
            tau = v['tau']
            d = st.laplace_asymmetric(np.sqrt(tau/(1-tau)), scale=v['scale']/np.sqrt(tau*(1-tau)))
        elif fam == 'standardized_two_piece_normal':
            assert v['left_scale'] == 1 and v['right_scale'] == 12
            self.mu = 11*np.sqrt(2/np.pi)
            self.sd = np.sqrt(133-self.mu**2)
            return
        elif fam == 'standardized_beta':
            d = st.beta(v['shape1'], v['shape2'])
        elif fam == 'standardized_gamma':
            d = st.gamma(v['shape'], scale=v['scale'])
        elif fam in ('standardized_lognormal', 'lognormal'):
            self.h = v.get('logsd', v.get('sdlog'))
            assert v.get('meanlog', 0) == 0
            d = st.lognorm(self.h)
        elif fam == 'weibull':
            d = st.weibull_min(v['shape'], scale=v['scale'])
        elif fam == 'invgauss':
            d = st.invgauss(v['mean']/v['shape'], scale=v['shape'])
        elif fam == 'lomax':
            d = st.lomax(v['shape'], scale=v['scale'])
        else:
            raise ValueError(fam)
        self.d = d
        self.mu, self.sd = d.mean(), d.std()

    def q(self, u):
        if self.family == 'standardized_two_piece_normal':
            z = np.where(u<1/13, ndtri(6.5*u), 12*ndtri((11+13*u)/24))
        else:
            z = self.d.ppf(u)
        return (z-self.mu)/self.sd

    def stats(self, z):
        """P(Y<=z), P(Y>z), E[Y 1(Y<=z)] in standardized coordinates."""
        x = self.mu+self.sd*np.asarray(z)
        v, fam = self.spec, self.family
        if fam == 'standardized_two_piece_normal':
            left = x<0
            p = np.where(left, 2/13*ndtr(x), (24*ndtr(x/12)-11)/13)
            sf = np.where(left, 1-p, 24/13*ndtr(-x/12))
            m = np.where(left, -2/13*st.norm.pdf(x), self.mu-288/13*st.norm.pdf(x/12))
        else:
            p, sf = self.d.cdf(x), self.d.sf(x)
            if fam == 'normal':
                m = -self.d.pdf(x)
            elif fam == 'standardized_student_t':
                m = -(v['df']+x*x)/(v['df']-1)*self.d.pdf(x)
            elif fam == 'centered_exponential':
                m = self.mu*p-x*sf
            elif fam == 'standardized_asymmetric_laplace':
                m = np.where(x<0,p*(x-v['scale']/(1-v['tau'])),
                             self.mu-sf*(x+v['scale']/v['tau']))
            elif fam == 'standardized_beta':
                m = self.mu*st.beta.cdf(x, v['shape1']+1, v['shape2'])
            elif fam == 'standardized_gamma':
                m = self.mu*gammainc(v['shape']+1,np.maximum(x,0)/v['scale'])
            elif fam in ('standardized_lognormal','lognormal'):
                with np.errstate(divide='ignore'):
                    m = self.mu*ndtr(np.log(np.maximum(x,0))/self.h-self.h)
            elif fam == 'weibull':
                m = self.mu*gammainc(1+1/v['shape'],(np.maximum(0,x)/v['scale'])**v['shape'])
            elif fam == 'invgauss':
                assert self.mu == 1 and v['shape'] == .25
                with np.errstate(divide='ignore'):
                    t = .5/np.sqrt(np.maximum(x,0))
                    m = ndtr(t*(x-1))-np.exp(.5)*ndtr(-t*(x+1))
            elif fam == 'lomax':
                m = np.where(x<=0,0,self.mu-sf*(x+(v['scale']+x)/(v['shape']-1)))
        return p, sf, (m-self.mu*p)/self.sd

    def evaluate(self, a, b):
        left, _, ml = self.stats(a)
        _, right, mr = self.stats(b)
        p = 1-left-right
        assert np.all(p>.4)
        return left, right, p, (mr-ml)/p

    def validate(self, ref):
        qs = np.array([.001,.01,.1,.5,.9,.99,.999])
        p,s,m = self.stats(self.q(qs))
        assert max(np.max(abs(qs-p)),np.max(abs(qs+s-1))) < 1.e-11
        # Integrate quantiles on interior intervals, independent of formulas for M.
        errs = []
        for i in range(3):
            j = len(qs)-1-i
            val, _ = quad_vec(self.q,qs[i],qs[j],epsabs=1.e-11,
                              points=[.1,1/13])
            errs.append(abs(val-(m[j]-m[i])))
        assert max(errs)<2.e-9, (self.key,errs)
        # Compare all three archived sets in the coordinates actually reported.
        left, right, mass, shift = self.evaluate(ref.lower.values, ref.upper.values)
        err = max(np.max(abs(mass-ref.content)),np.max(abs(shift-ref.mean_tilt)),
                  np.max(abs(left-ref.lower_probability)),np.max(abs(1-right-ref.upper_probability)))
        assert len(ref) == 3 and err<2.e-6, (self.key,err)
        return max(errs),err

    def samples(self, n):
        u = np.array([np.random.default_rng(np.random.SeedSequence(
            [*SEED, IDS.index(self.key)+1, n, i])).random(n) for i in range(REPS)])
        x = self.q(u).astype('<f8')
        assert np.isfinite(x).all() and np.all(np.diff(np.sort(x), axis=1)>0)
        return x


def design():
    assert set(IDS) == set(LAWS)|set(EXTRA) and len(IDS)==12
    assert LAWS['lognormal_hard']['logsd']==1.25
    base = pd.read_csv(ORIGINAL).rename(columns={
        'response_id':'law_id', 'successes':'attained', 'attempts':'samples'})
    final = pd.read_csv(COMBINED)
    primary = pd.read_csv(PRIMARY)
    fields = ['law_id','n','content','tolerance_confidence','method']
    assert len(base)==288 and len(final)==432 and len(primary)==324
    assert set(final.method)=={'ecm','gibbs','young_mathew','wilks'}
    assert (final.samples==1000).all() and (final.tolerance_confidence==.95).all()
    assert not final.duplicated(fields).any()
    assert final.groupby(fields[:-1]).size().eq(4).all()
    for tab in (base,pd.read_csv(ADDED),primary):
        both = tab.merge(final,on=fields,validate='one_to_one')
        assert len(both)==len(tab)
        for key in ['samples','returned','attained','mean_width']:
            assert np.allclose(both[key+'_x'],both[key+'_y'],rtol=1e-11,atol=1e-11)
    cells = final.loc[final.method=='ecm',fields[:-1]].sort_values(['n','content','law_id']).copy()
    cells['panel'] = np.where(cells.law_id.isin(LAWS),'original','added')
    kmap = {}
    for n,c,g in cells.iloc[:,1:4].drop_duplicates().itertuples(index=False,name=None):
        target = f'{c:.2f}'
        k = required(int(n),target,f'{g:.2f}')
        assert confidence(int(n),k-1,target)<Fraction(f'{g:.2f}')<=confidence(int(n),k,target)
        kmap[n,c] = k
    cells['k'] = [kmap[n,c] for n,c in zip(cells.n,cells.content)]
    cells['omit'] = cells.n-cells.k
    assert len(kmap)==9 and cells['omit'].eq(0).sum()==36 and cells['omit'].eq(2).sum()==24
    return cells.reset_index(drop=True)


def audit():
    archive = pd.read_csv(ORACLE)
    lines = []
    for i,key in enumerate(IDS,1):
        f = Law(key)
        quad, ref = f.validate(archive[archive.dgp_id==key])
        lines.append([i,key,f.family,f.mu,f.sd,quad,ref])
    return pd.DataFrame(lines,columns=['seed_id','law_id','family','raw_mean','raw_sd',
                                       'max_quadrature_error','max_reference_error'])


def provenance():
    paths = [BASE,SOURCE,EXT,ORIGINAL,ADDED,PRIMARY,COMBINED,ORACLE,
             ROOT/'application/scripts/69_validate_rqr_bayes_uq.R',
             ROOT/'application/scripts/lib/mti_skewness_distributions.R']
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


if __name__ == '__main__':
    print(design().groupby(['panel','n','content']).size())
    print(audit().to_string(index=False))
