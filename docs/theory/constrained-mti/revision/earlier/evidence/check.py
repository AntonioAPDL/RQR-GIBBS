import pandas as pd,numpy as np,sys
from scipy.special import ndtr,betaincc
from pathlib import Path
d=Path(sys.argv[1])/'figures/data'
a=d/'mti_fixed_prior_20261115'
v=pd.read_csv(a/'application_values.csv').query("method=='ecm'").copy()
x=pd.read_csv(a/'observed_batches.csv')
s=pd.read_csv(d/'pharma_mti_profile_application_20261025/split_membership.csv.gz')
ids=['split_scheme','split_id']
z=s.merge(x,left_on=['analysis_row_id','source_row_id'],right_on=['.analysis_row','.source_row'],validate='many_to_one')
assert len(z)==len(s)
blocks=dict(list(z.groupby(ids)))
out=[]
for row in v.itertuples():
    b=blocks[row.split_scheme,row.split_id]
    y=np.sort(b[b.training][row.response_id].values)
    t=b[~b.training][row.response_id].values
    a,u=row.lower,row.upper
    N=np.sum((y>=a)&(y<=u))
    H=ndtr(u/4)-ndtr(a/4)
    pr=betaincc(N+H,len(y)+1-N-H,row.content)
    k=98
    l=y[:len(y)-k+1];r=y[k-1:];i=np.argmin(r-l)
    def score(a,b):return np.mean((t>=a)&(t<=b))
    out.append([len(y),N,H,abs(pr-row.dp_content_probability),abs(score(a,u)-row.heldout_content),r[i]-l[i],score(l[i],r[i]),row.width-(r[i]-l[i])])
w=pd.DataFrame(out,columns='size N H prob_error hold_error scan_width scan_hold gap'.split())
print(w.describe().round(6).T)
v=pd.concat([v.reset_index(drop=True),w],axis=1)
print(v.groupby(['response_id','N']).size())
print(v.groupby(['response_id','split_scheme'])[['width','scan_width','gap','heldout_content','scan_hold','H']].mean().round(6).to_string())
assert w.prob_error.max()<1e-8 and w.hold_error.max()<1e-8
v.groupby(['response_id','split_scheme','N'])[['width','scan_width','gap','heldout_content','scan_hold','H']].agg(['mean','size']).to_csv('application.csv')
