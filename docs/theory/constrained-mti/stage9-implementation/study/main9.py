"""Paired comparison of nominal fits, under common and separately optimized selectors."""
from pathlib import Path
import sys, time, json, hashlib
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from concurrent.futures import ProcessPoolExecutor
from engine9 import solve
D=Path(__file__).resolve().parent
B=D.parents[1]/'stage8-implementation/study'
sys.path.insert(0,str(B))
import shared as s
from core import adjusted
arms=['E','C0','P0','C','P','T','T1']
labels=s.labels+['two']
A=len(labels)
modes={key:[key] for key in ['E','C0','C','T','T1']}
modes['EP']=['E','P0']
def frozen(key):
    p=np.zeros((6,A))
    for r in pd.read_csv(B/'shared_lock.csv',dtype={'leaf':str},float_precision='round_trip').itertuples():
        if r.rule==key:
            p[s.leaves.index(r.leaf),labels.index(r.label)]=r.prob
    assert np.max(abs(p.sum(1)-1))<1e-12
    return p
def initial():
    pol={}
    for key in ['C','E']:
        prob=frozen(key)
        for a in arms:
            pol['fix'+key+'_'+a]={a:prob}
    for l in ['zero','plugin','two']:
        for a in ('E','T'):
            p=np.zeros((6,A))
            p[:,labels.index(l)]=1.
            pol[l+'_'+a]={a:p}
    return pol
def generate(stream,j,i):
    law=s.laws[j]
    sd=s.scales.loc[law,'sd']
    e=.1*sd
    x=s.draw(stream,j,500,i,200)
    seeds=np.random.default_rng([31071963,stream,j,500,i,1]).integers(1,2**62,200)
    cells=[]; allowances=[];ref=[]
    for z,h in zip(x,seeds):
        scan=s.Scan(z,467)
        pairs,b,f,t=s.menu6.make(scan,e,int(h),s.a)
        code=s.menu6.code(s.old,f)
        cells.append(next(u for u,y in enumerate(s.leaves) if code.startswith(y)))
        b['two']=adjusted(e,500,t['v'])
        allowances.append([b[l] for l in labels])
        ref.append(z[np.array([pairs[l] for l in s.labels])])
    b=np.array(allowances)
    y=solve(x,467,b,e)
    assert np.array_equal(y['E'][:,:-1],ref)
    if i==0:
        for h in range(A):
            old=s.fit(x,467,b[:,h],'C')
            assert np.allclose(old[:,:2],y['C0'][:,h],rtol=1e-12,atol=1e-11)
    return sd,x,np.asarray(cells),b,y
def scores(law,sd,x,y,details):
    z=np.stack([y[a] for a in arms],1)
    F,M=s.truth(law,z)
    p=F[...,1]-F[...,0]
    d=(M[...,1]-M[...,0])/(sd*p)
    assert abs(p-.9).min()>1e-12 and abs(abs(d)-.10).min()>1e-12
    w=(z[...,1]-z[...,0])/sd
    f=(p<.9)
    g=abs(d)>.10
    J=(~(f|g)).astype(float)
    if not details:return J,w
    # Counts verified by solver. Independently evaluate using searches.
    c=np.array([np.searchsorted(row,v[...,1],side='right')-np.searchsorted(row,v[...,0]) for row,v in zip(x,z)])
    assert c.min()>=467 and c.max()<=468
    off=np.zeros_like(J)
    for k,m in [('C','P'),('C0','P0')]:
        off[:,arms.index(k)]=np.any(y[k]!=y[m],axis=-1)
    return np.stack((J,w,f,d<-.10,d>.10,f&g,d,abs(d),c-467,off),axis=3)
metrics='J width mass_fail below above both D absD extra off_path'.split()
def task(key):
    stream,j,i,pol=key
    sd,x,c,b,y=generate(stream,j,i)
    if pol is None:
        J,w=scores(s.laws[j],sd,x,y,False)
        return np.array([[r[c==k].sum(0) for k in range(6)] for r in (J,w)])
    V=scores(s.laws[j],sd,x,y,True)
    res=[]
    for name,parts in pol.items():
        val=sum(np.einsum('ij,ijk->ik',p[c],V[:,arms.index(a)]) for a,p in parts.items())
        res.append(val)
    # Pairwise mechanism diagnostics with the identical frozen C action.
    r=pol['fixC_T']['T'][c]
    def width(a): return np.diff(y[a],axis=2)[:,:,0]/sd
    W=width('C')
    unc=width('unc')
    gap=W-unc
    assert gap.min()>=-1.e-10
    assert np.all(width('T')<=width('P')+1e-11)
    assert np.all(width('T1')<=width('T')+1e-11)
    assert np.all(y['R1']>=y['R']-1e-11*sd)
    arr=[b==0,y['clip'],y['cert'],abs(y['dm'])>abs(y['dp']),gap,
        y['R']<b,abs(y['R']-b)/sd,abs(y['R1']-y['R'])/sd,abs(W-width('T')),
        abs(W-width('P')),np.all(y['T']==y['C'],axis=2),np.all(y['T']==y['T1'],axis=2),
        np.all(y['T']==y['P'],axis=2),np.all(y['C']==y['C0'],axis=2)]
    diag=np.stack([(r*v).sum(1) for v in arr],axis=1)
    # Weighted quantiles of realized widths (including independent action randomness)
    tails=[]
    for name in ['fixC_C0','fixC_C','fixC_T','fit_E','fit_C','fit_T','plugin_T','two_T','zero_T']:
        if name not in pol:continue
        (a,prob),=pol[name].items()
        p=prob[c];active=p>0
        tails.append(np.array([V[:,arms.index(a),:,1][active],p[active]]))
    return np.stack(res,axis=1),diag,tails,hashlib.sha256(x.tobytes()).hexdigest()
