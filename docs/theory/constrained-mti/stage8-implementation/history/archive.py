"""Audit stored application winners. Optional --menus uses rebuilt Stage 3 traces."""
import argparse
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
import sys

import pandas as pd
from scipy.special import betaincc, ndtr, bdtr

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[4] / 'figures/data'
OLD = HERE.parents[1] / 'stage3/history'
sys.path.insert(0, str(OLD))
from compare import load, unpenalized, mode, loss, required

T = F(1,4)


def gate(y,a,b,c):
    n = len(y)
    count = sum(a<=v<=b for v in y)
    base = ndtr(float(b)/4)-ndtr(float(a)/4)
    return count, betaincc(count+base,n-count+1-base,c)


def map_back(x,pref,q,d,a,b):
    """Reconstruct the weighted empirical slice. Recheck both subgradient equations."""
    n = len(x)
    m = n*q-T
    mu = pref[-1]/n
    goal = n*q*(mu+d)-T*(a+b)
    effective = goal/m-mu
    inside = [v for v in x if a<v<b]
    left = ((m-len(inside))*b-goal+sum(inside))/(b-a)
    right = m-len(inside)-left
    assert 0<=left<=x.count(a) and 0<=right<=x.count(b)
    assert left*a + right*b + sum(inside) == goal
    tight = unpenalized(x,pref,m,effective)
    assert tight is not None and a<=tight[0]<tight[1]<=b
    assert loss(x,m/n,effective,*tight,0)==loss(x,m/n,effective,a,b,0)
    return m,effective,tight


def forward(x,pref,k,d):
    """Find the narrowest unpenalized solution. Verify by forward mode optimization."""
    n = len(x)
    a,b = unpenalized(x,pref,F(k),d)
    q = (k+T)/n
    assert q < 1
    star = (k*d+T*(a+b-pref[-1]/n))/(k+T)
    l,u,_,dual = mode(x,q,star,star)
    assert (l,u)==(a,b) and loss(x,q,star,l,u,T)==dual
    return a,b,star


def store(rows,file):
    frame = pd.DataFrame(rows)
    if args.write:
        frame.to_csv(HERE/file,index=False,float_format='%.12g')
    else:
        pd.testing.assert_frame_equal(frame,load(HERE/file),check_dtype=False,
            check_exact=False,rtol=1.e-10,atol=1.e-13)
    print(frame.to_string(index=False))


def winners():
    old = DATA/'mti_fixed_prior_20261115'
    published = load(old/'application_values.csv').query("method=='ecm'")
    split = load(DATA/'pharma_mti_profile_application_20261025/split_membership.csv.gz')
    obs = load(old/'observed_batches.csv')
    samples = split[split.training].merge(obs,left_on=['analysis_row_id','source_row_id'],
        right_on=['.analysis_row','.source_row'],validate='many_to_one')
    blocks = dict(list(samples.groupby(['split_scheme','split_id'])))
    k = required(100,'.9','.95')
    assert k==98 and len(published)==3004
    print("Equivalent count threshold",bdtr(k-1,100,.9))
    rows = []
    for r in published.itertuples():
        x = sorted(map(F,blocks[r.split_scheme,r.split_id][r.response_id]))
        pref = list(accumulate(x,initial=F(0)))
        n = len(x)
        q = F(str(round(r.selected_q,8)))
        d = F(r.selected_delta)
        assert abs(float(q)-r.selected_q)<1e-13 and r.prior_mean==0 and r.prior_sd==2
        assert r.raw_learning_rate==1 and n==100 and r.content==.9 and r.tolerance_confidence==.95
        old_count,pr = gate(x,F(r.lower),F(r.upper),.9)
        assert abs(pr-r.dp_content_probability)<1e-8 and pr>=.995
        a,b,_,dual = mode(x,q,d,d)
        gap = loss(x,q,d,F(r.lower),F(r.upper),T)-dual
        assert gap>=0 and loss(x,q,d,a,b,T)==dual
        count,pr = gate(x,a,b,.9)
        assert pr>=.995 and (pr>=bdtr(k-1,n,.9))==(count>=k)
        m,de,tight = map_back(x,pref,q,d,a,b)
        tight_count,tight_pr = gate(x,*tight,.9)
        assert tight_count<=count
        same_input = unpenalized(x,pref,n*q,d)
        # At zero allowance use the same k across all four competing estimators.
        el,eu,star = forward(x,pref,k,F(0))
        gl,gu,_,_ = mode(x,F(k,n),0,0)
        ml,mu,_,_ = mode(x,(k+T)/n,0,0)
        assert min(sum(lo<=v<=hi for v in x) for lo,hi in [(el,eu),(gl,gu),(ml,mu)])>=k
        rows.append(dict(response=r.response_id,job=r.job_id,n=1,old_below_k=old_count<k,
            exact_below_k=count<k,m_eq_k=m==k,m_lt_k=m<k,
            same_input_unbounded=same_input is None,
            same_input_equal=same_input==(a,b),tight_changed=tight!=(a,b),
            tight_lost_dp=tight_pr<.995,tight_lost_k=tight_count<k,
            tight_lost_count=tight_count<count,
            tight_changed_at_k=m==k and tight!=(a,b),
            excess_gt_1e_6=b-a-tight[1]+tight[0]>F(1,10**6),
            max_tight_excess=float(b-a-tight[1]+tight[0]),
            max_gap=float(gap),max_error=max(abs(float(a)-r.lower),abs(float(b)-r.upper)),
            effective_shift=float(abs(de-d)),exact_E=(a,b)==(el,eu),G_E=(gl,gu)==(el,eu),
            M_E=(ml,mu)==(el,eu),R_E=1,star_zero=star==0))
    out = pd.DataFrame(rows)
    fields = {col:'sum' for col in out.columns if col not in ['job','response']}
    fields.update(max_tight_excess='max',max_gap='max',max_error='max',effective_shift='mean')
    summary = out.groupby('response').agg(fields).reset_index()
    assert (summary.n==1502).all() and (summary.R_E==summary.n).all()
    store(summary,'winners.csv')




