"""Supplemental diagnostic of where bootstrap gains and additional width arise."""
from run import *
def run(cache,out):
    assert (cache/'config').read_text()==signature()
    rows=[]
    for h,label in enumerate(LAWS,1):
        for n in (500,5000):
            records=[]
            for start in range(0,2000,25):
                f=cache/f"412_{h}_{n}_{start}_{start+25}.pkl"
                data=f.read_bytes()
                assert sha(data)==f.with_suffix(".sha").read_text()
                records.extend(r for r in pickle.loads(data)[2] if r['budget']==10 and r['method'] in ('boot','common'))
            t=pd.DataFrame(records)
            a,b=[t[t.method==m].set_index('rep') for m in ('common','boot')]
            assert a.index.equals(b.index) and (a['clip']<=b['clip']).all()
            group=np.select([a['clip']==1,b['clip']==1],['both','new'],'neither')
            for g in ('both','new','neither'):
                take=group==g
                change=(b.joint-a.joint)[take]
                extra=(b.width-a.width)[take]
                rows.append(dict(law=label,n=n,clipped=g,N=len(change),gains=int((change>0).sum()),
                    losses=int((change<0).sum()),contribution=change.sum()/2000,
                    mean_extra=extra.mean(),width_contribution=extra.sum()/2000))
    table=pd.DataFrame(rows)
    table.to_csv(out/'clipping.csv',index=False,float_format='%.10g')
    print(table.to_string(index=False))
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else D)
