"""Exploratory stream 416 only. Revert to common iff the floored budget equals zero."""
from main import *
import pandas as pd
from scipy.special import ndtr
from scipy.stats import beta

class Rare:
    sd=sqrt(1+.01*.99*12**2)
    mu=.12
    def sample(self,g,n):
        return g.normal(size=n)+12*(g.random(n)<.01)
    def cdf(self,x):
        return .99*ndtr(x)+.01*ndtr(x-12)
    def m(self,x):
        pdf=lambda z:np.exp(-.5*z**2)/sqrt(2*np.pi)
        return -.99*pdf(x)+.01*(12*ndtr(x-12)-pdf(x-12))

def experiment():
    rows=[]
    for h,(label,law) in enumerate({**DISTS,'rare':Rare()}.items(),1):
        for n in ([500,5000] if h<=2 else [500]):
            k=required(n,'.90')
            reps=2000 if n==500 else 1000
            amounts=[.05,.1,.2] if n==500 else [.1]
            results={eta:[] for eta in amounts}
            for i in range(reps):
                key=[31071963,416,h,n,i]
                g=np.random.default_rng(key)
                x=law.q(g.random(n)) if h<5 else law.sample(g,n)
                seed=int(np.random.default_rng(key+[1]).integers(1,2**62))
                s=Scan(x,k)
                for eta in amounts:
                    e=law.sd*eta
                    pilot=s.select(e)
                    phi=score(s,pilot)
                    v=float(np.std(phi))
                    t=max(T0,quantile(roots(phi,seed,399),PROB))
                    a=refit(s,e,v)
                    b=refit(s,e,v,t)
                    def ev(z):
                        i,j=z[0]
                        l,r=s.x[i],s.x[j]
                        p=law.cdf(r)-law.cdf(l)
                        return int(p>=C and abs((law.m(r)-law.m(l))/p-law.mu)<=e),(r-l)/law.sd
                    j,w=ev(a)
                    jb,wb=ev(b)
                    use=(b[1]==0)
                    js,ws=(j,w) if use else (jb,wb)
                    assert w<=ws<=wb
                    results[eta].append([j,w,jb,wb,js,ws,int(use and a[1]>0)])
            for eta,data in results.items():
                j,w,jb,wb,js,ws,switch=np.array(data).T
                def se(z): return z.std(ddof=1)/sqrt(len(z))
                hits=int(sum(js))
                rows.append(dict(law=label,n=n,eta=eta,reps=reps,common=j.mean(),boot=jb.mean(),
                    modified=js.mean(),lower=beta.ppf(.025,hits,reps-hits+1) if hits else 0.,
                    upper=beta.ppf(.975,hits+1,reps-hits) if hits<reps else 1.,
                    changed=int(sum(switch)),gain=int(sum(js>jb)),loss=int(sum(js<jb)),
                    dJ=(js-jb).mean(),seJ=se(js-jb),w_common=w.mean(),w_boot=wb.mean(),w_modified=ws.mean(),
                    dW=(ws-wb).mean(),seW=se(ws-wb),median=np.median(ws),p90=np.quantile(ws,.9),
                    p99=np.quantile(ws,.99)))
    table=pd.DataFrame(rows)
    print(table.round(5).to_string(index=False))
    table.to_csv(Path(__file__).with_suffix('.csv'),index=False,float_format='%.10g')
if __name__=='__main__': experiment()
