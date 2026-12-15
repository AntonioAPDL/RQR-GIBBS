import numpy as np,pandas as pd
from scipy import stats as st
from scipy.special import ndtr,ndtri
from scipy.optimize import brentq
from scipy.integrate import quad
rng=np.random.default_rng(230912)
laws=dict(normal=st.norm(),student_t3=st.t(3),exponential=st.expon(),asym_laplace_tau010=st.laplace_asymmetric(1/3),two_piece_normal_1_12=None,beta18=st.beta(1,8),gamma05=st.gamma(.5),lognormal_hard=st.lognorm(1.25),lognormal_sd150=st.lognorm(1.5),invgauss_shape025=st.invgauss(4,scale=.25),lomax_shape350=st.lomax(3.5),weibull_shape050=st.weibull_min(.5))
data=pd.read_csv('population_content_references.csv')
rows=[]; sims=[]
for law,f in laws.items():
    if f is None:
        mu=11*np.sqrt(2/np.pi);sd=np.sqrt(133-mu**2)
        def Q(u):return np.where(u<1/13,ndtri(6.5*u),12*ndtri(.5+(13*u-1)/24))
        def F(x):return np.where(x<0,ndtr(x)/6.5,(1+24*(ndtr(x/12)-.5))/13)
    else:
        mu,sd=f.mean(),f.std()
        Q=f.ppf;F=f.cdf
    for v in data[data.dgp_id==law].itertuples():
        c=round(v.content,2)
        def w(u):return (Q(u+c)-Q(u))/sd
        def M(t):
            if t<=0:return 0.
            if t>=1:return mu
            x=Q(t)
            if law=='normal':return -st.norm.pdf(x)
            if law=='student_t3':return -((3+x*x)/2)*f.pdf(x)
            if law=='exponential':return t-x*(1-t)
            if law=='beta18':return mu*t-8/9*x*(1-t)
            if law=='asym_laplace_tau010':return t*(x-1/3) if t<=.1 else mu-(1-t)*(x+3)
            if f is None:return -2/13*st.norm.pdf(x) if x<0 else mu-288/13*st.norm.pdf(x/12)
            if law=='gamma05':return mu*st.gamma.cdf(x,1.5)
            if law.startswith('lognormal'):return mu*ndtr(ndtri(t)-f.args[0])
            if law=='invgauss_shape025':return ndtr(.5*(x-1)/np.sqrt(x))-np.exp(.5)*ndtr(-.5*(x+1)/np.sqrt(x))
            if law=='lomax_shape350':return mu-(1-t)*(x+(1+x)/2.5)
            if law=='weibull_shape050':return mu*st.gamma.cdf(np.sqrt(x),3)
            raise ValueError
        def D(u):return ((M(u+c)-M(u))/c-mu)/sd
        u0=v.lower_probability
        assert abs(w(u0)-v.width)<1.e-5 and abs(D(u0)-v.mean_tilt)<1.e-5,(law,c,D(u0),v.mean_tilt)
        for e in (0,.05,.10,.15,.20,.30):
            u=u0 if abs(v.mean_tilt)<=e else brentq(lambda u:D(u)+e,u0,(1-c)*(1-1e-10),xtol=5e-15)
            rows.append([law,c,e,u,w(u),v.width,v.mean_tilt])
    print(law,flush=True)
    for n,g in pd.read_csv('design.csv').groupby('n'):
        y=np.sort(f.rvs(size=(4000,n),random_state=rng) if f else Q(rng.random((4000,n))))
        for v in g.itertuples():
            def block(k,border=False):
                if k>n:return np.full(len(y),np.inf),np.zeros(len(y))
                a=y[:,:n-k+1];b=y[:,k-1:]
                width=(b-a)/sd
                if border:
                    H=ndtr((b-mu)/(4*sd))-ndtr((a-mu)/(4*sd))
                    width=np.where(H+k>=v.r,width,np.inf)
                i=np.arange(len(y)),width.argmin(1)
                return width[i],F(b[i])-F(a[i])
            ws,ps=block(v.k)
            h=int(v.r)
            wl,pl=block(h,True);wr,pr=block(h+1)
            wd=np.minimum(wl,wr);pd0=np.where(wl<=wr,pl,pr);ok=np.isfinite(wd)
            gap=(wd-ws)[ok]
            sims.append([law,n,v.c,ws.mean(),ws.std(ddof=1)/np.sqrt(len(ws)),(ps>=v.c).mean(),ok.mean(),(ok&(pd0>=v.c)).mean(),np.mean(wd!=ws),gap.mean() if ok.any() else np.nan,gap.std(ddof=1)/np.sqrt(ok.sum()) if ok.sum()>1 else np.nan])
    pd.DataFrame(rows,columns='law c eps start width sh tilt'.split()).to_csv('curves.csv',index=False)
    pd.DataFrame(sims,columns='law n c scan se attain dpreturn dpattain different gap se_gap'.split()).to_csv('blocks.csv',index=False)
