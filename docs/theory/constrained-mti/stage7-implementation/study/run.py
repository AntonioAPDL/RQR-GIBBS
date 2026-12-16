"""Stream 701 for pilot timing and 702 for the locked evaluation. No pilot reuse."""
from core import *
from transfer_laws import BASE,Q,X
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import beta
import csv,sys,time
import pandas as pd
SCALES={row['law']:{k:float(t) for k,t in row.items() if t and k!='law'}
        for row in csv.DictReader((HERE.parent/'theory/scales.csv').read_text().splitlines())}
DESIGNS=[('Matched',500,50000),('LN',500,50000),('stretch',500,50000),
         ('EXP',500,50000),('Normal',500,20000),
         ('EXP',5000,15000),('Matched',5000,15000),('Normal',5000,15000)]
KS={500:467,5000:4555}
RATIOS=[1.5,RO,1.85,R0,2.5]
POLICIES=['zero','two','plugin']
def target(law,n):
    d=SCALES[law]
    a={'r'+str(i+1):r*d['v']/sqrt(n) for i,r in enumerate(RATIOS)}
    if n==500:
        if law in ('LN','Matched'): a.update(sd05=.05*d['sd'],sd10=.10*d['sd'])
        if law=='stretch': a['abs050']=.50
    return a
JOBS=sum(len(target(l,n)) for l,n,_ in DESIGNS)
def trial(key,n,u):
    if key=='normal': return ndtri(u)
    if key=='stretch':
        x=X.q(u)
        return x+2*np.maximum(0,x-Q)
    return BASE[key].q(u)
def simulate(stream,j,i,reflect=False):
    law,n,N=DESIGNS[j]
    key='normal' if law=='Normal' else law
    u=np.random.default_rng([31071963,stream,j+1,n,i]).random(n)
    assert 0<u.min()<=u.max()<1
    x=trial(key,n,u)
    if reflect: x=-x
    s=Scan(x,KS[n])
    path=profile(s)
    ends=np.array([ij for _,ij in path],dtype=int)
    y=s.x[ends]
    F,M=score(key,-y if reflect else y)
    if reflect: F=1.-F
    p=F[:,1]-F[:,0]
    d=(M[:,1]-M[:,0])/p
    d0=SCALES[law]
    sd,v=d0['sd'],d0['v']
    assert np.all(np.isfinite(d)) and min(p)>0
    # Cross-check integral transform, retaining dependence on the exact fitted hull.
    assert np.max(abs(np.sort(1-u if reflect else u)[ends] - F))<1e-12
    a=np.array([float(t) for t,_ in path])
    # Candidate lower and upper scores bracketing a conservative numerical buffer.
    def B(da,dp):
        return np.min(np.where(p+dp>=.9,np.maximum(a+da*sd,abs(d)+da*sd),np.inf))
    w=1.e-11
    b=B(0.,0.)
    bl=max(0.,B(-w,w))
    bu=B(w,-w)
    assert bl<=b<=bu
    if i<10 or stream!=702: assert b==float(critical(path,p,d))
    ids={ij:t for t,(_,ij) in enumerate(path)}
    assert len(ids)==len(path)
    # The following diagnostics use the true MPI solely to study approximation error.
    xx=-s.x if reflect else s.x
    inside=(xx>=d0['lo']) & (xx<=d0['hi'])
    xp=(inside.sum()-.9*n)/(.3*sqrt(n))
    zp=((inside/.9-1)*(xx-d0['mu'])).sum()/(v*sqrt(n))
    result=[]
    for label,e in target(law,n).items():
        allowed=a<=e
        if np.any(abs(a-e)<=w*sd):
            allowed=np.array([t<=e for t,_ in path])
        C=np.any(allowed & (p>=.9) & (abs(d)<=e))
        assert (bl<=e or not C) and (bu>e or C)
        if bl>e or bu<=e: assert C==(b<=e)
        # Independently reconstruct by all eligible blocks for a subsample.
        if i<3:
            kept={s.select(0.)}
            for u0 in sorted(set(map(abs,s.res))):
                if Fraction(u0,s.n*s.k*s.den)>e: break
                t=min((s.widths[h],h) for h,r in enumerate(s.res) if abs(r)<=u0)[1]
                kept.add((t,t+s.k-1))
            assert kept=={pair for t,pair in path if t<=e}
        stats=[]
        for name,q in budgets(s,e).items():
            h=ids[s.select(q)]
            assert 0<=q<=e and allowed[h]
            mass=p[h]>=.9
            below=d[h]<-e
            above=d[h]>e
            J=mass and not (below or above)
            assert not J or C
            sure=(p[h]>=.9+w) and (abs(d[h])<=e-w*sd)
            possible=(p[h]>=.9-w) and (abs(d[h])<=e+w*sd)
            stats.append([J,sure,possible,not mass,below,above,(not mass) and (above or below),
                          q==0,(y[h,1]-y[h,0])/sd,(not J) and C])
        r=e*sqrt(n)/v
        j0=xp<=Z and abs(zp)<=r
        jc=xp<=Z and -r<=-zp<=2*r
        result.append(([C,bu<=e,bl<=e,j0,jc,stats[0][0]!=j0,C!=jc],stats))
    return sha256(s.x.tobytes()).hexdigest(),[b,bl,bu,len(path),int((xx>d0["hi"]).sum())],result
