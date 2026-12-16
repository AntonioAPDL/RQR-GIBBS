// Stage 9. GMP rational audit of the centered rule and its empirical substitutes.
// Stage 8 helpers only. The study solvers are never called.
#include "active_faces.hpp"

Q sum(Hull I){return I.first+I.second;}
struct Sample {
    const Data &z;
    int k;
    Chart C;
    Slices S;
    Ridge p;
    Sample(const Data& data,int count):z(data),k(count),C(z,k),S(z,k),p(q(1,4),4,z.mean){}
    Q displacement(Q d) const {
        Hull F=C.solve(p,d,d).first();
        return ((k+p.t)*d-p.H*(sum(F)-2*z.mean))/k;
    }
    Q one_step(Q b,Hull I) const {
        return b+(p.t*b+p.H*abs(sum(I)-2*z.mean))/k;
    }
    Hull empirical(Q b) const {return C.solve(Ridge(),-b,b).first();}
};
void fixtures(){
    cout<<setprecision(17)<<"x\tk\tb\te\tL\tU\tdm\tdp\tTL\tTU\tT1L\tT1U\n";
    int id=0;
    for(int mask=0;mask<512;mask++){
        auto x=subset(mask);
        int n=int(x.size());
        if(n<4 || n>8)continue;
        Data z(x);
        for(int k=2;k<n;k++){
            Sample s(z,k);
            auto emit=[&](Q b,Q e){
                Hull v=s.C.solve(s.p,-b,b).first();
                Q dm=s.displacement(-b),dp=s.displacement(b),r=max(abs(dm),abs(dp));
                Hull T=s.empirical(min(r,e));
                Hull T1=s.empirical(min(s.one_step(b,s.empirical(b)),e));
                for(int j=0;j<n;j++)cout<<(j?",":"")<<x[j];
                cout<<'\t'<<k;
                for(Q val:Vec{b,e,v.first,v.second,dm,dp,T.first,T.second,T1.first,T1.second})
                    cout<<'\t'<<val.get_d();
                cout<<"\n";
            };
            Q b=q((id*19+mask)%17,16);
            if(id%3!=0)emit(b,b+q(id%5,8));
            if(id%3==0)emit(0,q((id/2)%6,8));
            id++;
        }
    }
}

