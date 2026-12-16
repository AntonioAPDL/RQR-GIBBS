// Exact order-statistic decisions. The R boundary carries rationals as
// decimal numerator/denominator pairs and all observation indices are zero-based.
#define R_NO_REMAP
#include <R.h>
#include <Rinternals.h>
#include <gmpxx.h>
#include <algorithm>
#include <cmath>
#include <climits>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
using Z = mpz_class;
using Q = mpq_class;
using std::vector;
using std::string;

namespace {
void require(bool ok, const char *message) {
    if (!ok) throw std::invalid_argument(message);
}

Q ratio(const Z& num, const Z& den) {
    Q r(num,den);
    r.canonicalize();
    return r;
}

Q parse(SEXP s, int i=0) {
    require(TYPEOF(s)==STRSXP && i<Rf_length(s) && STRING_ELT(s,i)!=NA_STRING,
            "expected a rational string");
    Q r(CHAR(STRING_ELT(s,i)),10);
    require(r.get_den()>0,"invalid denominator");
    r.canonicalize();
    return r;
}

// Each x[i] is in units of 1/D. Store n+1 prefix sums and the bounds
// of the run of equal values containing each observation.
struct Sample {
    int n;
    Z D=1;
    vector<Z> x, sum;
    vector<int> first,last;
    bool ties=false;
    explicit Sample(SEXP input) {
        require(XLENGTH(input)>=2 && XLENGTH(input)<INT_MAX/2,"invalid sample size");
        n=Rf_length(input);
        x.resize(n);
        if (TYPEOF(input)==REALSXP) {
            // Every finite binary64 value times 2^1074 is integral. Reduce
            // the exponent to the largest denominator actually needed.
            vector<double> data(REAL(input),REAL(input)+n);
            for (double v:data) require(std::isfinite(v),"nonfinite observation");
            std::sort(data.begin(),data.end());
            vector<int> ex(n);
            int exponent=0;
            for (int i=0;i<n;++i) {
                double f=std::frexp(data[i],&ex[i]);
                if (f==0) continue;
                mpz_set_d(x[i].get_mpz_t(),std::ldexp(f,53));
                ex[i]-=53;
                int zeros=static_cast<int>(mpz_scan1(x[i].get_mpz_t(),0));
                x[i] >>= zeros;
                ex[i]+=zeros;
                exponent=std::max(exponent,-ex[i]);
            }
            D <<= exponent;
            for (int i=0;i<n;++i) x[i] <<= exponent+ex[i];
        } else {
            vector<Q> data;
            data.reserve(n);
            for (int i=0;i<n;++i) {
                data.push_back(parse(input,i));
                mpz_lcm(D.get_mpz_t(),D.get_mpz_t(),data.back().get_den_mpz_t());
            }
            for (int i=0;i<n;++i) x[i]=data[i].get_num()*(D/data[i].get_den());
            std::sort(x.begin(),x.end());
        }
        sum.resize(n+1);
        first.resize(n);
        last.resize(n);
        for (int i=0;i<n;++i) {
            sum[i+1]=sum[i]+x[i];
            first[i]=(i && x[i]==x[i-1]) ? first[i-1]:i;
            if (first[i]!=i) ties=true;
        }
        for (int i=n-1;i>=0;--i) last[i]=(i+1<n && x[i]==x[i+1]) ? last[i+1]:i;
    }
    Z residual(int i,int j) const { // inclusive
        return n*(sum[j+1]-sum[i])-(j-i+1)*sum[n];
    }
};

struct Fit {
    int i,j;                 // inclusive bounds of positive weights
    Q start, mass, tilt;
};
struct Knot {
    int i,j;
    Z t, r;                  // start * mass denominator, tilt * common divisor
};

// m=A/B. At i the first grid ends at i+m; if noninteger, a second
// grid at i+(ceil(m)-m) shares the same hull and ends at an integer.
class Profile {
    const Sample &s;
    Q mass;
    Z A,B,divisor;
    vector<Knot> grid;
    Fit at(int h) const {
        const Knot& k=grid[h];
        return {k.i,k.j,ratio(k.t,B),mass,ratio(k.r,divisor)};
    }
    bool better(const Fit& u,const Fit& v) const {
        int c=cmp(Z(s.x[u.j]-s.x[u.i]), Z(s.x[v.j]-s.x[v.i]));
        if (c!=0) return c<0;
        if (s.x[u.i]!=s.x[v.i]) return s.x[u.i]<s.x[v.i];
        if (abs(u.tilt)!=abs(v.tilt)) return abs(u.tilt)<abs(v.tilt);
        return u.start<v.start;
    }
public:
    Profile(const Sample& dat,const Q& m):s(dat),mass(m),A(m.get_num()),B(m.get_den()),
                                        divisor(s.n*A*s.D) {
        require(m>1 && m<=s.n,"mass outside (1,n]");
        Z ceil_m=(A+B-1)/B;
        int len=static_cast<int>(ceil_m.get_si());
        Z slack=B*len-A;
        grid.reserve((s.n-len+1)*(slack==0 ? 1 : 2));
        for (int i=0;i<=s.n-len;++i) {
            int j=i+len-1;
            Z t=i*B;
            if (slack==0) {
                grid.push_back({i,j,t,s.residual(i,j)});
            } else {
                Z base=s.n*B*(s.sum[j+1]-s.sum[i])-A*s.sum[s.n];
                grid.push_back({i,j,t,base-s.n*slack*s.x[j]});
                grid.push_back({i,j,t+slack,base-s.n*slack*s.x[i]});
            }
        }
    }
    Fit target(const Q& d) const {
        Z top=d.get_num()*divisor, bot=d.get_den();
        auto pos=std::lower_bound(grid.begin(),grid.end(),top,
            [&bot](const Knot& k,const Z& v){return k.r*bot<v;});
        require(pos!=grid.end(),"Requested tilt is unattainable");
        if (pos->r*bot==top) return at(static_cast<int>(pos-grid.begin()));
        require(pos!=grid.begin(),"Requested tilt is unattainable");
        const Knot& l=*(pos-1);
        Q f=ratio(top-l.r*bot,(pos->r-l.r)*bot);
        Q start=(l.t+f*(pos->t-l.t))/B;
        return {l.i,pos->j,start,mass,d};
    }
    Fit pick(const Q& e) const {
        Fit best=target(0);
        Z limit=e.get_num()*divisor, denom=e.get_den();
        for (int h=0;h<(int)grid.size();++h) {
            const auto &k=grid[h];
            if (e>=0 && abs(k.r)*denom>limit) continue;
            if (s.x[k.j]-s.x[k.i]>s.x[best.j]-s.x[best.i]) continue;
            Fit v=at(h);
            if (better(v,best)) best=v;
        }
        return best;
    }
    vector<Fit> frontier() const {
        vector<Fit> out{target(0)};
        int b=0, end=static_cast<int>(grid.size());
        while (b<end && grid[b].r<0) ++b;
        int a=b-1;
        while (b<end && grid[b].r==0) ++b;
        while (a>=0 || b<end) {
            Z key=(b==end || (a>=0 && -grid[a].r<=grid[b].r)) ?
                Z(-grid[a].r):grid[b].r;
            Fit win=out.back();
            while (a>=0 && -grid[a].r==key) {
                Fit v=at(a--);
                if (better(v,win)) win=v;
            }
            while (b<end && grid[b].r==key) {
                Fit v=at(b++);
                if (better(v,win)) win=v;
            }
            if (better(win,out.back())) out.push_back(win);
        }
        return out;
    }
};

// For each distinct left value, the first last-of-run index that meets
// the count and lower mean constraints is the only candidate needed.
// The count floor only increases. For a fixed right edge, removing
// small values preserves the lower mean inequality.
vector<Fit> ordinary(const Sample& s,int k,const Q& e,bool exact) {
    int j=s.n-1, l=-1, u=-1;
    Z den=e.get_den(), bound=e.get_num()*s.n*s.D;
    auto lower=[&](int i,int r) {
        return e<0 || s.residual(i,r)*den >= -bound*(r-i+1);
    };
    for (int i=0;i<=s.n-k;i=s.last[i]+1) {
        int floor=s.last[i+k-1];
        if (exact && floor!=i+k-1) continue;
        j=exact ? floor:std::max(j,floor);
        if (!lower(i,j)) continue;
        while (!exact && s.first[j]-i>=k && lower(i,s.first[j]-1)) j=s.first[j]-1;
        if (e>=0 && s.residual(i,j)*den>bound*(j-i+1)) continue;
        if (l<0 || s.x[j]-s.x[i]<s.x[u]-s.x[l]) {l=i; u=j;}
    }
    if (l<0) return {};
    int m=u-l+1;
    return {{l,u,Q(l),Q(m),ratio(s.residual(l,u),s.D*m*s.n)}};
}

SEXP tag() { return Rf_install("mti_stage3_sample_v1"); }
void release(SEXP p) {
    delete static_cast<Sample*>(R_ExternalPtrAddr(p));
    R_ClearExternalPtr(p);
}
const Sample& get(SEXP p) {
    require(TYPEOF(p)==EXTPTRSXP && R_ExternalPtrTag(p)==tag() && R_ExternalPtrAddr(p),
            "invalid prepared sample; prepare again in this R process");
    return *static_cast<Sample*>(R_ExternalPtrAddr(p));
}

SEXP encode(const Sample& s,const vector<Fit>& results) {
    int count=static_cast<int>(results.size());
    SEXP out=PROTECT(Rf_allocMatrix(STRSXP,11,count));
    for (int h=0;h<count;++h) {
        const auto& v=results[h];
        int i=s.first[v.i],j=s.last[v.j],m=j-i+1;
        auto put=[&](int pos,const Q& q){
            SET_STRING_ELT(out,11*static_cast<R_xlen_t>(h)+pos,Rf_mkChar(q.get_str().c_str()));
        };
        put(0,ratio(s.x[i],s.D)); put(1,ratio(s.x[j],s.D));
        put(2,ratio(s.x[j]-s.x[i],s.D));
        put(3,v.mass); put(4,v.start); put(5,v.tilt);
        put(6,ratio(s.residual(i,j),s.D*m*s.n));
        put(7,i); put(8,j); put(9,abs(v.tilt)); put(10,s.ties ? 1 : 0);
    }
    UNPROTECT(1);
    return out;
}
} // namespace

