"""Exploratory checks of fixed-budget limits. PCG64 stream 906. No adaptive policy."""
import argparse
import csv
import io
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR.parents[1]/'stage7-implementation/theory'))
from scales import quant, qprime, moments

KNOTS = [0., .1, .24, .9, 1.]
HEIGHTS = [0., .04, .9, .933, 1.033]
LD = np.longdouble
CASES = [('EXP',.04), ('reverse',.01), ('LN',.1), ('Matched',.2)]
SIZES = [(500,4000),(5000,2000),(50000,1000)]
H,T=.625,.25

def Q(law,u):
    if law=='reverse': return np.interp(u,KNOTS,HEIGHTS)
    return quant(law,u)

def edge(law,d):
    if law=='reverse':
        mu = np.trapezoid(HEIGHTS,KNOTS)
        shift = lambda p: quad(lambda y: Q(law,y),p,p+.9,points=KNOTS)[0]/.9-mu
        derivative=lambda p:.4 if 0<p<.1 else 1. if .9<p<1 else None
    else:
        from scales import LAWS
        z=LAWS[law]
        mu = moments(law)[0]
        shift = lambda p: (z.m(z.q(p+.9))-z.m(z.q(p)))/.9-mu
        derivative=lambda p:qprime(law,p)
    p=brentq(lambda p: shift(p)-d,1e-12,.1-1e-12,xtol=1e-15)
    lo,hi=Q(law,p),Q(law,p+.9)
    return lo+hi-2*mu,hi-lo,derivative(p),derivative(p+.9)

def limit(law,b,clip):
    s,w,l,u=edge(law,-b)
    assert l<u
    if not b:
        a=H*abs(s)/w
        assert 0<=a<H
        left= l if s>0 else u
        # Simple widths for the current bridge vs next k-block.
        loss= a*(l+u)-max(0,2*a-1)*l*u/(l+u)
        gap= 2*a*left-max(0,2*a-1)*l*u/(l+u)
        return {
            'TE':(max(0,1-2*a),-loss),
            'TC':(max(0,1-2*a),-gap),
            'FT':(1.,0.),
            'CE':(1-a,gap-loss),
        }
    other=edge(law,b)[0]
    c=T*b+H*s
    alpha={'E':0,'C':c,'T':max(c,T*b-H*other),'F':T*b+H*abs(s)}
    if clip:
        for label in 'TF': alpha[label]=min(0,alpha[label])
    def lawlimit(pair):
        a,z=pair
        delta=(alpha[a]-alpha[z])/w
        assert abs(delta)<=1
        return 1-(1-l/u)*abs(delta),(l-u)*delta
    return {p:lawlimit(p) for p in ['TE','TC','FT','CE']}

class Sample:
    """One sorted sample. Use sums multiplied by n to retain exact knot labels."""
    def __init__(self,x):
        n=len(x)
        k=n*9//10
        self.k,self.n=k,n
        p=np.r_[LD(0),np.cumsum(x,dtype=LD)]
        self.sum=p[-1]
        self.x=x
        self.l=x[:n-k+1]
        self.u=x[k-1:]
        self.w=self.u-self.l
        self.q=n*(p[k:]-p[:-k])-k*self.sum
        self.h=H*(n*(self.l+self.u)-2*self.sum)
        self.h2=H*(n*(self.l[:-1]+self.u[1:])-2*self.sum)
        self.v=self.q+self.h
        self.vl=self.q[:-1]+self.h2
        self.vr=self.q[1:]+self.h2
        assert self.q[0]<0<self.q[-1] and np.all(self.q[1:]>self.q[:-1])
        self.j=np.searchsorted(self.q,LD(0))-1
        self.phase=(0-self.q[self.j])/(self.q[self.j+1]-self.q[self.j])
    def plain(self,bound):
        i=np.searchsorted(self.q,-bound,side='left')
        j=np.searchsorted(self.q,bound,side='right')
        if j==i:
            i=self.j
            return self.l[i],self.u[i+1]
        assert i<j
        i+=self.w[i:j].argmin()
        return self.l[i],self.u[i]
    def cut(self,level):
        # Return the signed displacement numerator and the shortest roots at that level.
        i=np.searchsorted(self.vl,level)
        if i and level<self.vr[i-1]:
            return level-self.h2[i-1],(self.l[i-1],self.u[i]),False
        inc=(level-self.v[i])/(H*self.n)
        return self.q[i],(self.l[i]+min(0,inc),self.u[i]+max(0,inc)),True
    def compare(self,b,e):
        n,k=self.n,self.k
        E=self.plain(LD(b)*n*k)
        level=LD(b)*n*(k+T)
        low,A,kl=self.cut(-level)
        high,B,kh=self.cut(level)
        candidates=[A,B]
        i=np.searchsorted(self.v,-level)
        j=np.searchsorted(self.v,level,side='right')
        if j>i:
            i+=self.w[i:j].argmin()
            candidates.append((self.l[i],self.u[i]))
        C=min(candidates,key=lambda pair:(pair[1]-pair[0],pair[0]))
        R=max(-low,high)
        R1=level+H*abs(n*(E[0]+E[1])-2*self.sum)
        assert R1+1e-8>=R
        P=self.plain(min(LD(e)*n*k,R))
        F=self.plain(min(LD(e)*n*k,R1))
        labels={'E':E,'T':P,'C':C,'F':F}
        stats=[]
        for one,two in ('TE','TC','FT','CE'):
            a,z=labels[one],labels[two]
            stats.extend((int(a==z),n*((a[1]-a[0])-(z[1]-z[0]))))
        clipped=R>LD(e)*n*k
        if not clipped: assert stats[3]<1e-7
        assert stats[5]<1e-7
        return [*stats,self.phase,kl or kh,clipped]

def run():
    buf=io.StringIO()
    out=csv.writer(buf,lineterminator='\n')
    out.writerow(['law','n','N','b','e','pair','match','se_match','limit','scaled_width','se_width','limit_mean','cut_knot','clipped','phase_cdf'])
    for li,(law,level) in enumerate(CASES,1):
        tests=[(0.,level),(level,level),(level,2*level)]
        for n,N in SIZES:
            rng=np.random.Generator(np.random.PCG64([31071963,906,li,n]))
            stats=[]
            for _ in range(N):
                sample=Sample(np.sort(Q(law,rng.random(n))).astype(LD))
                stats.append([sample.compare(b,e) for b,e in tests])
            for i,(b,e) in enumerate(tests):
                z=np.array(stats,dtype=float)[:,i,:]
                u=np.sort(z[:,-3])
                ks=max(max(u-np.arange(N)/N),max(np.arange(1,N+1)/N-u))
                for j,(label,(p,w)) in enumerate(limit(law,b,b==e).items()):
                    x,y=z[:,2*j],z[:,2*j+1]
                    vals=[x.mean(),x.std(ddof=1)/np.sqrt(N),p,y.mean(),y.std(ddof=1)/np.sqrt(N),w,z[:,-2].mean(),z[:,-1].mean(),ks]
                    out.writerow([law,n,N,b,e,label]+[format(v,'.10g') for v in vals])
            print(law,n,N,flush=True)
    return buf.getvalue()

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--write',action='store_true')
    opt=a.parse_args()
    result=run()
    path=DIR/'phase.csv'
    if opt.write:path.write_text(result)
    else:assert path.read_text()==result
