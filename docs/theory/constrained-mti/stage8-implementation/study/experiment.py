"""Paired global modes. Build fit.cpp first. Computational inputs exclude the population."""
import ctypes as ct, os, csv, time, sys, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.special import owens_t
from scipy.stats import beta
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'stage7-implementation/study'))
from core import Scan,budgets,ndtr,ndtri,T0,score,Z,required
from transfer_laws import BASE
scales=pd.read_csv(D.parents[1]/'stage7-implementation/theory/scales.csv',float_precision='round_trip').set_index('law')
J=32
N=int(np.ceil(np.log(2*J/.025)/(2*.003**2)))
laws=['Matched','LN','EXP','Normal']
arms={'E':(0,0,0,0),'G':(.25,.25,.25,0),'M':(0,.25,.25,0),'C':(0,.25,.625,0),
      'minus':(0,.25,.25,-.25),'plus':(0,.25,.25,.25),'weak':(0,1/64,1/64,0)}
K={500:467,5000:4555}
lib=ct.CDLL(os.environ['MTI8_LIB'])
arr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
lib.solve.argtypes=[ct.c_int]*3+[arr]*2+[ct.c_double]*4+[arr]
lib.solve.restype=ct.c_int
lib.reachable.argtypes=[ct.c_int]*3+[arr,ct.c_double,arr,arr]
lib.reachable.restype=None
def fit(x,k,b,name):
    R,n=x.shape
    b=np.ascontiguousarray(np.broadcast_to(b,(R,)),dtype=float)
    assert 0<k<n and (b>=0).all() and np.isfinite(b).all()
    out=np.empty((R,4))
    error=lib.solve(R,n,k,x,b,*arms[name],out)
    if error: raise RuntimeError((error,name,k))
    assert np.isfinite(out).all() and (out[:,0]<out[:,1]).all()
    return out
def plugin(x,k,e):
    R,n=x.shape
    raw=fit(x,k,e,'E')
    mask=(x>=raw[:,0,None])&(x<=raw[:,1,None])
    z=x-x.mean(axis=1,keepdims=True)
    m=raw[:,3,None]
    d=(mask*z).sum(axis=1,keepdims=True)/m
    v=(mask*(z-d)*(n/m)-z).std(axis=1)
    assert (v>0).all()
    rho=np.minimum(1-1/n,3*abs(d[:,0])/v)
    s=np.sqrt(1-rho*rho)
    a=np.full(R,.25)
    f=np.full(R,4.)
    for _ in range(45):
        t=(a+f)*.5
        low=((ndtr(Z)+ndtr(t))/2-owens_t(Z,(t/Z-rho)/s)-owens_t(t,(Z/t-rho)/s)<.95)
        a=np.where(low,t,a)
        f=np.where(low,f,t)
    return np.maximum(0.,e-np.minimum(T0,f)*v/np.sqrt(n))
def truth(law,y):
    # Knot extensions can be outside population support.
    if law=='Normal': return score('normal',y)
    z=BASE[law]
    p,m=score(law,np.clip(y,1e-200,np.exp(z.h*z.t) if z.h else np.inf))
    return np.where(y>0,p,0.),np.where(y>0,m,0.)
def draw(stream,j,n,i,size):
    g=np.random.default_rng([31071963,stream,j,n,i])
    u=g.random((size,n))
    assert u.min()>0.
    x=ndtri(u) if j==3 else BASE[laws[j]].q(u)
    x.sort(axis=1)
    assert np.all(x[:,1:]>x[:,:-1])
    return x
def epsilons(law,n):
    s=scales.loc[law]
    return {'sd05':.05*s.sd,'sd10':.10*s.sd,'local':2.00106*s.v/np.sqrt(n)}
def block(args):
    stream,j,n,i,size=args
    law=laws[j]
    x=draw(stream,j,n,i,size)
    k=K[n]
    h=hashlib.sha256(x.tobytes()).hexdigest()
    data={}
    for case,e in epsilons(law,n).items():
        b=plugin(x,k,e)
        for policy,bud in [('zero',np.zeros(size)),('plugin',b)]:
            for name in arms:
                if name not in ('E','M','G','C') and (n!=500 or i>=20000): continue
                o=fit(x,k,bud,name) if policy!='zero' or case=='sd05' else np.ascontiguousarray(data['sd05','zero',name][:,:4])
                on=np.empty(size)
                lib.reachable(size,n,k,x,e,o,on)
                assert name!='E' or on.all()
                data[case,policy,name]=np.column_stack((o,bud,on))
        if i==0:
            for row in range(min(4,size)):
                s=Scan(x[row],k)
                assert abs(budgets(s,e)['plugin']-b[row])<1.e-11
                for policy,q in [('plugin',b[row]),('zero',0.)]:
                    target=x[row,list(s.select(q))]
                    assert np.array_equal(target,data[case if q or policy=='plugin' else 'sd05',policy,'E'][row,:2])
    return h,data
