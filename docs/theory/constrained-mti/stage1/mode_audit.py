"""Audit archived winning fits only. Run from this folder with the repo available."""
from penalized import mode,loss,F
from pathlib import Path
from scipy.special import betaincc,ndtr
import numpy as np,pandas as pd
d=Path(__file__).resolve().parents[4]/'figures/data'
a=d/'mti_fixed_prior_20261115'
v=pd.read_csv(a/'application_values.csv',float_precision='round_trip').query("method=='ecm'").copy()
x=pd.read_csv(a/'observed_batches.csv',float_precision='round_trip')
s=pd.read_csv(d/'pharma_mti_profile_application_20261025/split_membership.csv.gz')
ids=['split_scheme','split_id']
z=s.merge(x,left_on=['analysis_row_id','source_row_id'],right_on=['.analysis_row','.source_row'],validate='many_to_one')
assert len(z)==len(s)
blocks=dict(list(z.groupby(ids)))
out=[]
for row in v.itertuples():
    b=blocks[row.split_scheme,row.split_id]
    y=np.sort(b[b.training][row.response_id].values)
    q=F(str(round(row.selected_q,8)));delta=F(row.selected_delta)
    assert abs(float(q)-row.selected_q)<1e-13 and row.raw_learning_rate==1 and row.prior_sd==2 and row.prior_mean==0
    a0,b0=row.lower,row.upper
    aa,bb,dd,dual=mode(y,q,delta,delta)
    a,u=float(aa),float(bb)
    def prob(l,r):
        N=np.sum((y>=l)&(y<=r));H=ndtr(r/4)-ndtr(l/4)
        return N,betaincc(N+H,101-N-H,.9)
    old,pr=prob(a0,b0)
    assert abs(pr-row.dp_content_probability)<1e-8
    N,pr=prob(a,u)
    gap=float(loss(list(map(F,y)),q,delta,F(a0),F(b0),F(1,4))-dual)
    assert gap>=0
    out.append([row.response_id,float(q),old,N,gap,max(abs(a-a0),abs(u-b0)),a0,b0,a,u,pr>=.995,row.ecm_coordinate_gap])
o=pd.DataFrame(out,columns='response q old_count new_count gap endpoint_diff a0 b0 a b still_eligible coordinate_gap'.split())
o['width_change']=o.b-o.a-o.b0+o.a0
o['gap_gt_1e8']=o.gap>1e-8
o['gap_gt_1e6']=o.gap>1e-6
o['gap_gt_1e4']=o.gap>1e-4
o['endpoint_gt_1e6']=o.endpoint_diff>1e-6
o['endpoint_gt_1e3']=o.endpoint_diff>1e-3
def summarize(groups):
    return o.groupby(groups).agg(n=('q','size'),eligible=('still_eligible','sum'),gap8=('gap_gt_1e8','sum'),gap6=('gap_gt_1e6','sum'),gap4=('gap_gt_1e4','sum'),endpoint6=('endpoint_gt_1e6','sum'),endpoint3=('endpoint_gt_1e3','sum'),max_gap=('gap','max'),max_coord=('coordinate_gap','max'),max_diff=('endpoint_diff','max'),avg_width_change=('width_change','mean'))
for groups,fname in [(['response'],'mode_summary'),(['response','q'],'mode_by_q')]:
    t=summarize(groups);t.to_csv(fname+'.csv');print(t.to_string())
