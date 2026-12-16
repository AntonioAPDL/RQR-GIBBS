"""Independent common reliability target experiment. No test inputs in training."""
from experiment import *
from scipy.optimize import linprog
import json
base=D.parents[1]/'stage6-implementation/study'
sys.path.insert(0,str(base))
import menu6
from core import profile
old=json.loads((base/'locked.json').read_text())['rate']
a=json.loads((base/'screen.json').read_text())['a']
leaves=['00','010','011','100','101','11']
methods=['E','G','M','C','P']
labels=['zero']+menu6.NAMES[:12]+['plugin','rate','out','raw']
A=len(labels)
rules=['Rate6','E','G','M','C','EP','EGMC']
def chunk(args):
    stream,j,i=args
    law=laws[j]
    e=.1*scales.loc[law,'sd']
    x=draw(stream,j,500,i,200)
    seeds=np.random.default_rng([31071963,stream,j,500,i,1]).integers(1,2**62,200)
    cells=[]; budgets8=[]; paths=[]; pairs=[]
    for z,s0 in zip(x,seeds):
        s=Scan(z,467)
        fits,b,f,_=menu6.make(s,e,int(s0),a)
        code=menu6.code(old,f)
        cells.append(next(k for k,y in enumerate(leaves) if code.startswith(y)))
        budgets8.append([b[m] for m in labels])
        pairs.append(z[np.array([fits[m] for m in labels])])
        paths.append(z[np.array([ij for t,ij in profile(s) if t<=e])])
    budgets8=np.array(budgets8)
    raw=[np.stack([fit(x,467,b,name)[:,:2] for b in budgets8.T],axis=1) for name in methods[:-1]]
    assert np.array_equal(raw[0],pairs)
    def project(y,w):
        distance=abs((y[:,1]-y[:,0])[:,None]-(w[:,1]-w[:,0]))
        return y[distance.argmin(axis=0)]
    raw.append(np.stack([project(y,w) for y,w in zip(paths,raw[3])]))
    Y=np.concatenate(raw,axis=1)
    p,m=truth(law,Y)
    mass=p[:,:,1]-p[:,:,0]
    disp=(m[:,:,1]-m[:,:,0])/mass
    assert abs(mass-.9).min()>1e-12 and abs(abs(disp)-e).min()>1.e-12
    return np.array(cells),((mass>=.90)&(abs(disp)<=e)).astype(float),(Y[:,:,1]-Y[:,:,0])/scales.loc[law,'sd']
def aggregate(pool,stream,j,R):
    return [np.concatenate(z) for z in zip(*pool.map(chunk,[(stream,j,i) for i in range(0,R,200)]))]
def moments8(data):
    return np.stack([np.stack([np.stack([y[c==i].sum(0)/len(c) for i in range(6)]) for y in (J,W)]) for c,J,W in data])
def learn(m,key):
    if key=='Rate6':
        p=np.zeros((6,5*A))
        for r,y in enumerate(leaves):
            q=old['rows'][y.ljust(3,'0')]
            p[r,:A]=[q.get(u,0.) for u in labels]
        assert np.max(abs(p.sum(1)-1))<1.e-12
        return p
    allowed=[i for i in range(5*A) if methods[i//A] in key]
    g=m[:,:,:,allowed].reshape(2,2,-1)
    G=np.vstack([np.column_stack((-g[:,0],np.zeros(2))),np.column_stack((g[:,1],-np.ones(2)))])
    eq=np.kron(np.eye(6),np.ones((1,len(allowed))))
    r=linprog(np.r_[np.zeros(g.shape[-1]),1],A_ub=G,b_ub=[-.96,-.96,0.,0.],
              A_eq=np.column_stack((eq,np.zeros(6))),b_eq=np.ones(6),method='highs')
    assert r.success, r.message
    p=np.zeros((6,5*A));p[:,allowed]=np.maximum(0,r.x[:-1].reshape(6,-1))
    p/=p.sum(1,keepdims=True)
    assert (m[:,0]*p).sum((1,2)).min()>.96-1e-8 and abs((m[:,1]*p).sum((1,2)).max()-r.fun)<1e-7
    return p
def lower(x,n):
    from scipy.optimize import brentq
    y=np.log(14/.05)/n
    return brentq(lambda q:x*np.log(x/q)+(1-x)*np.log((1-x)/(1-q))-y,1e-10,x)
def main(mode,dest,jobs):
    stream,R={'smoke':(805,400),'train':(806,12000),'test':(807,40000)}[mode]
    rows=[];dec=[]
    with ProcessPoolExecutor(jobs) as pool:
        if mode=='test':
            pol=pd.read_csv(dest/'shared_lock.csv',dtype={'leaf':str},float_precision='round_trip')
            ps={key:np.zeros((6,5*A)) for key in rules}
            for r in pol.itertuples():
                ps[r.rule][leaves.index(r.leaf),methods.index(r.method)*A+labels.index(r.label)]=r.prob
            assert all(np.max(abs(p.sum(1)-1))<1e-12 for p in ps.values())
        else:
            data=[aggregate(pool,stream,j,R) for j in range(2)]
            m=moments8(data)
            ps={key:learn(m,key) for key in rules}
            for key,p in ps.items():
                for i,j in zip(*np.nonzero(p)):
                    dec.append(dict(rule=key,leaf=leaves[i],method=methods[j//A],label=labels[j%A],prob=p[i,j]))
            pd.DataFrame(dec).to_csv(dest/'shared_lock.csv',index=False)
        for j in range(2):
            c,J,W=aggregate(pool,stream,j,R) if mode=='test' else data[j]
            def avg(P,X):return np.sum(P[c]*X,axis=1)
            for key,p in ps.items():
                z=avg(p,J);w=avg(p,W)
                d=w-avg(ps['E'],W)
                h=z-avg(ps['E'],J)
                rows.append(dict(law=laws[j],R=R,rule=key,joint=z.mean(),low=lower(z.mean(),R) if mode=='test' else None,
                  width=w.mean(),width_se=w.std(ddof=1)/np.sqrt(R),delta=d.mean(),paired_se=d.std(ddof=1)/np.sqrt(R),
                  joint_diff=h.mean(),joint_diff_se=h.std(ddof=1)/np.sqrt(R),fraction_non_E=p[c,A:].sum(1).mean()))
            print(laws[j],mode,R,flush=True)
    save(rows,dest/('shared_'+mode+'.csv'))
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]),int(sys.argv[3]))