diag_names='b_zero clip cert negative_outer gap contracts shift R1_error T_error projection_error T_eq_C T_eq_T1 T_eq_P C_eq_C0'.split()
def train(G,level):
    ps={};checks=[]
    for key,choices in modes.items():
        ix=[arms.index(a) for a in choices]
        g=G[:,:,:,ix,:-1].reshape(2,2,-1)
        Q=g.shape[-1]
        Gub=np.vstack((np.c_[-g[:,0],np.zeros(2)],np.c_[g[:,1],-np.ones(2)]))
        Eq=np.kron(np.eye(6),np.ones((1,Q//6)))
        res=linprog(np.r_[np.zeros(Q),1],A_ub=Gub,b_ub=[-level,-level,0,0],
            A_eq=np.c_[Eq,np.zeros(6)],b_eq=np.ones(6),method='highs')
        if not res.success: raise RuntimeError((key,res.message))
        p=np.maximum(res.x[:-1].reshape(6,-1),0)
        p/=p.sum(1,keepdims=True)
        v=(g*p.ravel()).sum(-1)
        dual=np.dot(res.ineqlin.marginals,[-level,-level,0,0])+res.eqlin.marginals.sum()
        assert v[:,0].min()>level-1e-8 and abs(v[:,1].max()-res.fun)<1e-8 and abs(dual-res.fun)<1e-8
        name=('fit' if level==.96 else 'grid'+str(round(level*1000)))+'_'+key
        ps[name]={a:np.pad(p.reshape(6,len(ix),-1)[:,o],((0,0),(0,1))) for o,a in enumerate(choices)}
        checks.append(dict(name=name,target=level,cost=res.fun,dual=dual,J_Matched=v[0,0],J_LN=v[1,0],support=(p>0).sum()))
    return ps,checks
def savepol(dest,pol):
    rows=[]
    for name,parts in pol.items():
        for a,p in parts.items():
            for i,j in zip(*np.nonzero(p)):
                rows.append(dict(name=name,arm=a,leaf=s.leaves[i],action=labels[j],prob=p[i,j]))
    pd.DataFrame(rows).to_csv(dest/'lock.csv',index=False)
def readpol(dest):
    ps={}
    for r in pd.read_csv(dest/'lock.csv',dtype={'leaf':str},float_precision='round_trip').itertuples():
        v=ps.setdefault(r.name,{}).setdefault(r.arm,np.zeros((6,A)))
        v[s.leaves.index(r.leaf),labels.index(r.action)]=r.prob
    for p in ps.values():assert np.max(abs(sum(p.values()).sum(1)-1))<1e-12
    return ps
def collect(pool,stream,j,N,pol=None):
    assert N%200==0
    return pool.map(task,[(stream,j,i,pol) for i in range(0,N,200)])
def fitall(pool,stream,N,dest):
    G=np.stack([sum(collect(pool,stream,j,N))/N for j in (0,1)])
    checks=[];ps={}
    for target in (.96,.955,.965):
        q,c=train(G,target);checks.extend(c);ps.update(q)
    savepol(dest,ps)
    s.save(checks,dest/'training.csv')
    return readpol(dest)
def assess(pool,stream,N,dest,pol):
    import analysis9 as ana
    for j in (0,1):
        st=time.monotonic()
        z=collect(pool,stream,j,N,pol)
        response,diags,tail,digest=zip(*z)
        assert len(set(digest))==N//200
        h=hashlib.sha256(''.join(digest).encode()).hexdigest()
        X=np.concatenate(response)
        del response
        ana.summary(dest,j,N,list(pol),X,np.concatenate(diags),tail,h,stream)
        del X,diags,tail
        print(s.laws[j],N,round(time.monotonic()-st,2),flush=True)
if __name__=='__main__':
    assert __debug__
    mode,dest,w=sys.argv[1:4]
    dest=Path(dest)
    with ProcessPoolExecutor(int(w)) as pool:
        if mode=='pilot':
            pol=fitall(pool,901,4000,dest)
            assess(pool,901,4000,dest,{**initial(),**pol})
        elif mode=='train':fitall(pool,902,40000,dest)
        elif mode=='test': assess(pool,903,int(sys.argv[4]),dest,{**initial(),**readpol(dest)})
        else:raise ValueError(mode)