// Reachable displacement at fixed nominal tilt, scanning blocks and
// interpolated segments. A block can slide its sum over the adjoining gaps.
Q signed_edge(const Sample& s, Q d){
    const auto& z=s.z;
    Q m=s.k,H=s.p.H,y=(m+s.p.t)*d;
    set<Q> answers;
    for(const auto& w:s.S.pieces){
        Q L=w.L,U=w.U;
        if(w.first<0){
            Q M=m*z.mean+y-H*(L+U-2*z.mean);
            if(w.mn<=M && M<=w.mx)answers.insert(M/m-z.mean);
        } else {
            Q d0=w.mn/m-z.mean;
            Q a=2*z.mean+(y-m*d0)/H;
            if(w.first>0 && a<z.x[w.first-1]+U)continue;
            if(w.last+1<z.n && a>L+z.x[w.last+1])continue;
            answers.insert(d0);
            if((w.first==0 && a<L+U)||(w.last==z.n-1 && a>L+U))
                counts["outer ray edges"]++;
        }
    }
    assert(answers.size()==1 && *answers.begin()==s.displacement(d));
    counts["independent signed edges"]++;
    return *answers.begin();
}
// Minimum over a closed band from the cut edges and strictly inside blocks.
// At each edge form a tight hull, then intersect allowed sums with the
// neighboring gaps of a block. The nearest sum gives the least width.
Fit cut_edge(const Sample& s,Q b,Q delta) {
    const Data& z=s.z;
    const int k=s.k;
    const auto& p=s.p;
    Q M=k*(z.mean+delta);
    Q lo=2*z.mean+(-(k+p.t)*b-k*delta)/p.H;
    Q hi=2*z.mean+((k+p.t)*b-k*delta)/p.H;
    Fit out;
    for(const auto& w:s.S.pieces){
        bool open=w.first<0;
        if(open?!(w.mn<M && M<w.mx):w.mn!=M)continue;
        Q L=w.L,U=w.U;
        if(open) {
            lo=max(lo,Q(L+U));
            hi=min(hi,Q(L+U));
        } else{
            if(w.first>0)lo=max(lo,Q(z.x[w.first-1]+U));
            if(w.last+1<z.n)hi=min(hi,Q(L+z.x[w.last+1]));
        }
        assert(lo<=hi);
        Q r=clip(L+U,lo,hi);
        out.offer(min(L,Q(r-U)),max(U,Q(r-L)));
        break;
    }
    assert(!out.all.empty());
    return out;
}
// Independent empirical path, minimizing at each event including ties.
struct Steps {
    map<Q,Fit> path;
    map<Q,Q> onset;
    Steps(const Sample& s) {
        set<Q> moments{0};
        for(auto& w:s.S.pieces) if(w.first>=0)
            moments.insert(abs(w.mn/s.k-s.z.mean));
        for(Q v:moments) {
            path[v]=check(s.S,s.C,Ridge(),-v,v);
            if(v==0){onset[v]=0;continue;}
            // First nominal allowance reaching absolute displacement v.
            for(int a:{-1,1}){
                Q M=s.k*(s.z.mean+a*v);
                for(const auto& row:s.S.pieces)if(row.first<0){
                    bool include=a>0?(row.mn<M && M<=row.mx):(row.mn<=M && M<row.mx);
                    if(!include) continue;
                    Q h=(s.k*v+a*s.p.H*(row.L+row.U-2*s.z.mean))/(s.k+s.p.t);
                    if(!onset.count(v)||h<onset.at(v))onset[v]=max(Q(0),h);
                }
            }
            assert(onset.count(v));
        }
    }
    const Fit& at(Q r) const {return prev(path.upper_bound(r))->second;}
    Q error(Q e,Q V) const {
        Q best=abs(path.at(0).width-V);
        for(auto& row:path) if(row.first<=e)
            best=min(best,Q(abs(row.second.width-V)));
        return best;
    }
};
// Test whether a reported empirical pair has a displacement witness inside
// the nominal band. Endpoint weights may vary over an entire interval.
bool witnessed(const Sample& s,Q b,Hull I){
    auto [L,U]=I;
    Q interior=0;
    int left=0,right=0,total=s.k;
    for(Q y:s.z.x){
        if(y==L) left++;
        if(y==U) right++;
        if(y>L&&y<U){interior+=y; total--;}
    }
    assert(0<=total && total<=left+right);
    Q lo=interior+total*U-min(left,total)*(U-L);
    Q hi=interior+total*L+min(right,total)*(U-L);
    Q g=s.p.H*(sum(I)-2*s.z.mean)-s.k*s.z.mean;
    return lo+g<=(s.k+s.p.t)*b && hi+g>=-(s.k+s.p.t)*b;
}
Set transform(Set a,Q h,Q c){
    Set t;
    for(auto [L,U]:a){
        if(c<0)swap(L,U);
        t.emplace(h+c*L,h+c*U);
    }
    return t;
}
void affine(const Sample& s,Q b,Q e,const Fit& basis,const Fit& V,Q dm,Q dp,const Fit& T){
    Q a=q(13,7),h=100000000;
    for(Q c:Vec{-3,q(5,4)}){
        Vec u;
        for(Q y:s.z.x)u.push_back(h+c*y);
        sort(u.begin(),u.end());
        Data y(u); Sample target(y,s.k);
        Q B=b*abs(c),E=e*abs(c);
        auto solve=[&](const Sample& w,Q z,const Ridge& p){
            return w.C.solve(p,-z,z);
        };
        assert(solve(target,B,target.p).all==transform(V.all,h,c));
        Q x=target.displacement(-B),z=target.displacement(B);
        assert(x==c*(c>0?dm:dp) && z==c*(c>0?dp:dm));
        Q B2=min(E,Q(max(abs(x),abs(z))));
        assert(solve(target,B2,Ridge()).all==transform(T.all,h,c));
        auto original=solve(s,b,Ridge(s.p.t,4,a));
        auto changed=solve(target,B,Ridge(s.p.t,4,h+c*a));
        assert(changed.all==transform(original.all,h,c));
        Q shift=2*s.p.A*h/((s.k+s.p.t)*c);
        auto fixed=solve(target,B,Ridge(s.p.t,4));
        auto equiv=s.C.solve(Ridge(s.p.t,4),-b-shift,b-shift);
        assert(fixed.all==transform(equiv.all,h,c));
        auto before=solve(s,b,Ridge(s.p.t,4));
        if(fixed.all!=transform(before.all,h,c))counts["fixed zero changed"]++;
        Hull base=c<0?*basis.all.rbegin():basis.first();
        Q r=min(e,s.one_step(b,base));
        Q r2=min(E,target.one_step(B,target.empirical(B)));
        assert(r2==r*abs(c));
        assert(solve(target,r2,Ridge()).all==transform(solve(s,r,Ridge()).all,h,c));
        counts["affine trials"]++;
    }
}

