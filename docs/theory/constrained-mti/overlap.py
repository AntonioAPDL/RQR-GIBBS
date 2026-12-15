"""Pilot only. Do not substitute estimated failure probabilities in the proof."""
from methods import *
import csv
rng=np.random.default_rng(120430)
with open('overlap.csv','w') as f:
    w=csv.writer(f);w.writerow('n k analytic_debit scan ranks dkw union se reserve projected'.split())
    for n in (100,200,500):
        k=design(n,.9,.05)[0];K=n-k+1;idx=np.arange(1,n+1)
        s,t,d=reserve(n,k,.9,.05)
        h=beta.isf(.015/(2*K),idx[:K],n+1-idx[:K])
        eta=np.sqrt(np.log(200)/(2*n));stats=[]
        for _ in range(100):
            x=np.sort(rng.random((1000,n)))
            scan=((x[:,k-1:]-x[:,:K])<.9).any(1)
            ranks=((x[:,:K]>h)|(1-x[:,::-1][:,:K]>h)).any(1)
            dk=((x>(idx-1)/n+eta)|(x<idx/n-eta)).any(1)
            stats.append(np.stack([scan,ranks,dk,scan|ranks|dk],1))
        p=np.vstack(stats).mean(0);u=p[-1]
        w.writerow([n,k,s+2*t+.01,*p,np.sqrt(u*(1-u)/100000),d,(.05-u)/2])
