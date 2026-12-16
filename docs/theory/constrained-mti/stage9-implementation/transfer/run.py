"""Held-out study. Use only the frozen Stage 8 C policy. No retraining."""
import sys, json, csv, time, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr,ndtri,owens_t,gammainc,gammaincinv,gamma,xlogy

HERE=Path(__file__).resolve().parent
S=HERE.parents[1]
sys.path.insert(0,str(S/'stage7-implementation/study'))
import core
import transfer_laws as laws
sys.path.insert(0,str(S/'stage6-implementation/study'))
import menu6
sys.path.insert(0,str(HERE.parent/'study'))
import engine9 as en

LAWS=['Matched','LN','EXP','normal','stretch','gamma25']
K={500:467,5000:4555}
SIZE={500:20000,5000:10000}
SHORT={500:2000,5000:600}
BATCH=200
SHAPE=2.5
ARMS=('E','T','T1','C','C0')
POLICIES=('zero','plugin','two')
TRANSFORMS=[(1.,-5.),(1.,-1.),(1.,1.),(1.,5.),(-1.,0.),(2.,0.)]
JOBS=len(LAWS)*len(K)*len(ARMS)*(len(POLICIES)*2+1)
TAU=np.log(2*JOBS/.05)
a=json.loads((S/'stage6-implementation/study/screen.json').read_text())['a']
tree=json.loads((S/'stage6-implementation/study/locked.json').read_text())['rate']
locked={}
for row in csv.DictReader((S/'stage8-implementation/study/shared_lock.csv').read_text().splitlines()):
    if row['rule']=='C':
        locked.setdefault(row['leaf'],[]).append((row['label'],float(row['prob'])))
assert all(len(u)<=2 and abs(sum(p for _,p in u)-1)<1.e-14 for u in locked.values())

def sd(key):
    return np.sqrt(SHAPE) if key=='gamma25' else laws.moments(key)[1]

def population(key,y):
    if key=='gamma25':
        z=np.maximum(0,y)
        p=gammainc(SHAPE,z)
        return p,SHAPE*(gammainc(SHAPE+1,z)-p)
    if key=='normal':return laws.score(key,y)
    cap=np.exp(3.5*laws.BASE['Matched'].h) if key=='Matched' else np.inf
    p,m=laws.score(key,np.clip(y,1.e-200,cap))
    return np.where(y<=0,0.,np.where(y>=cap,1.,p)),np.where((y<=0)|(y>=cap),0.,m)

def check_integrals():
    for key in LAWS:
        g=[-8.,-.5,0.,.1,1.,5.,20.,100.,1000.]
        if key=='gamma25':
            mu=SHAPE
            def density(x):return 0. if x<=0 else x**(SHAPE-1)*np.exp(-x)/gamma(SHAPE)
        else:
            mu=laws.moments(key)[0]
            if key=='EXP':
                def density(x):return 0. if x<0 else np.exp(-x)
            elif key=='normal':density=laws.pdf
            else:
                model=laws.BASE['LN' if key=='stretch' else key]
                if key=='stretch':g.append(laws.Q)
                if key=='Matched':g.append(np.exp(3.5*model.h))
                def density(x):
                    if x<=0:return 0.
                    stretched=key=='stretch' and x>laws.Q
                    y=laws.Q+(x-laws.Q)/3 if stretched else x
                    z=np.log(y)/model.h
                    return 0. if z>=model.t else laws.pdf(z)/(model.h*y*ndtr(model.t)*(3 if stretched else 1))
        g=sorted(g)
        for j,v in enumerate(population(key,np.array(g))):
            for l,h,target in zip(g,g[1:],np.diff(v)):
                value=quad(lambda y:density(y)*(y-mu)**j,l,h,epsabs=1.e-11,epsrel=1.e-11)[0]
                assert abs(value-target)<1.e-9,(key,j,l,h,value,target)
    assert all(core.required(n,'.90')==k for n,k in K.items())

def sample(stream,key,n,i):
    seed=[31071963,stream,LAWS.index(key),n,i]
    u=np.random.default_rng(seed).random((BATCH,n))
    assert u.min()>0.
    u.sort(axis=1)
    if key=='gamma25':x=gammaincinv(SHAPE,u)
    elif key=='normal':x=ndtri(u)
    elif key=='stretch':
        z=laws.BASE['LN'].q(u)
        x=z+2*np.maximum(z-laws.Q,0)
    else:x=laws.BASE[key].q(u)
    assert np.all(x[:,1:]>x[:,:-1]) and np.isfinite(x).all()
    # Include sample extremes and both ends of the scanned region in a PIT check.
    cols=[0,n-K[n],K[n]-1,n-1]
    assert np.max(abs(population(key,x[:,cols])[0]-u[:,cols]))<2.e-12
    return x,np.random.default_rng(seed+[1]).integers(1,2**62,BATCH)

