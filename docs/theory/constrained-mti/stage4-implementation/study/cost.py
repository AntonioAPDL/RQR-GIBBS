"""Additional descriptive costs on the unmodified paired draws. No tuning."""
from run import *
from summarize import contrasts

def report(cache,out):
    assert (cache/"config").read_text()==signature()
    costs, floors=[],[]
    for stream,size in ((411,500),(412,2000)):
        for h,label in enumerate(LAWS,1):
            law=DISTS[label]
            for n in (500,5000):
                data=[]
                for start in range(0,size,25):
                    job=stream,h,n,start,start+25
                    file=cache/('_'.join(map(str,job))+'.pkl')
                    raw=file.read_bytes()
                    assert sha(raw)==file.with_suffix('.sha').read_text()
                    sign,old,rows=pickle.loads(raw)
                    assert old==job and sign==signature()
                    data.extend(rows)
                df=pd.DataFrame(data)
                for budget,g in df.groupby('budget'):
                    key=dict(stream=stream,law=label,n=n,eta=budget/100)
                    fits={m:v.set_index('rep') for m,v in g.groupby('method')}
                    path=fits.pop('path')
                    a=fits['raw']
                    for m,f in fits.items():
                        z=contrasts(f,a.iloc[:len(f)])
                        z.pop('switched') # ranks differ for pooling
                        costs.append(dict(**key,method=m,N=len(f),**z))
                    # Leave all rows except the floor hits alone. Reconstruct
                    # each pilot from its exact primary seed, then remove T0.
                    boot=fits['boot']
                    alt=boot.copy()
                    e=law.sd*(budget/100)
                    hits=path[path.floor==1]
                    for i,t in hits.raw_t.items():
                        assert 0<t<=T0
                        u=np.random.default_rng([31071963,stream,h,n,int(i)]).random(n)
                        s=Scan(law.q(u),K[n])
                        v=float(np.std(score(s,s.select(e))))
                        assert refit(s,e,v)[0]==(boot.at[i,'first'],boot.at[i,'last'])
                        (l,r),*_=refit(s,e,v,t)
                        p=np.sort(u)
                        mass=p[r]-p[l]
                        moment=law.m(s.x[[l,r]])
                        d=(moment[1]-moment[0])/mass-law.mu
                        alt.loc[i,['first','last','width','joint']]=[
                            l,r,(s.x[r]-s.x[l])/law.sd,int(mass>=C and abs(d)<=e)]
                    assert (boot.width>=alt.width).all()
                    floors.append(dict(**key,N=len(boot),active=len(hits),
                                      **contrasts(boot,alt)))
    for name,rows in (('raw_cost',costs),('floor',floors)):
        table=pd.DataFrame(rows)
        table.to_csv(out/(name+'.csv'),index=False,float_format='%.10g')
        if name=='floor':
            print(table.query('stream==412 and eta==.1').to_string(index=False))

if __name__=='__main__':
    report(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else D)
