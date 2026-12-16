"""Fresh conditional validation for the two rare-component sequences. No contamination observed."""
from main import *
from scipy.stats import beta
import pandas as pd
from pathlib import Path

def run():
    rows=[]
    for idx,(lam,m,h) in enumerate([(1,2,sqrt(5)),(2.92,100,1)],1):
        for n in (500,5000):
            k=required(n,'.90')
            w=lam/n
            delta=m*sqrt(n/(1-w))
            miss=(1-w)**n
            cnt={r:0 for r in ('common','boot','anchor','upper')}
            draws=2000
            for i in range(draws):
                key=[31071963,414,idx,n,i]
                u=np.sort(np.random.default_rng(key).random(n))
                s=Scan(-np.log1p(-u),k)
                assert s.x[-1]<1+delta-sqrt(7)
                variance=1+lam*m*m
                z=fit(s,.1*h,int(np.random.default_rng(key+[1]).integers(1,2**62)),
                      variance=variance,ordinary=False)
                z['upper']=refit(s,.1*h,sqrt(variance))
                for r in cnt:
                    a,b=z[r][0]
                    p=u[b]-u[a]
                    # Exp conditional mean from truncated first moment at endpoints.
                    avg=1+(s.x[a]*(1-u[a])-s.x[b]*(1-u[b]))/p
                    cnt[r]+=int((1-w)*p>=.9 and abs(avg-1-w*delta)<=.1*h)
            for r,count in cnt.items():
                upper=beta.ppf(.975,count+1,draws-count) if count<draws else 1
                rows.append(dict(sequence=idx,n=n,method=r,attempts=draws,joint=count,
                    conditional=count/draws,prob_absent=miss,
                    contribution=miss*(1-count/draws),mc_lower=miss*(1-upper)))
    table=pd.DataFrame(rows)
    print(table.to_string(index=False))
    table.to_csv(Path(__file__).with_suffix('.csv'),index=False,float_format='%.10g')
if __name__=='__main__': run()