def allowances(x,k,e):
    r,n=x.shape
    raw=en.solve(x,k,np.full((r,1),e),e)['E'][:,0,:]
    mask=(x>=raw[:,0,None])&(x<=raw[:,1,None])
    z=x-x.mean(axis=1,keepdims=True)
    m=mask.sum(axis=1,keepdims=True)
    assert m.min()>=k and m.max()<=k+1
    sh=(z*mask).sum(axis=1,keepdims=True)/m
    v=(mask*(z-sh)*n/m-z).std(axis=1)
    assert v.min()>0
    rho=np.minimum(1-1/n,3*abs(sh[:,0])/v)
    den=np.sqrt(1-rho*rho)
    lo=np.full(r,.25); hi=np.full(r,4.)
    Z=core.Z
    for _ in range(44):
        w=(lo+hi)*.5
        lower=(ndtr(Z)+ndtr(w))/2-owens_t(Z,(w/Z-rho)/den)-owens_t(w,(Z/w-rho)/den)<.95
        lo=np.where(lower,w,lo);hi=np.where(lower,hi,w)
    plug=np.maximum(0,e-v*np.minimum(core.T0,hi)/np.sqrt(n))
    h=e*np.sqrt(n)/v
    lo.fill(0.)
    hi=np.minimum(h,core.R0+1.e-10)
    for _ in range(44):
        w=(lo+hi)*.5
        lower=ndtr(w)+ndtr(2*h-w)-1<core.P0
        lo=np.where(lower,w,lo);hi=np.where(lower,hi,w)
    two=np.where(h<=core.R0,0,np.maximum(0,e-v*hi/np.sqrt(n)))
    return np.column_stack((np.zeros(r),plug,two))

def frozen(x,k,e,seeds):
    b=np.zeros((len(x),2));p=np.zeros_like(b)
    for i,(z,seed) in enumerate(zip(x,seeds)):
        _,actions,f,_=menu6.make(core.Scan(z,k),e,int(seed),a)
        code=menu6.code(tree,f)
        leaf=next(l for l in locked if code.startswith(l))
        for j,(label,prob) in enumerate(locked[leaf]):
            b[i,j]=actions[label];p[i,j]=prob
    return b,p

def outcomes(key,y,e):
    sc=sd(key)
    p,m=population(key,y)
    mass=p[...,1]-p[...,0]
    assert mass.min()>0 and np.isfinite(m).all()
    d=(m[...,1]-m[...,0])/mass
    width=(y[...,1]-y[...,0])/sc
    assert np.isfinite(d).all() and width.min()>0
    fail=mass<.90
    low=d< -e
    high=d>e
    ok=~(fail|low|high)
    sure=(mass>=.90+1.e-11)&(np.abs(d)<=e-1.e-11*sc)
    possible=(mass>=.90-1.e-11)&(np.abs(d)<=e+1.e-11*sc)
    return np.stack([ok,sure,possible,width,fail,low,high,fail&(low|high),d/sc,np.abs(d)/sc],axis=-1)

def transform(key,x,e,k,b,out):
    rows=[]
    scale=sd(key)
    # Audit three standalone allowances and both C policy actions. Hold assignment fixed.
    for r,h in TRANSFORMS:
        x1=r*x+h*scale
        if r<0:x1=np.ascontiguousarray(x1[:,::-1])
        assert (x1[:,1:]>x1[:,:-1]).all()
        b1=allowances(x1,k,e*abs(r))
        assert np.max(abs(b1-b[:,:3]*abs(r)))<1.e-9*scale
        B=np.column_stack((b1,b[:,3:]*abs(r)))
        g=en.solve(x1,k,B,e*abs(r))
        g['external']=en.solve(x1,k,B,e*abs(r),center=h*scale)['C0']
        for name in (*ARMS,'external'):
            mapped=np.sort((g[name]-h*scale)/r,axis=-1)
            target=out['C0' if name=='external' else name]
            error=np.max(abs(mapped-target),axis=2)/scale
            if name!='C0' or h==0:
                assert error.max()<1.e-8,(key,len(x1[0]),r,h,name,error.max())
            difference=np.diff(mapped-target,axis=-1)[...,0]/scale
            rows.append(dict(law=key,n=x.shape[1],multiplier=r,origin=h,arm=name,
                        samples=len(x),max_sd=error.max(),changed=(error>1.e-8).mean(),
                        avg_shift_sd=difference.mean(),avg_abs_sd=np.abs(difference).mean()))
    return rows

