// Stage 8. Independent exact active-face and slice checks.
// No calls to the paper's optimizer, simulation code or prior stage kernels.
#include <gmpxx.h>
#include <algorithm>
#include <cassert>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

using namespace std;
using Q = mpq_class;
using Vec = vector<Q>;
using Hull = pair<Q,Q>;
using Set = set<Hull>;
using Counts = map<string,long>;
Counts counts;
Q q(int n,int d=1) {Q z(n,d); z.canonicalize(); return z;}
Q sq(Q x){return x*x;}
Q clip(Q x,Q a,Q b){return min(b,max(a,x));}
struct Data {
    Vec x;
    int n;
    Q mean;
    explicit Data(Vec a):x(a),n(int(a.size())) {
        assert(is_sorted(x.begin(),x.end()));
        for(const Q& y:x) mean+=y;
        mean/=n;
    }
};
struct Ridge {
    Q t,A,B,a,H,D; // H s - D = h'(s)
    explicit Ridge(Q tt=0,int ratio=1,Q aa=0):t(tt),A(t*ratio/2),B(t/2),a(aa),
        H(A+B),D(2*A*a){}
};
struct Fit {
    Set all;
    Q width;
    void offer(Q L,Q U) {
        Q w=U-L;
        assert(w>0);
        if(all.empty() || w<width) {all.clear(); width=w;}
        if(w==width) all.emplace(L,U);
    }
    Hull first() const {assert(!all.empty()); return *all.begin();}
};

// Independent chart solution. At fixed s sort y_i=s*x_i-x_i^2. Profile v
// out of sum(y_i-v)_++m*v by the top-m weighted sum. Its derivative(s)
// are weighted x values. v at the shortest mode is y_[ceil(m)] descending.
struct Face {Q lo,hi,mn,mx,pivot; bool left,right;};
struct Chart {
    Q m,mean;
    vector<Face> faces;
    Chart(const Data& z,Q mass):m(mass),mean(z.mean){
        set<Q> cuts;
        for(const auto& x:z.x) for(const auto& y:z.x) if(x<y) cuts.insert(x+y);
        assert(!cuts.empty());
        auto build=[&](Q s,Q lo,Q hi,bool left,bool right){
            vector<pair<Q,Q>> ranks;
            for(auto x:z.x) ranks.emplace_back(x*(s-x),x);
            auto take=[&](bool plus,Q& p)->Q{
                sort(ranks.begin(),ranks.end(),[=](const auto& i,const auto& j){
                    return i.first==j.first?(plus?i.second>j.second:i.second<j.second):i.first>j.first;
                });
                Q rem=m,M=0;
                for(auto& v:ranks) {
                    Q w=min(rem,Q(1)); M+=w*v.second; rem-=w;
                    if(rem==0){p=v.second; break;}
                }
                return M;
            };
            Q pivot,tmp;
            Q mn=take(false,pivot),mx=take(true,tmp);
            assert(mn<=mx && sq(2*pivot-s)==sq(2*tmp-s));
            faces.push_back({lo,hi,mn,mx,pivot,left,right});
        };
        Q last=*cuts.begin();
        build(last-1,0,last,true,false);
        for(Q s:cuts) {
            if(s!=last) build((s+last)/2,last,s,false,false);
            build(s,s,s,false,false); last=s;
        }
        build(last+1,last,0,false,true);
    }
    // Query a closed tilt band. effective=true applies the band to the
    // empirical mean, leaving nominal input unconstrained.
    Fit solve(const Ridge& p,Q dl,Q du,bool effective=false) const {
        Fit out;
        Q scale=effective?m:Q(m+p.t);
        Q low=scale*(mean+dl),high=scale*(mean+du);
        for(const auto &f:faces) {
            Q s=2*f.pivot;
            if(effective || p.H==0) {
                if(f.mx<low || f.mn>high) continue;
                if(!f.left && s<f.lo) s=f.lo;
                if(!f.right && s>f.hi) s=f.hi;
            } else {
                Q a=(low+p.D-f.mx)/p.H,b=(high+p.D-f.mn)/p.H;
                if(!f.left && f.lo>a) a=f.lo;
                if(!f.right && f.hi<b) b=f.hi;
                if(a>b) continue;
                s=clip(s,a,b);
            }
            Q other=s-f.pivot;
            out.offer(min(other,f.pivot),max(other,f.pivot));
        }
        return out;
    }
};

