// Distinct sorted binary64 samples. All displacement coordinates internally multiplied by n*k.
// Gaussian comparison t=.25, H=.625. Raw C0 center can be specified in response units.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
using R=long double;
struct Pair {
 R l=0,u=INFINITY;
 R width()const{return u-l;}
 bool better(Pair p)const{return width()<p.width()||(width()==p.width()&&l<p.l);}
 void take(Pair p){if(p.better(*this))*this=p;}
};
struct Record {R r;Pair p;};
extern "C" int solve9(int N,int n,int k,int q,const double* xx,const double* b,double e,double center,double* output){
 const R h=.625L*n,K=R(n)*k,cap=K*e;
 int m=n-k;
 vector<R> x(n),p(n+1),z(m+1),off(m+1),left(m+1),right(m+1);
 vector<int>order(m+1);
 vector<Record> path;
 for(int row=0;row<N;row++){
   R origin=xx[row*n+n/2];
   for(int i=0;i<n;i++){x[i]=R(xx[row*n+i])-origin;p[i+1]=p[i]+x[i];}
   // Reject indistinguishable input ranks in the internal coordinates.
   for(int i=1;i<n;i++) if(x[i]<=x[i-1])return 6;
   R total=p[n],bias=total+n*(origin-center);
   for(int i=0;i<=m;i++){
     int j=i+k-1;
     z[i]=n*(p[i+k]-p[i])-k*total;
     off[i]=h*(x[i]+x[j])-1.25L*total;
     left[i]=i ? z[i]+h*(x[i-1]+x[j])-1.25L*total : -INFINITY;
     right[i]=i<m ? z[i]+h*(x[i]+x[j+1])-1.25L*total : INFINITY;
     order[i]=i;
     if(i&&z[i]<=z[i-1])return 1;
   }
   // Merge knot thresholds. A crossing at zero contributes a fractional starting hull.
   int j=lower_bound(z.begin(),z.end(),0)-z.begin();
   if(j<1||j>m)return 2;
   path.clear();
   if(z[j]>0)path.push_back({0,{x[j-1],x[j+k-1]}});
   int a=j-1,d=j;
   for(int r=0;r<=m;r++)order[r]=a<0||(d<=m&&z[d]<=-z[a])?d++:a--;
   for(int i:order){
     Pair w{x[i],x[i+k-1]};
     if(path.empty()||w.better(path.back().p)){
       if(!path.empty()&&abs(z[i])==path.back().r)path.pop_back();
       path.push_back({abs(z[i]),w});
     }
   }
   auto rec=[&](R r){
     return (upper_bound(path.begin(),path.end(),r,[](R y,Record f){return y<f.r;})-1)->p;
   };
   auto project=[&](Pair y){
     R dist=INFINITY;Pair best;
     for(auto& g:path){
       if(g.r>cap)break;
       R delta=abs(g.p.width()-y.width());
       if(delta<dist){dist=delta;best=g.p;}
     }
     return best;
   };
   auto edge=[&](R v){
     int i=lower_bound(right.begin(),right.end(),v)-right.begin();
     if(v>=left[i])return z[i];
     return clamp(v-(h*(x[i-1]+x[i+k-1])-1.25L*total),z[i-1],z[i]);
   };
   auto mode=[&](R lo,R hi){
     Pair best;
     int i=lower_bound(right.begin(),right.end(),lo)-right.begin();
     // An open segment spanning a whole band can be the only feasible face.
     if(i&&lo<left[i])best.take({x[i-1],x[i+k-1]});
     for(;i<=m&&left[i]<=hi;i++){
       R v=z[i]+off[i];
       best.take({x[i]-max(0.L,(v-hi)/h),x[i+k-1]+max(0.L,(lo-v)/h)});
     }
     return best;
   };
   for(int u=0;u<q;u++){
     R B=b[row*q+u],lim=n*(k+.25L)*B;
     R dm=edge(-lim),dp=edge(lim),R0=max(-dm,dp);
     Pair E=rec(K*B),T=rec(min(cap,R0)),unc=rec(R0);
     R r1=lim+abs(h*(E.l+E.u)-1.25L*total);
     Pair T1=rec(min(cap,r1)),C=mode(-lim,lim),C0=mode(-lim-bias,lim-bias);
     Pair P=project(C),P0=project(C0);
     if(C.width()+1e-13L*(x.back()-x.front())<unc.width())return 3;
     auto y=output+(row*q+u)*22;
     for(auto w:{E,C0,C,P0,P,T,T1,unc}){
       if(!isfinite(w.width()))return 4;
       auto base=xx+row*n;
       // Keep pinned roots at the original binary64 value. Reversing centering
       // can otherwise move a tiny observed endpoint by one representable step.
       auto restore=[&](R z)->double {
         double y=z+origin;
         {
           auto pos=lower_bound(x.begin(),x.end(),z);
           if(pos!=x.end()&&*pos==z)return base[pos-x.begin()];
         }
         return y;
       };
       double l=restore(w.l),v=restore(w.u);
       int count=upper_bound(base,base+n,v)-lower_bound(base,base+n,l);
       if(count<k||count>k+1)return 5;
       *y++=l;*y++=v;
     }
     *y++=dm/K;*y++=dp/K;*y++=R0/K;*y++=r1/K;
     *y++=(C.width()==unc.width());*y++=(R0>cap);
   }
 }
 return 0;
}
