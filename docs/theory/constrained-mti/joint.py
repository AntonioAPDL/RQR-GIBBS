"""Full-data simultaneous bounds. Known finite support [A,B], continuous iid data.
Uses binary64 for beta quantiles and widths. Target c in [.5,1)."""
import numpy as np
from scipy.stats import beta
from scan import required

def joint(y,A,B,eps,c='.9',alpha=.05,mode='all',anchors=True):
    # Rows are independent replications. eps is in original response units.
    x=np.sort(np.atleast_2d(np.asarray(y,float)),axis=1)
    N,n=x.shape
    if not(np.isfinite([A,B,eps,alpha]).all() and A<B and eps>=0 and 0<alpha<1
           and np.isfinite(x).all() and np.all((A<=x)&(x<=B)) and n>=2
           and np.all(np.diff(x)>0) and mode in ('all','k')):
        raise ValueError('Check sample, known bounds, alpha, eps, or mode.')
    k=required(n,c,str(1-alpha*.5))
    L=np.full(N,float(A));U=np.full(N,float(B));cap=np.zeros(N)
    size=np.full(N,n);fallback=np.ones(N,bool)
    if k is None:return L,U,cap,size,fallback,k
    K=n-k+1
    i=np.arange(1,K+1)
    tails=beta.isf(.3*alpha/(2*K),i,n-i+1)
    eta=np.sqrt(np.log(2/(.2*alpha))/(2*n))
    m=x.mean(1,keepdims=True);R=B-A
    lo=np.maximum(A,m-R*eta);hi=np.minimum(B,m+R*eta)
    s=np.c_[np.zeros(N),np.cumsum(x,axis=1)]
    rows=np.arange(N)
    for j in range(k,n+1 if mode=='all' else k+1):
        t=n-j+1
        a=x[:,:t];b=x[:,j-1:]
        left=tails[:t];right=left[::-1]
        if anchors:
            a=np.c_[a,np.full(N,A),a[:,-1]]
            b=np.c_[b,b[:,0],np.full(N,B)]
            left=np.r_[left,0,left[-1]]
            right=np.r_[right,right[0],0]
        up=np.minimum(left*(b-A),left/(1-left)*(hi-A))
        down=np.minimum(right*(B-a),right/(1-right)*(B-lo))
        gap=abs((s[:,j:]-s[:,:-j])/j-m)
        if anchors: gap=np.c_[gap,gap[:,0],gap[:,-1]]
        dkw=gap+eta*(R+2*(1-float(c))/float(c)*(b-a))
        bound=np.minimum(np.minimum(np.maximum(up,down),dkw),(1-float(c))*R)
        w=np.where(bound<=eps,b-a,np.inf)
        idx=w.argmin(1); ix=(rows,idx)
        hit=w[ix]<U-L
        L[hit]=a[ix][hit]; U[hit]=b[ix][hit]
        size[hit]=j;cap[hit]=bound[ix][hit];fallback[hit]=False
    return L,U,cap,size,fallback,k

if __name__=='__main__':
    import csv,sys
    anchors="--blocks-only" not in sys.argv
    from scipy.special import betainc
    rng=np.random.default_rng(8902)
    with open('joint.csv' if anchors else 'blocks.csv','w') as file:
        writer=csv.writer(file)
        writer.writerow('a b n eps k method mean_width mean_gap mean_cap joint_success fallback mean_count'.split())
        for n in (100,200,500):
            for a,b in [(1,5),(2,5),(4,4)]:
                x=np.sort(rng.beta(a,b,(5000,n)))
                k0=required(n,'.90','.95')
                i=np.argmin(x[:,k0-1:]-x[:,:n-k0+1],axis=1)
                for eps in (.05,.025):
                    l,u,cap,count,fb,k=joint(x,0,1,eps,anchors=anchors)
                    assert ((l<=u)&(cap<=eps)&(count>=k)).all()
                    def record(name,l,u):
                        v=betainc(a,b,u)-betainc(a,b,l)
                        gap=abs((betainc(a+1,b,u)-betainc(a+1,b,l))/v-1)*a/(a+b)
                        success=(v>=.9)&(gap<=eps)
                        if name=='joint':
                            assert success.mean()>.93
                            assert (((x>=l[:,None])&(x<=u[:,None])).sum(1)==count).all()
                        f=name=='joint'
                        writer.writerow([a,b,n,eps,k if f else k0,name,(u-l).mean(),gap.mean(),cap.mean() if f else '',success.mean(),fb.mean() if f else '',count.mean() if f else k0])
                    record('joint',l,u)
                    record('content',x[np.arange(len(i)),i],x[np.arange(len(i)),i+k0-1])