def cp(y,n,alpha):
    return np.array([beta.ppf(alpha/2,y,n-y+1) if y else 0.,
                     beta.ppf(1-alpha/2,y+1,n-y) if y<n else 1.])
def save(rows,path): pd.DataFrame(rows).to_csv(path,index=False,float_format='%.13g')
def go(stream,dest,jobs):
    assert __debug__ and all(k==required(n,'.90') for n,k in K.items())
    rows=[];keys=[];diffs=[]
    start=time.perf_counter()
    with ProcessPoolExecutor(jobs) as pool:
        for n in K:
            for j,law in enumerate(laws):
                main=n==500 and j<2
                R=(N if main else 20000) if stream==802 else 1000
                size=1000 if n==500 else 200
                rec=list(pool.map(block,[(stream,j,n,i,min(size,R-i)) for i in range(0,R,size)]))
                hs=[z for z,d in rec]
                assert len(set(hs))==len(hs)
                digest=hashlib.sha256()
                meta=dict(law=law,n=n,k=K[n])
                sd=scales.loc[law,'sd']
                for case,e in epsilons(law,n).items():
                    for policy in ['zero','plugin']:
                        for name in arms:
                            key=(case,policy,name)
                            if key not in rec[0][1]: continue
                            y=np.concatenate([d[key] for _,d in rec if key in d])
                            r=len(y)
                            digest.update(y.tobytes())
                            L,U,d,c,b,on=y.T
                            p,m=truth(law,y[:,:2])
                            mass=p[:,1]-p[:,0]
                            disp=(m[:,1]-m[:,0])/mass
                            assert np.isfinite(disp).all() and (mass>0).all()
                            fail=mass<.90
                            below=disp< -e
                            above=disp>e
                            ok=~(fail|below|above)
                            amb=(abs(mass-.90)<=1.e-11)|(abs(abs(disp)-e)<=sd*1.e-11)
                            w=(U-L)/sd
                            xtra=name not in ('E','G','M','C')
                            primary=main and case!='local' and not xtra
                            tag=dict(**meta,setting=case,e=e,policy=policy,arm=name,R=r,primary=int(primary))
                            if name=='E':
                                ref=y; success=ok; width=w
                                assert np.all(abs(d)<=b+1.e-11*sd)
                            de=abs(y[:,:2]-ref[:r,:2])/sd
                            lo,hi=cp(ok.sum(),r,.025/J) if primary else (None,None)
                            assert not primary or not amb.any()
                            dw=w-width[:r]
                            rows.append(dict(**tag,joint=ok.mean(),lower=lo,upper=hi,ambiguous=amb.sum(),
                              content_fail=fail.mean(),below=below.mean(),above=above.mean(),both=(fail&(above|below)).mean(),
                              d_signed=disp.mean()/sd,d_abs=abs(disp).mean()/sd,extra=(c-K[n]).mean(),
                              outside=(abs(d)>b+sd*1.e-11).mean(),off_path=1-on.mean(),clip=(b==0).mean(),fallback=0,
                              width=w.mean(),w95=np.quantile(w,.95),w99=np.quantile(w,.99),wmax=w.max(),
                              change=dw.mean(),change_se=dw.std(ddof=1)/np.sqrt(r),match=(de.max(axis=1)==0).mean(),
                              lower_mae=de[:,0].mean(),upper_mae=de[:,1].mean(),max_error=de.max()))
                            if name!='E':
                                plus=(ok&~success[:r]).sum()
                                minus=(~ok&success[:r]).sum()
                                low=high=None
                                if primary:
                                    a=cp(plus,r,.025/48);f=cp(minus,r,.025/48)
                                    low,high=a-f[::-1]
                                diffs.append(dict(**tag,win=plus,loss=minus,delta=(plus-minus)/r,lower=low,upper=high))
                keys.append(dict(**meta,stream=stream,index=j,R=R,batch=size,
                    inputs=hashlib.sha256(''.join(hs).encode()).hexdigest(),outputs=digest.hexdigest()))
                print(law,n,R,round(time.perf_counter()-start,2),flush=True)
                del rec
    assert sum(t['primary'] for t in rows)==J and sum(t['primary'] for t in diffs)==24
    for data,label in [(rows,'results'),(diffs,'contrasts'),(keys,'keys')]:
        save(data,dest/(label+'.csv'))
if __name__=='__main__':
    go({'pilot':801,'evaluate':802}[sys.argv[1]],Path(sys.argv[2]),int(sys.argv[3]))
