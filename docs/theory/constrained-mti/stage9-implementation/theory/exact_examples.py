"""Small exact examples. All inputs are integers or fractions."""
from fractions import Fraction as F
from itertools import accumulate, combinations
from bisect import bisect_left

A=F(1,2)
B=F(1,8)
t,H=2*B,A+B

def clip(x,lo,hi):
    return min(max(lo,x),hi)

def key(y):
    return (y[1]-y[0],y[0])

def solve(x,k,b,e):
    x=list(map(F,x))
    b,e=map(F,(b,e))
    n=len(x)
    p=list(accumulate(x,initial=F(0)))
    mu=p[-1]/n
    J=n-k
    assert 0<=b<=e and k>1 and J>0 and all(x[i]<x[i+k-1] for i in range(J+1))
    d=[(p[i+k]-p[i])/k-mu for i in range(J+1)]
    ss=[x[i]+x[i+k]-2*mu for i in range(J)]
    def interval(i):
        return x[i],x[i+k-1]
    def point(h):
        j=bisect_left(d,h)
        return interval(j) if d[j]==h else (x[j-1],x[j+k-1])
    def winner(h,r):
        assert h<=r
        h,r=max(h,d[0]),min(r,d[-1])
        return min([point(h),point(r)]+[interval(i) for i in range(J+1) if h<d[i]<r],key=key)
    def edge(a):
        y=(k+t)*a
        for j,v in enumerate(ss):
            z=(y-H*v)/k
            if z<=d[j+1]:
                return max(d[j],z)
        return d[-1]
    def extension(h):
        L,U=point(h)
        f=(k*h+H*(L+U-2*mu))
        excess=(f-clip(f,-(k+t)*b,(k+t)*b))/H
        return L-max(excess,0),U-min(excess,0)
    def onset(r,sgn):
        if not d[0]<=sgn*r<=d[-1]: return None
        i=bisect_left(d,sgn*r)
        if d[i]==sgn*r and sgn<0:i+=1
        return (k*r+sgn*H*ss[i-1])/(k+t)
    def entry(r):
        return max([F(0),min(h for h in (onset(r,-1),onset(r,1)) if h is not None)])
    l,r=edge(-b),edge(b)
    R=max(-l,r)
    R1=b+(t*b+H*abs(sum(winner(-b,b))-2*mu))/k
    nominal=winner(-b,b)
    direct=winner(-min(e,R),min(e,R))
    fast=winner(-min(e,R1),min(e,R1))
    full=winner(-R,R)
    signed=winner(l,r)
    corners=[extension(l),extension(r)]
    C=min(corners+[interval(i) for i in range(J+1) if l<d[i]<r],key=key)
    width=lambda I:key(I)[0]
    D=max(-d[0],d[-1])
    M=max(abs(sum(interval(i))-2*mu) for i in (0,J))
    assert clip(((k+t)*b-H*M)/k,0,D)<=R<=clip(((k+t)*b+H*M)/k,0,D)
    assert width(full)<=width(signed)<=width(C)
    assert all((abs(a)<=R)==(entry(abs(a))<=b) for a in d)
    q=min((g for g in (F(0),*map(abs,d)) if g<=e and winner(-g,g)==direct))
    assert entry(q)<=b
    return dict(l=l,r=r,R=R,R1=R1,full=full,signed=signed,C=C,T=direct,fast=fast,E=nominal,
        q=q,entry=entry(q),side=width(signed)-width(full),cut=width(C)-width(signed),
        gap=width(direct)-width(C),B=min(width(y) for y in corners))

def examples():
    examples9=[
        ((0,1,2),2,F(1,2),1,F(1,2),(0,1),(0,F(9,5)),0,F(4,5)),
        ((0,1,3),2,F(1,2),1,F(2,3),(1,3),(0,3),1,0),
        ((0,1,4),2,1,1,F(7,6),(1,4),(0,F(52,15)),0,F(37,15)),
        ((0,1,7),2,2,2,F(13,6),(1,7),(0,F(76,15)),0,F(61,15)),
        ((0,1,2,5),2,2,2,F(3,2),(0,1),(1,2),0,0),
        ((0,1,8,11,13,14,15,17),7,F(6,5),2,F(79,56),(0,15),(F(87,100),17),1,F(13,100)),
        ((0,1,9,10,11,13),4,0,1,F(5,12),(1,11),(1,11),0,0)
    ]
    for x,k,b,e,R,T,C,side,cut in examples9:
        y=solve(x,k,b,e)
        assert (R,T,C,side,cut)==tuple(y[i] for i in ('R','T','C','side','cut'))
        print(x,'R',y['R'],'S−W',y['side'],'V−S',y['cut'],'T−V',y['gap'])
    assert y['E']==(0,11)
    x=(0,1,2,5,6)
    z=solve(x,3,F(23,15),3)
    zr=solve([-v for v in x[::-1]],3,F(23,15),3)
    assert z['R']==zr['R']==F(553,360)
    assert z['R1']==F(157,90) and zr['R1']==F(389,180)
    assert key(z['fast'])[0]==4 and key(zr['fast'])[0]==2
    x=(-200,-101,-100,-99,96,98,100,102,104)
    z=solve(x,3,95,120)
    assert z['l']==-100 and z['r']==98 and z['R']==100
    assert [sum(x[j:j+3])//3 for j in (4,5)]==[98,100]
    for m in (19,20,25,100,1000,10**6):
        x=(0,1,2,3,4,5,7*m-15)
        z=solve(x,4,m,m)
        assert z['R']==m-F(7,2) and z['T']==(2,5)
        assert z['C']==(2,F(8*m-122,5))
    print('All deterministic examples passed.')

if __name__=='__main__':examples()
