// Sorted distinct x. All priors have h'(s)=H*s-D and effective mass k-u, 0<=u<1.
// Each segment has two pinned ends. Each knot permits expansion into adjacent gaps.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
using R=long double;
struct Winner {
 R left=0,right=0,width=INFINITY,dev=0;
 void add(R L,R U,R d) {
   R w=U-L;
   if(w<width || (w==width && (L<left || (L==left && abs(d)<abs(dev)))))
      {width=w;left=L;right=U;dev=d;}
 }
};
extern "C" int solve(int N,int n,int k,const double *data,const double *b,
          double u_,double t_,double H_,double D_,double *out) {
 const R u=u_, t=t_, H=H_, D=D_, m=k-u,l=m+t;
 if(k<2 || k>=n || u<0 || u>=1 || H<0 || l>=n) return 1;
 vector<R> p(n+1);
 for(int r=0;r<N;r++){
   auto x=data+r*n;
   for(int i=0;i<n;i++) p[i+1]=p[i]+x[i];
   R mu=p[n]/n, lim=l*b[r];
   Winner w;
   for(int i=0,j=k-1;j<n;i++,j++){
     R a=x[i],z=x[j],T=p[j+1]-p[i],A=T-u*z,B=T-u*a;
     auto knot=[&](R M,bool freeL,bool freeU){
       R v=M-l*mu+H*(a+z)-D;
       if(abs(v)<=lim) w.add(a,z,M/m-mu);
       else if(H>0 && v>lim && freeL){
         R g=(v-lim)/H;
         if(!i || g<=a-x[i-1]) w.add(a-g,z,M/m-mu);
       } else if(H>0 && v< -lim && freeU){
         R g=(-lim-v)/H;
         if(j+1==n || g<=x[j+1]-z) w.add(a,z+g,M/m-mu);
       }
     };
     auto segment=[&](R z1,R M0,R M1){
       R v=l*mu-H*(a+z1)+D;
       R lo=max(M0,v-lim),hi=min(M1,v+lim);
       if(lo<=hi) w.add(a,z1,clamp(m*mu,lo,hi)/m-mu);
     };
     knot(A,true,u==0);
     if(u>0){ segment(z,A,B);knot(B,false,true); }
     if(j+1<n) segment(x[j+1],B,T-a+(1-u)*x[j+1]);
   }
   if(!isfinite(w.width)) return 2;
   auto y=out+r*4;
   y[0]=w.left;y[1]=w.right;y[2]=w.dev;
   y[3]=upper_bound(x,x+n,y[1])-lower_bound(x,x+n,y[0]);
   if(y[3]<k || y[3]>k+1) return 3;
 }
 return 0;
}
// Is the returned hull reachable anywhere on the original E profile with budget <=e?
extern "C" void reachable(int N,int n,int k,const double *data,double e,const double *out,double *ans){
 vector<R> p(n+1);
 for(int r=0;r<N;r++){
   auto x=data+r*n,y=out+4*r;
   int i=lower_bound(x,x+n,y[0])-x, j=lower_bound(x,x+n,y[1])-x;
   ans[r]=0;
   if(i>=n||j>=n||x[i]!=y[0]||x[j]!=y[1])continue;
   for(int h=0;h<n;h++)p[h+1]=p[h]+x[h];
   auto d=[&](int h){return n*(p[h+k]-p[h])-k*p[n];};
   if(j==i+k){ans[r]=d(i)<0 && d(i+1)>0;continue;}
   if(j!=i+k-1)continue;
   R a=abs(d(i)),w=R(x[j])-x[i];
   if(a>R(e)*n*k)continue;
   ans[r]=1;
   for(int h=0;h<=n-k;h++){
     if(abs(d(h))>a)continue;
     R z=R(x[h+k-1])-x[h];
     if(z<w||(z==w&&h<i)){ans[r]=0;break;}
   }
 }
}
