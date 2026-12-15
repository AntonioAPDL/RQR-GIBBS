import csv
from collections import defaultdict
d=defaultdict(dict)
for j in range(5):
 for r in csv.DictReader(open(f'part{j}.csv')):
    d[int(r['seed'])][r['method']]=r
assert len(d)==46 and all(len(z)==11 for z in d.values())
with open('results.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=r.keys());w.writeheader()
    for i,z in sorted(d.items()):
        w.writerows(z.values())
        R=z['blend']
        print(i-521016,R['n'],R['law'],R['eps'],*[round(float(z[u]['width']),3) for u in ('prior','rank','integral','edge','mix','blend')],round(float(R['success']),4),round(float(R['fallback']),3))
for m in ['prior','content','rank','integral','edge','mix','blend','count','guard','nested','empirical']:
 z=[r[m] for i,r in sorted(d.items())]
 print(m,'min',min((float(r['success']),r['seed']) for r in z),'max err',max([float(r['miss_shift']) for r in z]),'primary',sum(float(r['width']) for r in z[:18])/18,sum(float(r['change'])<0 for r in z[:18]),min(float(r['success']) for r in z[:18]))