// Primal solution by rank slices. Include knot extensions to unseen values.
// Degenerate atoms with multiplicity >= m are outside the validation scope.
struct Block {Q L,U,mn,mx; int first,last;};
struct Slices {
    const Data& z;
    Q m;
    vector<Block> pieces;
    Slices(const Data& d,Q mass):z(d),m(mass){
        set<Q> knots;
        for(int i=0;i<=z.n;i++) {
            if(i+m<=z.n) knots.insert(i);
            if(i>=m) knots.insert(i-m);
        }
        auto support=[&](Q t) {
            int i=z.n,j=-1; Q M=0;
            for(int r=0;r<z.n;r++) {
                Q w=min(Q(r+1),Q(t+m))-max(Q(r),t);
                if(w>0){i=min(i,r); j=r; M+=w*z.x[r];}
            }
            return Block{z.x[i],z.x[j],M,M,t==i?i:-1,t+m==j+1?j:-1};
        };
        Q prev=0,prevM=0;
        for(auto t:knots) {
            auto row=support(t);
            if(t>prev){
                auto mid=support((t+prev)/2);
                mid.mn=prevM; mid.mx=row.mn;
                assert(mid.first<0 && mid.last<0);
                pieces.push_back(mid);
            }
            pieces.push_back(row); prev=t; prevM=row.mn;
        }
    }
    Fit solve(const Ridge& p,Q dl,Q du) const {
        Fit out;
        Q d1=(m+p.t)*(z.mean+dl)+p.D, d2=(m+p.t)*(z.mean+du)+p.D;
        for(auto &w:pieces){
            Q L=w.L,U=w.U;
            Q excess=w.mn+p.H*(L+U)-d2;
            Q deficit=d1-w.mx-p.H*(L+U);
            if(excess>0){
                if(w.first<0 || p.H==0) continue;
                L-=excess/p.H;
                if(w.first>0 && L<z.x[w.first-1])continue;
            }
            if(deficit>0){
                if(w.last<0 || p.H==0)continue;
                U+=deficit/p.H;
                if(w.last<z.n-1 && U>z.x[w.last+1])continue;
            }
            out.offer(L,U);
        }
        return out;
    }
};

// Reconstruct all endpoint allocations from the returned roots alone.
// Verify the raw criterion against a support-plane dual lower bound.
void certificate(const Data& z,Q mass,const Ridge& p,Hull I,Q dl,Q du) {
    Q l=mass+p.t;
    assert(l<z.n);
    auto [L,U]=I; Q s=L+U;
    Q M=0,V=0; int inside=0,left=0,right=0;
    Q loss=0;
    for(auto x:z.x){
        if(x>L && x<U){M+=x; V+=x*x; inside++;}
        if(x==L)left++;
        if(x==U)right++;
        Q r=(x-L)*(x-U);
        loss+=r*(l/z.n-(r<0?1:0));
    }
    Q spare=mass-inside;
    assert(0<=spare && spare<=left+right);
    Q minM=M+spare*U-min(spare,Q(left))*(U-L);
    Q maxM=M+spare*L+min(spare,Q(right))*(U-L);
    Q score=p.H*s-p.D;
    Q best=clip(l*z.mean-score,minM,maxM);
    best=clip(best,l*(z.mean+dl)-score,l*(z.mean+du)-score);
    Q wU=(best-M-spare*L)/(U-L), wL=spare-wU;
    assert(0<=wU && wU<=right && 0<=wL && wL<=left);
    M+=wL*L+wU*U;
    V+=wL*L*L+wU*U*U;
    Q d=(M+score)/l-z.mean;
    assert(dl<=d && d<=du);
    Q J=loss-l*d*(s-2*z.mean)+(p.A*sq(s-2*p.a)+p.B*sq(U-L))/2;
    Q dual=2*l*d*z.mean-V+2*p.A*sq(p.a);
    for(auto x:z.x)dual+=l*sq(x)/z.n;
    if(p.H!=0) dual-=sq(M-l*(z.mean+d)-p.D)/(2*p.H);
    else assert(M==l*(z.mean+d));
    assert(J==dual && M+score==l*(z.mean+d));
    counts["certified intervals"]++;
    if(left<2 && right<2){
        int n=left+inside+right;
        assert(mass<=n && n<=mass+2);
        if(mass+2==n) counts["closed excess two"]++;
    }
}