struct Summary {
    Q R,dm,dp;
    Fit V;
};
Summary verify(const Sample& s,Q b,const Steps& w,bool trans){
    const auto& z=s.z;
    const auto& p=s.p;
    int k=s.k;
    Q dm=signed_edge(s,-b),dp=signed_edge(s,b);
    assert(dm<=dp);
    Q R=max(abs(dm),abs(dp));
    Q Delta=w.path.rbegin()->first;
    Q M=max(abs(z.x[0]+z.x[k-1]-2*z.mean),abs(z.x[z.n-k]+z.x.back()-2*z.mean));
    Q plus=clip(((k+p.t)*b+p.H*M)/k,0,Delta);
    Q minus=clip(((k+p.t)*b-p.H*M)/k,0,Delta);
    assert(minus<=R && R<=plus);
    for(auto [v,a]:w.onset){
        assert((v<=R)==(a<=b));
        counts["onset comparisons"]++;
    }
    if(11*k>=6*z.n && R>b) {
        int a=0,c=0;
        for (auto& g:s.S.pieces) if(g.first>=0) {
            Q delta=g.mn/k-z.mean;
            if(-R<=delta && delta< -b){
                a++;
                assert(k*(R-b)<p.H*(z.x.at(g.last+1)-z.x[g.first]));
            }
            if(b<delta && delta<=R){
                c++;
                assert(k*(R-b)<p.H*(z.x[g.last]-z.x.at(g.first-1)));
            }
        }
        if(a>1 || c>1) {
            for(Q y:z.x)cerr<<y<<",";
            cerr<<" k="<<k<<" b="<<b<<" R="<<R<<" a="<<a<<" c="<<c<<endl;
            assert(false);
        }
        counts["high mass positive increments"]++;
    }
    auto V=check(s.S,s.C,p,-b,b);
    auto signed_fit=check(s.S,s.C,Ridge(),dm,dp);
    auto outer=w.at(R);
    auto edges=cut_edge(s,b,dm),right=cut_edge(s,b,dp);
    for(auto [a,z0]:right.all)edges.offer(a,z0);
    Q upper=edges.width;
    for(auto& g:s.S.pieces)if(g.first>=0){
        Q delta=g.mn/k-z.mean;
        if(dm<delta && delta<dp)edges.offer(g.L,g.U);
    }
    assert(edges.all==V.all);
    assert(outer.width<=signed_fit.width && signed_fit.width<=V.width && V.width<=upper);
    Set witnesses;
    for(auto I:outer.all)if(witnessed(s,b,I))witnesses.insert(I);
    if(outer.width==V.width){
        assert(witnesses==V.all);
        counts["exact outer width"]++;
    } else {
        assert(witnesses.empty());
        if(outer.width<signed_fit.width)counts["signed range cost"]++;
        if(signed_fit.width<V.width)counts["sum restriction cost"]++;
        if(outer.width<signed_fit.width&&signed_fit.width<V.width)counts["both costs positive"]++;
    }
    if(R<b && b<=Delta)counts["negative interior increment"]++;
    if(dm>0 || dp<0)counts["effective band excludes zero"]++;
    if(upper==outer.width)counts["edge bracket collapse"]++;
    {
        // Check sufficient tight-sum certificate only when the lower
        // radius is actually supported by the nominal inequality.
        if(k*minus+p.H*M<=(k+p.t)*b)assert(V.width<=w.at(minus).width);
    }
    auto E=w.at(b);
    Q R1=s.one_step(b,E.first());
    if(E.all.size()>1 && R1!=s.one_step(b,*E.all.rbegin()))counts["T1 tied-baseline radii differ"]++;
    for(Q e:set<Q>{b,b+q(1,8),max(b,Delta)}){
        Q r=min(e,R),r1=min(e,R1);
        const auto& T=w.at(r);
        assert(T.all==s.C.solve(Ridge(),-r,r).all);
        assert(w.at(r1).all==s.C.solve(Ridge(),-r1,r1).all);
        Q err=abs(T.width-V.width);
        assert(w.error(e,V.width)<=err);
        assert(err<=max(abs(T.width-upper),abs(T.width-outer.width)));
        if(e<R)counts["clipped trials"]++;
        if(T.first()==V.first())counts["T matches V"]++;
        if(T.first()!=w.at(r1).first())counts["T1 changes T"]++;
        if(E.all.size()>1 && w.at(r1).first()!=w.at(min(e,s.one_step(b,*E.all.rbegin()))).first())
            counts["T1 tie changes final leftmost pair"]++;
        if(E.all.size()>1 && w.at(r1).width!=w.at(min(e,s.one_step(b,*E.all.rbegin()))).width) {
            if(counts["T1 tie changes width"]++==0){
                cout<<"First T1 width tie effect. Sample";
                for(Q y:z.x)cout<<" "<<y;
                cout<<", k="<<k<<", b="<<b<<", e="<<e<<"\n";
                for(auto I:{E.first(),*E.all.rbegin()}){
                    Q x=min(e,s.one_step(b,I));
                    Hull J=w.at(x).first();
                    cout<<"Baseline ["<<I.first<<","<<I.second<<"] b1="<<x
                        <<" returns ["<<J.first<<","<<J.second<<"]\n";
                }
            }
        }
        if(err>0 && b==0)counts["zero nominal positive error"]++;
        counts["allowance trials"]++;
        if(trans && e==b+q(1,8))affine(s,b,e,E,V,dm,dp,T);
    }
    counts["bands"]++;
    return {R,dm,dp,V};
}