def block(task):
    stream,j,start=task
    out=[]
    for i in range(start,start+100):
        try:
            rec=simulate(stream,j,i)
            if DESIGNS[j][0]=='EXP' and i<(100 if stream==702 else 10):
                other=simulate(stream,j,i,True)
                assert np.allclose(rec[1],other[1],rtol=0.,atol=2e-13)
                for (a,s),(a1,s1) in zip(rec[2],other[2]):
                    assert a==a1
                    assert np.allclose(s,np.array(s1)[:,[0,1,2,3,5,4,6,7,8,9]])
            out.append(rec)
        except Exception as exc: raise RuntimeError('failed key '+str((stream,j,i))) from exc
    h,q,x=zip(*out)
    return h,np.array(q),np.array([[a for a,s in row] for row in x],float),np.array([[s for a,s in row] for row in x],float)
def cp(lo,hi,n):
    alpha=.015/(8*JOBS)
    l,h=round(lo*n),round(hi*n)
    assert 0<=l<=h<=n
    return [beta.ppf(alpha,l,n-l+1) if l>0 else 0.,beta.ppf(1-alpha,h+1,n-h) if h<n else 1.]
def save(rows,file):
    pd.DataFrame(rows).to_csv(file,index=False,float_format='%.13g')
def run(stream,dest,jobs):
    if not __debug__: raise ValueError('assertions disabled')
    assert KS=={n:required(n,'.90') for n in KS}
    assert all(SCALES[k]['slope']>0 for k in SCALES if k!='Normal')
    keys=[];quant=[];primary=[];tables=[];curves=[];tails=[]
    t=time.monotonic()
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for j,(law,n,N) in enumerate(DESIGNS):
            R=N if stream==702 else 200
            H,A,C,S=zip(*pool.map(block,[(stream,j,i) for i in range(0,R,100)]))
            q,b,s=map(np.concatenate,(A,C,S))
            names=[x for a in H for x in a]
            assert len(set(names))==len(names)==R
            tag=dict(law=law,n=n,N=R)
            keys.append(dict(**tag,stream=stream,index=j+1,k=KS[n],errors=0,
                           inputs=sha256(''.join(names).encode()).hexdigest(),
                           outputs=sha256(q.tobytes()+b.tobytes()+s.tobytes()).hexdigest()))
            v=SCALES[law]['v']
            tol=SCALES[law]['sd']
            eps=sqrt(np.log(2*len(DESIGNS)/.020)/(2*R))
            z=np.sort(q[:,:3],axis=0)
            def quantile(a,col): return z[int(np.ceil(a*R))-1,col] if a<=1 else np.inf
            q95=quantile(.95,0)
            l,h=quantile(.95-eps,1),quantile(.95+eps,2)
            quant.append(dict(**tag,k=KS[n],mean_winners=q[:,3].mean(),infinite=np.isinf(z[:,0]).mean(),
                              dkw=eps,e95=q95,low=l,high=h,sd95=q95/tol,
                              r95=q95*sqrt(n)/v,rlo=l*sqrt(n)/v,rhi=h*sqrt(n)/v))
            for r in np.arange(0,4.001,.025):
                a=r*v/sqrt(n)
                f=[np.searchsorted(z[:,i],a,side='right')/R for i in range(3)]
                curves.append(dict(law=law,n=n,r=r,C=f[0],lower=max(0.,f[2]-eps),upper=min(1.,f[1]+eps)))
            for t0,(label,e) in enumerate(target(law,n).items()):
                r=e*sqrt(n)/v
                row=dict(**tag,setting=label,e=e,r=r)
                val,cl,ch,m0,co,err0,errc=b[:,t0].mean(axis=0)
                assert cl<=val<=ch
                lo,hi=cp(cl,ch,R)
                nonstat=law!='Normal'
                M=ndtr(Z)*(2*ndtr(r)-1)
                O=ndtr(Z)*(ndtr(r)+ndtr(2*r)-1)
                primary.append(dict(**row,C=val,lower=lo,upper=hi,ambiguous=round(R*(ch-cl)),M=M,
                    O=O if nonstat else None,score0=m0,scoreC=co if nonstat else None,
                    mismatch0=err0,mismatchC=errc if nonstat else None))
                for m in range(3):
                    use=np.minimum(q[:,4],2)==m
                    if not use.any(): continue
                    vals=s[use,t0].mean(axis=0)
                    tails.append(dict(**row,above_endpoint=m,count=int(use.sum()),C=b[use,t0,0].mean(),
                                      zero=vals[0,0],two=vals[1,0],plugin=vals[2,0],
                                      clipped=vals[1,7],too_low=vals[1,4],too_high=vals[1,5]))
                for p,name in enumerate(POLICIES):
                    J,jl,jh,f,l0,h0,both,clip,width,left=s[:,t0,p].mean(axis=0)
                    assert jl<=J<=jh and J<=val and abs(val-J-left)<1e-12
                    lo,hi=cp(jl,jh,R)
                    tables.append(dict(**row,rule=name,J=J,lower=lo,upper=hi,ambiguous=round(R*(jh-jl)),
                            mass_fail=f,below=l0,above=h0,overlap=both,zero_budget=clip,
                            width=width,unavoidable=1-val,residual=left))
            print(law,n,R,round(time.monotonic()-t,2),'s elapsed',flush=True)
    for rows,file in [(tails,'tails'),(keys,'keys'),(quant,'critical'),(primary,'capacity'),(tables,'rules'),(curves,'curves')]:
        save(rows,dest/(file+'.csv'))
if __name__=='__main__':
    if sys.argv[1]=='pilot': stream=701
    elif sys.argv[1]=='evaluate': stream=702
    else: raise ValueError('pilot or evaluate')
    run(stream,Path(sys.argv[2]),int(sys.argv[3]))