def task(args):
    stream,key,n,i=args
    x,seeds=sample(*args)
    k=K[n]
    panels={}
    trans=[]
    for target in (.05,.10):
        e=target*sd(key)
        b=allowances(x,k,e)
        if i==0:
            for z,y in zip(x[:5],b[:5]):
                q=core.budgets(core.Scan(z,k),e)
                assert np.max(abs(y-[q[j] for j in POLICIES]))<sd(key)*1.e-10
        frozen_subset=target==.10 and i<SHORT[n]
        if frozen_subset:
            b2,p=frozen(x,k,e,seeds)
            b=np.column_stack((b,b2))
        out=en.solve(x,k,b,e)
        if target==.10 and i==0:trans=transform(key,x,e,k,b,out)
        for name in ARMS:
            values=outcomes(key,out[name],e)
            for j,policy in enumerate(POLICIES):
                panels[target,policy,name]=values[:,j]
            if frozen_subset:
                panels[target,'frozenC',name]=np.sum(values[:,3:]*p[:,:,None],axis=1)
    return hashlib.sha256(x.tobytes()).hexdigest(),panels,trans

def bound(z,n,side):
    # Invert KL Chernoff for [0,1] observations including randomized fits.
    if side>0:return 1-bound(1-z,n,-1)
    if z<=0:return 0.
    if z>=1:return np.exp(-TAU/n)
    g=lambda p:xlogy(z,z/p)+xlogy(1-z,(1-z)/(1-p))-TAU/n
    return brentq(g,1.e-16,z)

def evaluate(mode,path,jobs):
    check_integrals()
    stream={'pilot':905,'evaluate':904}[mode]
    keys=[];rows=[];shift=[]
    start=time.perf_counter()
    with ProcessPoolExecutor(jobs) as pool:
        for n in K:
            for key in LAWS:
                N=SIZE[n] if stream==904 else BATCH
                work=[(stream,key,n,i) for i in range(0,N,BATCH)]
                H,P,Z=zip(*list(pool.map(task,work)))
                assert len(set(H))==len(H)
                shift.extend(Z[0])
                digest=hashlib.sha256()
                for item in P[0]:
                    level,policy,method=item
                    out=np.concatenate([g[item] for g in P if item in g])
                    digest.update(out.tobytes())
                    R=len(out)
                    if stream==904:assert R==(SHORT[n] if policy=='frozenC' else N)
                    emp=np.concatenate([g[level,policy,'E'] for g in P if item in g])
                    v,sure,poss,w,m,lo,hi,over,d,ab=out.mean(axis=0)
                    assert abs(v+m+lo+hi-over-1)<1.e-10
                    delta=out-emp
                    ds=delta.std(axis=0,ddof=1)/np.sqrt(R)
                    lower=bound(sure,R,-1)
                    upper=bound(poss,R,1)
                    rows.append(dict(law=key,n=n,k=K[n],ratio=level,budget=policy,arm=method,N=R,
                        joint=v,lower=lower,upper=upper,gate='pass' if lower>=.95 else ('fail' if upper<.95 else 'open'),
                        ambiguous=np.count_nonzero(out[:,2]!=out[:,1]),width=w,w95=np.quantile(out[:,3],.95),
                        w99=np.quantile(out[:,3],.99),max_width=out[:,3].max(),mass_fail=m,low=lo,high=hi,both=over,
                        d=d,abs_d=ab,jdiff=delta[:,0].mean(),jse=ds[0],wdiff=delta[:,3].mean(),wse=ds[3]))
                keys.append(dict(law=key,index=LAWS.index(key),n=n,N=N,stream=stream,
                    inputs=hashlib.sha256(''.join(H).encode()).hexdigest(),outputs=digest.hexdigest()))
                print(stream,key,n,N,round(time.perf_counter()-start,2),flush=True)
    assert len(rows)==JOBS
    tab=pd.DataFrame(rows)
    print('Ambiguities',tab.ambiguous.sum())
    for label,t in [('standalone',tab.query('budget!="frozenC"')),('frozen',tab.query('budget=="frozenC"')),
                    ('transforms',pd.DataFrame(shift)),('keys',pd.DataFrame(keys))]:
        t.to_csv(path/(label+'.csv'),index=False,float_format='%.10g')

if __name__=='__main__':
    assert __debug__
    evaluate(sys.argv[1],Path(sys.argv[2]),int(sys.argv[3]))