void sweep(const Data& z,int k,bool trans){
    Sample s(z,k); Steps w(s);
    set<Q> bset{0,1,10}; map<Q,int> events;
    auto p=s.p;
    // All nominal breakpoints for the two signed edges, tight block
    // thresholds and empirical knots. Add quartiles of every cell.
    for(auto& g:s.S.pieces){
        for(Q M:Vec{g.mn,g.mx}){
            Q delta=M/k-z.mean;
            bset.insert(abs(delta));
            bset.insert(abs((k*delta+p.H*(g.L+g.U-2*z.mean))/(k+p.t)));
            if(g.first<0)continue;
            if(g.first>0)bset.insert(abs((k*delta+p.H*(z.x[g.first-1]+g.U-2*z.mean))/(k+p.t)));
            if(g.last+1<z.n)bset.insert(abs((k*delta+p.H*(g.L+z.x[g.last+1]-2*z.mean))/(k+p.t)));
        }
        if(g.first>=0)events[abs(g.mn/k-z.mean)]++;
    }
    for(auto row:events)if(row.second>1)counts["simultaneous empirical thresholds"]++;
    for(auto [v,a]:w.onset)bset.insert(a);
    Q prev=0;
    for(Q b:set<Q>(bset)){
        for(int j=1;j<=3;j++)bset.insert(prev+(b-prev)*j/4);
        prev=b;
    }
    prev=0;Q old=0;
    for(Q b:bset){
        auto y=verify(s,b,w,trans && b<=1);
        if(b>0)assert(old<=y.R && y.R-old<=(1+p.t/k)*(b-prev));
        prev=b;old=y.R;
    }
    counts["sample-mass pairs"]++;
}
void audit(){
    for(int mask=0;mask<512;mask++){
        auto x=subset(mask);
        int n=int(x.size());
        if(n<4 || n>8)continue;
        Data z(x);
        for(int k=2;k<n;k++)sweep(z,k,mask%17==0);
        counts["distinct samples"]++;
    }
    for(auto x:vector<Vec>{{-1,0,0,2,4,7},{0,0,1,1,2,2},
                            {-1,0,q(1,1000000000),1,q(1000000001,1000000000)},
                            {-1000000000,0,1,2,1000000000}}){
        Data z(x);sweep(z,3,true);
        counts["additional samples"]++;
    }
    {
        Data x({-200,-101,-100,-99,96,98,100,102,104});
        Sample low(x,3);
        assert(low.displacement(-95)==-100 && abs(low.displacement(95))<=100);
        assert(low.S.pieces[8].mn/3-x.mean==98 && low.S.pieces[10].mn/3-x.mean==100);
        Data y({0,1,2,3,4,5,125});
        Sample inward(y,4);
        assert(max(abs(inward.displacement(-20)),abs(inward.displacement(20)))==q(33,2));
    }
    for(auto &row:counts)cout<<row.first<<"\t"<<row.second<<"\n";
    cout<<"All exact comparisons passed.\n";
}
int main(int argc,char**){
    if(argc>1) fixtures(); else audit();
}