extern "C" SEXP mt3_prepare(SEXP input) {
    try {
        SEXP p=PROTECT(R_MakeExternalPtr(nullptr,tag(),R_NilValue));
        R_RegisterCFinalizerEx(p,release,TRUE);
        auto s=std::make_unique<Sample>(input);
        R_SetExternalPtrAddr(p,s.release());
        UNPROTECT(1);
        return p;
    } catch(const std::exception& e) { Rf_error("%s",e.what()); }
}

extern "C" SEXP mt3_data(SEXP p) {
    try {
        const auto& s=get(p);
        // Exact subtraction before conversion preserves small differences
        // at a huge origin. Return the common power of two separately.
        Z range=s.x.back()-s.x.front();
        int exponent=0;
        if (range!=0) {
            exponent=static_cast<int>(mpz_sizeinbase(range.get_mpz_t(),2))-
                     static_cast<int>(mpz_sizeinbase(s.D.get_mpz_t(),2));
            exponent=std::clamp(exponent,-1074,1023);
        }
        Z den=s.D*s.n, factor=1;
        if (exponent>=0) den<<=exponent; else factor<<=-exponent;
        SEXP y=PROTECT(Rf_allocVector(REALSXP,s.n+2));
        for (int i=0;i<s.n;++i) {
            Z num=(s.n*s.x[i]-s.sum.back())*factor;
            // mpq_get_d truncates toward zero. This temporary quotient is
            // canonicalized so no mpq arithmetic sees a non-reduced pair.
            REAL(y)[i]=ratio(num,den).get_d();
        }
        REAL(y)[s.n]=s.ties;
        REAL(y)[s.n+1]=exponent;
        UNPROTECT(1);
        return y;
    } catch(const std::exception& e) { Rf_error("%s",e.what()); }
}

extern "C" SEXP mt3_select(SEXP p,SEXP m,SEXP mode,SEXP band) {
    try {
        const auto& s=get(p);
        Q mass=parse(m);
        require(mass>1 && mass<=s.n,"invalid mass");
        int which=Rf_asInteger(mode);
        if (which==4) return encode(s,Profile(s,mass).frontier());
        Q e=Rf_length(band) ? parse(band) : Q(-1);
        if (which==1) return encode(s,{Profile(s,mass).target(e)});
        require(!Rf_length(band) || e>=0,"negative allowance");
        if (which==0) return encode(s,{Profile(s,mass).pick(e)});
        require((which==2 || which==3) && mass.get_den()==1,"invalid ordinary count");
        return encode(s,ordinary(s,static_cast<int>(mass.get_num().get_si()),e,which==3));
    } catch(const std::exception& e) { Rf_error("%s",e.what()); }
}
