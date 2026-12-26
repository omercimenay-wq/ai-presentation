// Her kutu sırayla birli, ikili veya üçlüdür. C ve C++ araçları yoksa Python yolu aynı işi yapar.
#include <stdint.h>
#include <vector>
extern "C" void tally(const float *d, const int *y, const int *weights,
                      int n,int k,const int *comb,int q,int *out) {
    const int L=(k+7)/8*8;
    std::vector<float> buf(L*41);
    for(int i=0;i<n;i++){
        int t=y[i];
        for(int a=0;a<40;a++){
            float *p=buf.data()+a*L;const float *src=d+(a*n+i)*k;
            for(int j=0;j<k;j++)p[j]=src[j];
            for(int j=k;j<L;j++)p[j]=1e30f;
        }
        for(int u=0;u<q;u++){
            auto a=buf.data()+comb[3*u]*L;
            auto b=buf.data()+comb[3*u+1]*L;
            auto c=buf.data()+comb[3*u+2]*L;
            float z=a[t]+b[t]+c[t];
            int lost=0;
            #pragma omp simd reduction(|:lost)
            for(int j=0;j<L;j++){
                float v=a[j]+b[j]+c[j];
                lost |= (v<z) | ((v==z) & (j<t));
            }
            if(!lost) out[u]+=weights[i];
        }
    }
}
