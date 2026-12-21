// Radial dilation and erosion with a sphere, in millimeters.
// Compile with g++ -O3 -fopenmp -fPIC -shared rolling.cpp -o rolling.so
#include <cmath>
#include <algorithm>
extern "C" void roll(const double* r, double* out, int rows, int n, double dz, double R, int sign) {
    // At each spindle station, intersect the radial ray with balls
    // around nearby samples. Take the outer or inner envelope.
    int reach=int(R/dz);
    #pragma omp parallel for schedule(dynamic)
    for(int h=0;h<rows;h++){
        double* dst=out+h*n;
        for(int j=0;j<n;j++)dst[j]=r[h*n+j]+sign*R;
        for(int k=std::max(0,h-reach);k<=std::min(rows-1,h+reach);k++){
            const double* src=r+k*n;
            double q=R*R-(k-h)*(k-h)*dz*dz;
            double low=*std::min_element(src,src+n);
            int w=int(std::asin(std::min(1.,std::sqrt(q)/low))*n/(2*M_PI));
            for(int t=-w;t<=w;t++){
                double a=t*2*M_PI/n,c=cos(a),s=sin(a);
                for(int j=0;j<n;j++){
                    int l=j+t;
                    double x=src[l<0?l+n:(l>=n?l-n:l)];
                    double d=q-x*x*s*s;
                    if(d>=0){
                        double y=x*c+sign*sqrt(d);
                        dst[j]=sign>0?std::max(dst[j],y):std::min(dst[j],y);
                    }
                }
            }
        }
    }
}