def span_witness(x,pref,hist,k):
    """Try to realize the shortest k-span at an old q and an interpolated tilt."""
    n = len(x)
    w,a,b = min((x[i+k-1]-x[i],x[i],x[i+k-1]) for i in range(n-k+1))
    interior = [v for v in x if a<v<b]
    for group,block in hist.groupby('target_content'):
        q = F(group)
        m = n*q-T
        budget = m-len(interior)
        lo = max(0,budget-x.count(b))
        hi = min(x.count(a),budget)
        if lo>hi:
            continue
        def d(left):
            return (sum(interior)+left*a+(budget-left)*b+T*(a+b))/(n*q)-pref[-1]/n
        low = max(d(hi),F(block.mean_tilt.min()))
        high = min(d(lo),F(block.mean_tilt.max()))
        if low>high:
            continue
        test = (low+high)/2
        l,u,_,dual = mode(x,q,test,test)
        if (l,u)==(a,b):
            assert loss(x,q,test,a,b,T)==dual
            return w,q,test,a,b
    return w,None,None,a,b


def replay(directory):
    baseline = load(OLD/'comparison.csv').set_index('label')
    rows = []
    for job in load(directory/'index.csv').itertuples():
        v = baseline.loc[job.label]
        x = sorted(map(F,load(directory/(job.label+'_rows.csv')).y))
        pref = list(accumulate(x,initial=F(0)))
        hist = load(directory/(job.label+'_candidates.csv'))
        k = int(v.k)
        n = len(x)
        assert job.rule==.995 and job.n==n and k==required(n,str(job.c))
        assert job.y_hash==v.sample_sha256 and len(hist)==job.rows==v.attempted
        old = []
        exact = []
        scan = []
        count_changes = gate_changes = screen_changes = images = 0
        for r in hist.itertuples():
            q,d = F(r.target_content),F(r.mean_tilt)
            l,u = F(r.lower),F(r.upper)
            count,prob = gate(x,l,u,job.c)
            assert count==r.observed_count and r.numerically_accurate
            assert abs(prob-r.posterior_content_probability)<1e-9
            assert (prob>=job.rule)==r.posterior_constraint_satisfied
            key = (q,abs(float(d)-r.central_tilt))
            if prob>=job.rule:
                old.append((r.upper-r.lower,*key,l,r.candidate_index))
            a,b,_,dual = mode(x,q,d,d)
            gap = loss(x,q,d,l,u,T)-dual
            assert gap>=0 and loss(x,q,d,a,b,T)==dual
            num,pr = gate(x,a,b,job.c)
            count_changes += int(count!=num)
            gate_changes += int((prob>=job.rule)!=(pr>=job.rule))
            screen_changes += int((pr>=job.rule)!=(num>=k))
            _,_,tight = map_back(x,pref,q,d,a,b)
            images += int(tight==(a,b))
            action = (b-a,*key,a,r.candidate_index)
            if pr>=job.rule:
                exact.append(action)
            if num>=k:
                scan.append(action)
        assert count_changes==v.count_changes and gate_changes==v.gate_changes
        assert screen_changes==v.exact_gate_vs_count
        assert min(old)[-1]==job.winner==v.historic
        assert min(exact)[-1]==v['mode'] and min(scan)[-1]==v.mode_scan
        assert abs(float(min(exact)[0])-v.mode_width)<1e-9
        assert abs(float(min(scan)[0])-v.mode_scan_width)<1e-9
        w,q_star,d_star,a,b = span_witness(x,pref,hist,k)
        assert w<=min(scan)[0]
        _,dp = gate(x,a,b,job.c)
        assert abs(float(w)-v.open_search_width)<1e-9
        gap = min(scan)[0]-w
        rows.append(dict(label=job.label,n=n,k=k,c=job.c,candidates=len(hist),
            count_flips=count_changes,gate_flips=gate_changes,screen_flips=screen_changes,
            same_tight=images,ecm=job.winner,exact=min(exact)[-1],scan=min(scan)[-1],
            exact_width=float(min(exact)[0]),scan_width=float(min(scan)[0]),
            span_width=float(w),excess=float(gap),witness=q_star is not None,
            witness_q=float(q_star) if q_star else None,
            witness_d=float(d_star) if d_star is not None else None,
            span_dp=dp,span_pass=dp>=job.rule))
    assert len(rows)==len(baseline)
    store(rows,'menus.csv')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--menus',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    if args.menus is None:
        winners()
    else:
        replay(args.menus)