// Compare all width ties before breaking them by smallest lower endpoint.
Fit check(const Slices& S,const Chart& C,const Ridge& p,Q lo,Q hi) {
    auto A=S.solve(p,lo,hi);
    auto B=C.solve(p,lo,hi);
    assert(!A.all.empty() && A.all==B.all);
    for(auto I:A.all){
        certificate(S.z,S.m,p,I,lo,hi);
        if(adjacent_find(S.z.x.begin(),S.z.x.end())==S.z.x.end()){
            int n=0;
            for(auto x:S.z.x)n+=I.first<=x && x<=I.second;
            assert(Q(n)<S.m+2);
        }
    }
    if(A.all.size()>1) counts["tied optimizer sets"]++;
    counts["slice vs chart"]++;
    return A;
}

Vec subset(int mask){
    Vec x;
    for(int i=0;i<9;i++) if((mask>>i)&1) x.push_back(i-4);
    return x;
}
void fixtures(){
    cout<<setprecision(17)<<"x\tk\tb\tmethod\tL\tU\n";
    int id=0;
    for(int mask=0;mask<512;mask++) {
        auto x=subset(mask); int n=int(x.size());
        if(n<4 || n>8 || mask%3) continue;
        Data z(x);
        int k=2+(id*7)%(n-2);
        for(Q b:Vec{0,q(id%8+1,8)}) for(char method:string("GMC")){
            Ridge p(q(1,4),method=='C'?4:1);
            Q m=Q(k)-(method=='G'?p.t:Q(0));
            auto I=check(Slices(z,m),Chart(z,m),p,-b,b).first();
            for(int j=0;j<n;j++)cout<<(j?",":"")<<x[j];
            cout<<'\t'<<k<<'\t'<<b.get_d()<<'\t'<<method<<'\t'
                <<I.first.get_d()<<'\t'<<I.second.get_d()<<'\n';
        }
        id++;
    }
}
void audit();
int main(int argc,char**){
    if(argc>1)fixtures();else audit();
}

