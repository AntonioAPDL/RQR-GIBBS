"""Compare regenerated historical candidates with the exact Gaussian mode and alternatives."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from itertools import accumulate
from math import floor, ceil
from pathlib import Path
import json, hashlib, sys

import pandas as pd
from scipy.special import ndtr, betaincc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
DATA = ROOT/'figures/data/mti_fixed_prior_20261115'
sys.path[:0] = [str(HERE.parents[1]/stage) for stage in ('stage1','stage2')]
from penalized import mode, loss
from scan_check import required


def load(path):
    return pd.read_csv(path,float_precision='round_trip')


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def provenance():
    p = json.loads((DATA/'provenance.json').read_text())
    r = json.loads((DATA/'reporting_provenance.json').read_text())
    assert hash_file(DATA/'provenance.json') == r['staged_provenance_sha256']
    checks = {}
    for name,sig in r['data_files'].items():
        path = DATA/name
        if path.is_file():
            assert hash_file(path) == sig, name
            checks[name] = 'matched'
        else:
            checks[name] = 'unavailable'
    archived = {}
    for key,sig in (p['inputs']|r['extra_sources']).items():
        label = key.split('RQR-GIBBS/')[-1]
        path = ROOT/label
        if not path.is_file():
            archived[label] = 'no archived file in checkout'
            if label.endswith('calibration/cell_summary.csv'):
                assert sig==hash_file(DATA/'calibration_cells.csv')
                archived[label] += ', identical calibration_cells.csv located'
        else:
            archived[label] = 'matched' if hash_file(path)==sig else 'different'
    return dict(inputs=archived,tables=checks)


def unpenalized(x,prefix,m,d):
    # First feasible slice for this exact fixed tilt on the original sample.
    n = len(x)
    goal = m*(prefix[-1]/n+d)
    def integral(t):
        j = floor(t)
        return prefix[j] if j==n else prefix[j]+(t-j)*x[j]
    knots = sorted({F(i) for i in range(floor(n-m)+1)} |
                   {F(i)-m for i in range(ceil(m),n+1)})
    totals = [integral(z+m)-integral(z) for z in knots]
    j = bisect_left(totals,goal)
    if j>=len(knots) or totals[0]>goal:
        return None
    t = knots[j]
    if goal!=totals[j]:
        t -= (totals[j]-goal)*(knots[j]-knots[j-1])/(totals[j]-totals[j-1])
    assert integral(t+m)-integral(t)==goal
    return x[floor(t)], x[ceil(t+m)-1]


def replay(root, job, published, examples, diag):
    def read(suffix):
        return load(root/(job.label+'_'+suffix+'.csv'))
    x = sorted(map(F,read('rows').y))
    n = job.n
    assert len(x)==n
    prefix = list(accumulate(x,initial=F(0)))
    k = required(n, str(job.c), '.95')
    assert job.rule==.995
    def assess(a,b):
        cnt = bisect_right(x,b)-bisect_left(x,a)
        base = ndtr(float(b)/4)-ndtr(float(a)/4)
        val = betaincc(cnt+base,n-cnt+1-base,job.c)
        return cnt,val,base
    hist = read('candidates')
    assert len(hist)==job.rows and hist.candidate_index.is_unique
    assert not hist.failure_reason.notna().any()
    ledger = []
    ranks = {}
    def offer(key,a,b,ok,row):
        if ok:
            ranks.setdefault(key,[]).append((b-a,row.target_content,
                abs(row.mean_tilt-row.central_tilt),a,row.candidate_index))

    for row in hist.itertuples():
        q, delta = F(row.target_content), F(row.mean_tilt)
        l,u = F(row.lower), F(row.upper)
        cnt,dp,base = assess(l,u)
        initial_num,ip,_ = assess(F(row.initial_lower),F(row.initial_upper))
        assert cnt==row.observed_count
        assert abs(base-row.base_mass)<1e-12 and abs(dp-row.posterior_content_probability)<1e-9
        ok = dp>=job.rule
        assert ok == row.posterior_constraint_satisfied
        a,b,_,dual = mode(x,q,delta,delta)
        gap = loss(x,q,delta,l,u,F(1,4))-dual
        assert gap>=0
        assert loss(x,q,delta,a,b,F(1,4))==dual
        newcount,newdp,newbase = assess(a,b)
        newok = newdp >= job.rule
        displayed,displaydp,_ = assess(F(float(a)),F(float(b)))
        qdec = F(str(round(float(q),8)))
        assert abs(q-qdec)<F(1,10**12)
        da,db,_,_ = mode(x,qdec,delta,delta)
        dc,dprob,_ = assess(da,db)
        # .9999999 is a stress test of the no-return rule only.
        offer('stress',a,b,newdp>=.9999999,row)
        offer('decimal',da,db,dprob>=job.rule,row)
        # Same candidate order, criteria and implementation's binary width arithmetic.
        offer('historic',row.lower,row.upper,row.numerically_accurate and ok,row)
        offer('mode',a,b,newok,row)
        offer('mode_api',float(a),float(b),displaydp>=job.rule,row)
        offer('mode_scan',a,b,newcount>=k,row)
        raw = unpenalized(x,prefix,n*q,delta)
        if raw is not None:
            rc,rp,_ = assess(*raw)
            offer('raw_dp',*raw,rp>=job.rule,row)
            offer('raw_scan',*raw,rc>=k,row)
        ledger.append(dict(label=job.label,idx=row.candidate_index,
            initial_count=initial_num,initial_flag=row.initial_ecm_flag,
            initial_pass=ip>=job.rule,converged=row.ecm_converged,steps=row.ecm_iterations+row.additional_iterations,
            polished=row.conditional_mode_cycles,knots=row.knot_adjustments,
            accurate=row.numerically_accurate,observed=cnt,prob=dp,eligible=ok,
            count=newcount,exact_prob=newdp,gate=newok,q=float(q),delta=float(delta),
            lower=float(l),upper=float(u),base=base,exact_base=newbase,displayed=displayed,
            mode_lower=float(a),mode_upper=float(b),gap=float(gap),
            decimal_count=dc,decimal_gate=dprob>=job.rule,decimal_lower=float(da),
            decimal_upper=float(db),decimal_diff=float(max(abs(da-a),abs(db-b))),
            diff=float(max(abs(l-a),abs(u-b))),raw_feasible=raw is not None))
    frame = pd.DataFrame(ledger)
    out = dict(label=job.label,law=job.law,n=n,content=job.c,k=k,attempted=len(frame),
        initial_unconverged=int((~frame.initial_flag).sum()),
        continued=int((frame.steps>200).sum()),polished=int((frame.polished>0).sum()),
        unresolved=int((~frame.accurate).sum()),initial_gate_changes=int((frame.initial_pass!=frame.eligible).sum()),
        initial_count_changes=int((frame.initial_count!=frame.observed).sum()),
        eligible=int(frame.eligible.sum()),exact_eligible=int(frame.gate.sum()),
        count_changes=int((frame.observed!=frame['count']).sum()),
        binary_decimal_counts=int((frame['count']!=frame.decimal_count).sum()),
        old_decimal_counts=int((frame.observed!=frame.decimal_count).sum()),
        old_decimal_gates=int((frame.eligible!=frame.decimal_gate).sum()),
        max_old_decimal_diff=max(abs(frame.lower-frame.decimal_lower).max(),
                                 abs(frame.upper-frame.decimal_upper).max()),
        old_decimal_gt_1e3=int(((abs(frame.lower-frame.decimal_lower)>1e-3) |
                                (abs(frame.upper-frame.decimal_upper)>1e-3)).sum()),
        binary_decimal_gates=int((frame.gate!=frame.decimal_gate).sum()),
        display_count_changes=int((frame['count']!=frame.displayed).sum()),
        max_decimal_diff=frame.decimal_diff.max(),
        max_base_diff=abs(frame.base-frame.exact_base).max(),
        max_prob_diff=abs(frame.prob-frame.exact_prob).max(),
        gate_changes=int((frame.eligible!=frame.gate).sum()),
        old_gate_vs_count=int(((frame.observed>=k)!=frame.eligible).sum()),
        exact_gate_vs_count=int(((frame['count']>=k)!=frame.gate).sum()),
        raw_infeasible=int((~frame.raw_feasible).sum()),
        min_gate_distance=abs(frame.prob-job.rule).min(),max_gap=frame.gap.max(),
        gap_gt_1e6=int((frame.gap>1e-6).sum()),max_endpoint_error=frame['diff'].max(),
        endpoint_gt_1e6=int((frame['diff']>1e-6).sum()),endpoint_gt_1e3=int((frame['diff']>1e-3).sum()),
        sample_sha256=job.y_hash,anchor=job.anchor,seed=job.seed,initial_status=job.first,status=job.final)
    for action in ['historic','mode','mode_api','mode_scan','raw_dp','raw_scan','decimal','stress']:
        candidates = ranks.get(action, [])
        if action=='historic' and not frame.accurate.all():
            candidates = []
        out[action] = min(candidates)[-1] if candidates else 0
        out[action+'_width'] = float(min(candidates)[0]) if candidates else None
    shortest = min((x[i+k-1]-x[i],x[i],x[i+k-1]) for i in range(n-k+1))
    out['open_search_width'] = float(shortest[0])
    if 'raw_scan' in ranks:
        width = min(ranks['raw_scan'])[0]
        assert width>=shortest[0]
        out['raw_extra_width'] = float(width-shortest[0])
    assert out['historic']==job.winner
    out['mode_width_ties'] = sum(v[0]==min(ranks['mode'])[0] for v in ranks.get('mode',[]))
    out['archive_check'] = 'no per-fit comparator'
    if job.winner:
        selected = hist[hist.candidate_index==job.winner].iloc[0]
        out['winner_error'] = frame[frame.idx==job.winner]['diff'].iat[0]
        ident = int(job.label[3:])
        if job.label.startswith('app'):
            v = published.loc[ident]
            assert job.law==v.response_id
            assert abs(v.selected_q-selected.target_content)<1.e-12
            assert abs(v.selected_delta-selected.mean_tilt)<1.e-12
            assert max(abs(v.lower-selected.lower),abs(v.upper-selected.upper))<1.e-8
            out['archive_check'] = 'application endpoints and target'
        if ident in examples.index:
            v = examples.loc[ident]
            assert job.law==v.response_id
            assert abs(v.q-selected.target_content)<1.e-12 and abs(v.delta-selected.mean_tilt)<1.e-12
            assert abs(v.ecm_width-(selected.upper-selected.lower))<1.e-8
            if out['archive_check']=='no per-fit comparator':
                out['archive_check']='example width and target'
            else:
                out['archive_check'] += ', example width and target'
        if ident in diag.index:
            v = diag.loc[ident]
            assert abs(v.q-selected.target_content)<1.e-12 and abs(v.delta-selected.mean_tilt)<1.e-12
            out['archive_check'] = ('diagnostic target' if out['archive_check']=='no per-fit comparator'
                                    else out['archive_check']+', diagnostic target')
    print(job.label,out['historic'],out['mode'],out['raw_dp'],out['mode_scan'],out['max_gap'],flush=True)
    return frame,out


def main(path,dest):
    dest.mkdir(parents=True,exist_ok=True)
    output = provenance()
    pub = load(DATA/'application_values.csv').query("method=='ecm'").set_index('job_id')
    ex = load(DATA/'examples.csv').set_index("source_job_id")
    diag = load(DATA/'diagnostic_case_summary.csv').set_index('job_id')
    rows = []
    flips = []
    for j in load(path/'index.csv').itertuples():
        frame, summary = replay(path,j,pub,ex,diag)
        frame.to_csv(path/(j.label+'_exact.csv'),index=False,float_format='%.17g')
        rows.append(summary)
        flips.append(frame.loc[frame.gate!=frame.eligible,
          ['label','idx','q','delta','lower','upper','observed','base','prob','mode_lower','mode_upper',
           'count','exact_base','exact_prob','gap','decimal_lower','decimal_upper','decimal_count']])
    pd.concat(flips).to_csv(dest/'boundary.csv',index=False,float_format='%.17g')
    result = pd.DataFrame(rows)
    result.to_csv(dest/'comparison.csv',index=False,float_format='%.12g')
    (dest/'provenance.json').write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')
    print(result[['attempted','eligible','exact_eligible','count_changes','gate_changes',
                  'binary_decimal_counts','old_decimal_counts','old_decimal_gates',
                  'display_count_changes','raw_infeasible']].sum())


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
