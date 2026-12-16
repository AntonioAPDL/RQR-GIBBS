"""Fit exactly specified finite policies using only the development streams."""
from loader import *
import pandas as pd
from scipy.optimize import linprog,brentq
from scipy.special import kl_div

TARGETS=[.95,.955,.96,.97]
FIVE=NAMES[:5]
DENSE=NAMES[:12]
FREE=['raw','common','boot','zero']
FAMILIES={'A':(FIVE,0),'B':(FIVE,1),'C':(FIVE,3),'D':(DENSE,0),'E':(DENSE,3),'U':(FREE,0)}
CHOICES={'fixed':'A','adaptive':'BC','dense_fixed':'D','dense_adaptive':'E','unrestricted':'U'}
CODES=[f'{i:03b}' for i in range(8)]

def kl(x,n,alpha,lower=True):
    x=min(1.,max(float(x),0.))
    if not lower: return 1-kl(1-x,n,alpha)
    if x==0: return 0.
    f=lambda p:n*(kl_div(x,p)+kl_div(1-x,1-p))+np.log(alpha)
    return max(0.,brentq(f,0,x)-3.e-12)

def lp(q,w,r,maximum=False):
    # Flatten in group-major order. Rows of q,w are laws.
    L,G,A=q.shape
    q=q.reshape(L,-1)
    w=w.reshape(L,-1)
    equal=np.c_[np.kron(np.eye(G),np.ones(A)),np.zeros(G)]
    a=np.vstack([np.c_[-q,np.zeros(L)],np.c_[w,-np.ones(L)]])
    b=np.r_[-np.broadcast_to(r,(L,)),np.zeros(L)]
    cost=np.r_[np.zeros(G*A),1.]
    if maximum:
        a=np.c_[-q,np.ones(L)]
        b=np.zeros(L)
        cost=-cost
    m=linprog(cost,A_ub=a,b_ub=b,A_eq=equal,b_eq=np.ones(G),bounds=[(0,None)]*(G*A)+[(None,None)],method='highs')
    if m.status==2: return None
    assert m.success,m.message
    u=-m.ineqlin.marginals
    sl=b-a@m.x
    reduced=cost+u@a-m.eqlin.marginals@equal
    dual=m.eqlin.marginals.sum()-u@b
    gap=abs(m.fun-dual)
    err=max(0,-m.x[:-1].min(),abs(equal@m.x-1).max(),-sl.min(),-u.min(),-reduced.min(),abs(reduced[-1]))
    comp=max(abs(sl*u).max(),abs(reduced*m.x).max())
    assert max(gap,err,comp)<1e-7
    p=m.x[:-1].reshape(G,A).clip(0)
    p/=p.sum(axis=1)[:,None]
    return p,dict(value=m.x[-1],gap=gap,residual=err,complement=comp,
                  multipliers=' '.join(f'{t:.10g}' for t in u))

def fixed_lp(X,actions,r,maximum=False):
    ids=[NAMES.index(a) for a in actions]
    q,w=[np.array([[x[key][:,ids].mean(0)] for x in X]) for key in ['J','W']]
    return lp(q,w,r,maximum)

def oracle(o,r):
    w,v=o[:,:2].T
    n=len(w)
    d=np.sort(v-w)
    h=r*n
    if h>np.isfinite(d).sum()+1e-8: return np.nan
    if abs(round(h)-h)<1e-8: h=round(h)
    j=int(h)
    return w.mean()+(d[:j].sum()+((h-j)*d[j] if j<h else 0.))/n

def codes(x,p):
    t,c,l=x['F'].T
    return 4*(t>p['price'])+2*c.astype(int)+(l>p['leverage'])

def learn(X,actions,depth):
    cuts=np.median(np.concatenate([x['F'] for x in X]),axis=0)
    p=dict(price=float(cuts[0]),leverage=float(cuts[2]))
    groups=[codes(x,p) for x in X]
    def tree(prefix):
        if len(prefix)==depth: return [prefix]
        for bit in '01':
            child=prefix+bit
            if any(sum(np.isin(g,[i for i,s in enumerate(CODES) if s.startswith(child)]))<100 for g in groups):
                return [prefix]
        return tree(prefix+'0')+tree(prefix+'1')
    leaves=tree('')
    ids=[NAMES.index(a) for a in actions]
    def matrix(x,g,key):
        return [x[key][np.isin(g,[i for i,s in enumerate(CODES) if s.startswith(l)])][:,ids].sum(0)/len(g)
                for l in leaves]
    q,w=[np.asarray([matrix(x,g,key) for x,g in zip(X,groups)]) for key in ['J','W']]
    return p,leaves,q,w