// At every integer mass knot, inspect each face corner including
// non-tight endpoint extensions and a point on each unbounded side.
void extensions(const Data& z,int k,const Slices& S,const Chart& C,const Ridge& p) {
    for(int j=0;j<=z.n-k;j++) {
        int r=j+k-1;
        Q delta=S.pieces[2*j].mn/k-z.mean;
        Q a=z.x[j], b=z.x[r];
        Q lower=j?z.x[j-1]:Q(a-12345);
        Q upper=r+1<z.n?z.x[r+1]:Q(b+12345);
        for(Q L:Vec{lower,a}) for(Q U:Vec{b,upper}) {
            if(L==a && U==b) continue;
            Q d=(k*delta+p.H*(L+U)-p.D-p.t*z.mean)/(k+p.t);
            certificate(z,k,p,{L,U},d,d);
            auto alt=C.solve(p,d,d).first();
            assert(alt.first+alt.second==L+U);
            assert(alt.second-alt.first<=U-L);
            assert(alt.first<=a && b<=alt.second);
            if(L==a || U==b)assert(alt==Hull(L,U));
            counts["extended knot modes"]++;
        }
    }
}
// Translate effective bands to two input limits including sum ranges.
// Infinite outer extensions are truncated beyond their tight representatives.
// This tests minimum widths and all winners, not unbounded nonwinning modes.
Hull inputs(const Slices& S,const Ridge& p,Q b){
    Q low=0,high=0;
    bool first=true;
    for(const auto& w:S.pieces){
        Q u=max(w.mn,Q(S.m*(S.z.mean-b)));
        Q v=min(w.mx,Q(S.m*(S.z.mean+b)));
        if(u>v)continue;
        Q l=w.L,r=w.U;
        if(w.first==0)l-=12345;
        else if(w.first>0)l=S.z.x[w.first-1];
        if(w.last==S.z.n-1)r+=12345;
        else if(w.last>=0)r=S.z.x[w.last+1];
        Q left=(u+p.H*(l+w.U)-p.D)/(S.m+p.t)-S.z.mean;
        Q right=(v+p.H*(w.L+r)-p.D)/(S.m+p.t)-S.z.mean;
        if(first || low>left)low=left;
        if(first || high<right)high=right;
        first=false;
    }
    assert(!first);
    return {low,high};
}
void grid(const Data& z,int k) {
    Chart C(z,k); Slices S(z,k); Ridge flat;
    set<Q> dset{0}, bset{0};
    map<Q,int> events;
    for(auto w:S.pieces){
        Q dl=w.mn/k-z.mean,du=w.mx/k-z.mean;
        if(w.mn==w.mx) events[abs(dl)]++;
        for(int j=0;j<4;j++) dset.insert(dl+(du-dl)*j/4);
    }
    for(auto ev:events) if(ev.second>1) counts["simultaneous knot thresholds"]++;
    map<Q,Fit> pts,bands;
    for(auto d:dset) {
        bset.insert(abs(d));
        pts[d]=check(S,C,flat,d,d);
        assert(pts[d].all.size()==1);
    }
    for(auto b:bset) bands[b]=check(S,C,flat,-b,b);
    counts["empirical targets"]+=int(pts.size());
    counts["empirical bands"]+=int(bands.size());
    for(Q t:Vec{q(1,4),q(99,100),q(101,100)}) {
        if(k-t>1) {
            Chart G(z,k-t); Slices SG(z,k-t); Ridge p(t);
            for(auto b:bset){
                auto answer=check(SG,G,p,-b,b);
                if(t<1){
                    for(auto I:answer.all){
                        int n=0;
                        for(auto x:z.x) n+=I.first<=x && x<=I.second;
                        assert(n>=k);
                    }
                }
            }
            // Test the noninteger knot grid in its own coordinates.
            for(auto w:SG.pieces)for(int j=0;j<(w.mn==w.mx?1:3);j++){
                Q M=w.mn+(w.mx-w.mn)*(j+1)/4;
                Q d=(M+p.H*(w.L+w.U)-p.D)/k-z.mean;
                auto I=check(SG,G,p,d,d).first();
                assert(I==Hull(w.L,w.U));
                counts["fractional mass checks"]++;
            }
        }
        if(k+t>=z.n) continue;
        for(int ratio:{1,4}){
            Ridge p(t,ratio);
            for(const auto& [delta,E]:pts) {
                auto I=E.first();
                Q s=I.first+I.second;
                Q d=(k*delta+p.H*s-p.D-t*z.mean)/(k+t);
                Fit mode=check(S,C,p,d,d);
                assert(mode.all==E.all);
                Q back=((k+t)*(z.mean+d)-p.H*s+p.D)/k-z.mean;
                assert(back==delta);
                counts["reindexed point checks"]++;
            }
            for(const auto& [b,E]:bands){
                Fit R=C.solve(p,-b,b,true);
                assert(E.all==R.all);
                auto [lo,hi]=inputs(S,p,b);
                auto byinput=C.solve(p,lo,hi);
                assert(byinput.all==E.all);
                auto nominal=check(S,C,p,-b,b);
                if(nominal.first()!=R.first()) counts["nominal endpoint changes"]++;
                counts["reindexed band checks"]++;
            }
            if(t==q(1,4)) extensions(z,k,S,C,p);
        }
    }
    counts["sample-mass pairs"]++;
}

