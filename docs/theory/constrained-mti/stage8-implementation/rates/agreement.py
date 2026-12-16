"""Separate descriptive check of the post hoc exact-agreement theorem."""
import argparse
import csv
import io
from math import erf, exp, pi, sqrt
import numpy as np
from rates import Blocks, LD, LAWS, HERE, analytic, draw, qprime

SIZES = [(2000,4000),(8000,2500),(32000,1500),(128000,1000)]


def normal_prediction(pop):
    b = pop['hi']
    bf = b/qprime("Normal",.95)
    variance = (1+.1/bf)**2*(.9-2*bf) + (1-.9/bf)**2*(.1+2*bf)
    scale = sqrt(variance)/(16*b)
    return erf(1/(sqrt(2)*scale))-scale*sqrt(2/pi)*(1-exp(-1/(2*scale*scale)))


def summarize(li,law,n,N):
    pop = analytic(law)
    L,U,w = [pop[k] for k in ('lo','hi','width')]
    cfg = [('G',.25,True,max(0,1+.25*(min(0,L)-max(0,U))/w)),
           ('M',.25,False,max(0,1-.25*abs(pop['mu']-L-U)/w))]
    if law=='Normal':
        cfg += [('root',sqrt(n)/8,False,normal_prediction(pop)),
                ('fast',n**.75/8,False,0.)]
    results = np.empty((N,len(cfg),3))
    phase,fluct = np.empty((2,N))
    margin = 1.
    k = n*9//10
    for i in range(N):
        x = draw([31071963,804,li,n,i],law,n)
        b = Blocks(x,k)
        l,u,kind = b.mode()
        assert kind=='bridge'
        j = int(np.searchsorted(x,float(l)))
        assert l==x[j] and u==x[j+k]
        z = (k*b.mu-b.mom[j])/(u-l)
        assert 0<z<1
        phase[i] = z
        fluct[i] = sqrt(n)*((b.mu-l-u)-(pop['mu']-L-U))
        for r,(arm,t,orig,limit) in enumerate(cfg):
            if orig:
                lower,upper = max(0,t*u/(u-l)), min(1,1+t*l/(u-l))
            else:
                delta = t*(b.mu-l-u)/(u-l)
                lower,upper = max(0,-delta),min(1,1-delta)
            margin = min(margin,abs(z-lower),abs(z-upper))
            a,c,_ = b.mode(t,0.,orig)
            match = l==a and u==c
            assert match == (lower<z<upper)
            results[i,r] = (match,max(0.,upper-lower),sqrt(n)*max(abs(l-a),abs(u-c)))
    assert margin>1e-10
    def ks(v):
        d = np.arange(1,len(v)+1)/len(v)-np.sort(v)
        return max(d.max(),1/len(v)-d.min())
    quartile = max(ks(phase[idx]) for idx in np.array_split(np.argsort(fluct),4))
    for r,(arm,t,orig,limit) in enumerate(cfg):
        match,length,change = results[:,r,:].T
        yield dict(law=law,n=n,N=N,arm=arm,t=t,match_mean=match.mean(),
                   match_se=match.std(ddof=1)/sqrt(N),limit=limit,
                   mean_length=length.mean(),difference_mean=(match-length).mean(),
                   difference_se=(match-length).std(ddof=1)/sqrt(N),
                   shift_q90=np.quantile(change,.9),phase_mean=phase.mean(),
                   phase_ks=ks(phase),max_quartile_ks=quartile,
                   phase_H_corr=np.corrcoef(phase,fluct)[0,1],min_margin=margin)


def run():
    buf = io.StringIO()
    writer = None
    for li,law in enumerate(LAWS,11):
        for n,N in SIZES:
            for row in summarize(li,law,n,N):
                if writer is None:
                    writer = csv.DictWriter(buf,list(row),lineterminator='\n')
                    writer.writeheader()
                writer.writerow({k:format(v,'.11g') if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
            print(law,n,flush=True)
    return buf.getvalue()


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    report = run()
    file = HERE/'agreement.csv'
    if args.verify:
        assert file.read_text()==report
    else:
        file.write_text(report)
