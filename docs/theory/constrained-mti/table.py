import csv,numpy as np
s=list(csv.DictReader(open('results.csv')))
for i in [*range(18),22,25,29,35,37,38,40,42,44,45]:
 z=s[i*11:i*11+11];g=z[9]
 print(i,*[round(float(r['width']),4) for r in z if r['method'] in ('prior','edge','blend','count','guard','integral','nested')],*(round(float(g[k]),5) for k in ['success','se_change','near_full','fallback','narrower']))
for j in range(11):
 z=s[j::11]
 print(z[0]['method'], *[round(np.mean([float(v['width']) for v in sub]),5) for sub in [z[:18],z[18:42],z[42:]]], 'maxdiff',round(max(float(r['change']) for r in z),6), 'mean SE', np.linalg.norm([float(v['se_change']) for v in z[:18]])/18)
