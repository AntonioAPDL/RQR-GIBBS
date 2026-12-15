from compare import draw
from methods import *
import csv
with open('results.csv') as file: cells=[r for r in csv.DictReader(file) if r['method']=='nested']
with open('simulation_budget.csv','w') as file:
 w=csv.writer(file);w.writerow('n law c eps N calibration_seed hits upper analytic_budget mc_budget width nested_width change se_change success'.split())
 for cell in cells:
    n,law,c,eps,N=int(cell['n']),cell['law'],float(cell['c']),float(cell['eps']),int(cell['N'])
    M=100000;delta=.0001;seed=789000+n+int(c*100)*10000
    sim,hits,upper=calibrate_mc(n,c,.05,M,delta,seed)
    k=design(n,c,.05)[0]
    base=reserve(n,k,c,.05)[2]
    rng=np.random.default_rng(int(cell['seed']));data=[]
    for _ in range(N//200):
        x,fn=draw(n,200,law,rng)
        out=select(x,0,1,eps,c,methods=['nested','mc'],mc=(M,delta,seed))
        l,u=out['mc'];a,b=out['nested']
        v,m=fn(u);r,s=fn(l);p=v-r;gap=abs((m-s)/p-fn(1.)[1])
        data.append(np.stack([u-l,b-a,(p>=c)&(gap<=eps)],axis=1))
    old,new,suc=np.vstack(data).T
    assert abs(float(cell['width'])-new.mean())<1e-10
    if sim>=base:assert np.all(old<=new+1e-12)
    w.writerow([n,law,c,eps,N,seed,hits,upper,base,max(sim,base-delta/2),old.mean(),new.mean(),(old-new).mean(),(old-new).std(ddof=1)/np.sqrt(N),suc.mean()])
    file.flush()