void affine_checks(const Data& z,int k) {
    for(Q c:Vec{-3,1,q(5,4)}) {
        Q a=q(5,3),b=q(2,5),shift=13;
        Q omega=q(3,2),lambda=q(3,8);
        Q omega2=omega/sq(c),lambda2=lambda/sq(c);
        Vec y;
        for(auto x:z.x)y.push_back(shift+c*x);
        sort(y.begin(),y.end());
        Data t(y);
        for(int ratio:{1,4}) {
            Ridge p(lambda/omega,ratio,a),P(lambda2/omega2,ratio,shift+c*a);
            for(Q m:Vec{Q(k),Q(k)-p.t}){
                auto A=check(Slices(z,m),Chart(z,m),p,-b,b);
                Q B=abs(c)*b;
                auto Z=check(Slices(t,m),Chart(t,m),P,-B,B);
                Set trans;
                for(auto [L,U]:A.all){
                    if(c<0)swap(L,U);
                    trans.emplace(shift+c*L,shift+c*U);
                }
                assert(Z.all==trans);
                counts["affine set checks"]++;
            }
        }
    }
}

void scope(){
    // Duplicated observations with mass strictly above multiplicity.
    // Large scales, near-coincidences and unbounded Gaussian excursions.
    for(auto x:vector<Vec>{{-1,0,0,2,4,7},{0,0,1,1,2,2},
                            {-1,0,q(1,1000000000),1,q(1000000001,1000000000)},
                            {-1000000000,0,1,2,1000000000}}){
        Data z(x); int k=3;
        for(int a:{0,1000000})for(int ratio:{1,4}) {
            Ridge p(q(1,4),ratio,a);
            for(Q m:Vec{k,Q(k)-p.t}){
                Chart C(z,m); Slices S(z,m);
                for(Q b:Vec{0,q(1,8),12}) {
                    check(S,C,p,-b,b);
                    counts["separate scope bands"]++;
                }
            }
        }
    }
    // Exact singleton infimum, excluded from the distinct-root solver.
    Data dup({0,0,0,1});
    Slices D(dup,2);
    assert(D.pieces[0].L==0 && D.pieces[0].U==0);
    // Plan counterexample at unchanged inputs.
    Data z({10,11,12,13});
    Ridge p(q(1,4));
    auto E=check(Slices(z,2),Chart(z,2),Ridge(),0,0).first();
    assert(E==Hull(11,12));
    Q d=q(23,18);
    assert(check(Slices(z,2),Chart(z,2),p,d,d).first()==E);
    for(Q m:Vec{2,q(7,4)}){
        auto I=check(Slices(z,m),Chart(z,m),p,0,0).first();
        assert(I!=E);
        cout<<"counterexample mass "<<m<<"  ["<<I.first<<","<<I.second<<"]\n";
    }
}
void audit(){
    scope();
    for(int mask=0;mask<512;mask++){
        auto x=subset(mask);
        int n=int(x.size());
        if(n<4 || n>8)continue;
        Data z(x);
        for(int k=2;k<n;k++){
            grid(z,k);
            if(mask%17==0) affine_checks(z,k);
        }
        counts["distinct samples"]++;
    }
    for(auto &row:counts)cout<<row.first<<"\t"<<row.second<<"\n";
    cout<<"all exact comparisons passed\n";
}
