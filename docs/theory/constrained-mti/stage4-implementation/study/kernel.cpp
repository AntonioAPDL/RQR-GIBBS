// Scalar score bootstrap. The C entry point is callable by ctypes and R .C.
// Uniform integer by multiply-high and rejection. SplitMix64 output, upper 32 bits.
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <limits>
#include <vector>

struct Stream {
    uint64_t state;
    inline uint32_t draw() {
        uint64_t z=(state+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return uint32_t((z^(z>>31))>>32);
    }
};

extern "C" void roots4(double *phi,int *size,int *B,int *lo,int *hi,double *out){
    const uint32_t n=*size, limit=uint32_t(-n)%n;
    Stream rng{uint64_t(*lo)+(uint64_t(*hi)<<31)};
    long double sum=0;
    double scale=0;
    for(uint32_t i=0;i<n;i++) {
        sum+=phi[i]; scale=std::max(scale,std::abs(phi[i]));
    }
    long double center=sum/n;
    std::vector<double> x(n);
    for(uint32_t i=0;i<n;i++) x[i]=scale?double((phi[i]-center)/scale):0;
    std::vector<double> sample(n);
    for(int j=0;j<*B;j++){
        double a=0,b=0;
        for(uint32_t i=0;i<n;i++){
            uint64_t z=uint64_t(rng.draw())*n;
            while(uint32_t(z)<limit) z=uint64_t(rng.draw())*n;
            double v=x[z>>32];
            sample[i]=v; a+=v; b+=v*v;
        }
        double ss=b-a*(a/n);
        if(ss<=1e-7*b){
            long double s=0, t=0;
            for(double y:sample) s+=y;
            for(double y:sample){ long double d=y-s/n; t+=d*d; }
            if(*std::min_element(sample.begin(),sample.end())==*std::max_element(sample.begin(),sample.end())) t=0;
            a=double(s); ss=double(t);
        }
        out[j]=ss>0 ? a/std::sqrt(ss):std::numeric_limits<double>::infinity();
    }
}