def screen(X,out):
    rows=[]
    base=fixed_lp(X,FIVE,.95)
    assert base is not None
    for label,x in zip(LAWS,X):
        fixed=x['W'][:,:5].mean(0)@base[0][0]
        o=[oracle(y,.95) for y in x['O'].transpose(1,0,2)]
        assert o[0]<=o[1]+1e-10 and o[1]<=o[2]+1e-10
        share=(o[2]-o[1])/(fixed-o[1])
        assert 0<=share<=.5
        rows.append(dict(law=label,common=x['W'][:,0].mean(),fixed=fixed,full=o[0],guard=o[1],
                         five=o[2],dense=o[3],lost_share=share,discord=(x['J'][:,0]!=x['J'][:,4]).mean(),
                         sd_diff=(x['W'][:,4]-x['W'][:,0]).std(ddof=1)))
    save(rows,out/'screen.csv')
    print(pd.DataFrame(rows).to_string(index=False))
def save(rows,file):
    pd.DataFrame(rows).to_csv(file,index=False,float_format='%.12g')
def dump(obj,file):
    file.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')

def fit(train,val,out):
    policies={}
    rows=[]
    cells=[]
    for family,(actions,depth) in FAMILIES.items():
        cuts,leaves,q,w=learn(train,actions,depth)
        for r in TARGETS+['max']:
            name=f'{family}_{r}'
            sol=lp(q,w,0 if r=='max' else r,maximum=(r=='max'))
            if sol is None:
                rows.append(dict(name=name,status='infeasible'))
                continue
            p,stats=sol
            mapping={g:dict(zip(actions,p[next(i for i,t in enumerate(leaves) if g.startswith(t))].tolist())) for g in CODES}
            policy=dict(**cuts,rows=mapping,name=name)
            policies[name]=policy
            info=dict(name=name,status='ok',**stats)
            for l,(label,t,x) in enumerate(zip(LAWS,train,val)):
                a=weights(x,policy)
                train_p=weights(t,policy)
                train_j=(train_p*t['J']).sum(1).mean()
                train_w=(train_p*t['W']).sum(1).mean()
                assert abs((q[l]*p).sum()-train_j)<1.e-9 and abs((w[l]*p).sum()-train_w)<1.e-9
                j=(a*x['J']).sum(1)
                info.update({label+'_R':j.mean(),label+'_W':(a*x['W']).sum(1).mean(),
                         label+'_L':kl(j.mean(),len(j),.05/48) if r!='max' else None,
                         label+'_fit_R':train_j,label+'_fit_W':train_w})
            info['eligible']=r!='max' and min(info[t+'_L'] for t in LAWS)>=.95
            info['worst']=max(info[t+'_W'] for t in LAWS)
            rows.append(info)
            for leaf,probs in zip(leaves,p):
                for act,prob in zip(actions,probs):
                    if prob>0: cells.append(dict(name=name,leaf=leaf or '*',action=act,prob=prob))
    z=dict(menu=FIVE)
    for key,fams in CHOICES.items():
        good=[a for a in rows if a['name'][0] in fams and a.get('eligible')]
        if good: best=min(good,key=lambda a:(a['worst'],a['name']))
        else: best=max((a for a in rows if a['name'][0] in fams and a['name'].endswith('_max')),key=lambda a:a['value'])
        z[key]=policies[best['name']]
        print(key,best)
    save(rows,out/'validation.csv')
    save(cells,out/'rules.csv')
    dump(z,out/'locked.json')
    dump(policies,out/'variants.json')
if __name__=='__main__':
    cache=Path(sys.argv[1])
    dest=Path(sys.argv[2]) if len(sys.argv)>2 else HERE
    sample=lambda s:[load(cache,s,h) for h in [1,2]]
    screen(sample(501),dest)
    if len(sys.argv)<4: fit(sample(502),sample(503),dest)
