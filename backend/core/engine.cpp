#include <cstddef>
#include <cmath>
extern "C" {
int gpu_on_vector_add(const double* a,const double* b,double* out,std::size_t n){if(!a||!b||!out)return 1;for(std::size_t i=0;i<n;++i)out[i]=a[i]+b[i];return 0;}
int gpu_on_vector_scale(const double* a,double factor,double* out,std::size_t n){if(!a||!out||!std::isfinite(factor))return 1;for(std::size_t i=0;i<n;++i)out[i]=a[i]*factor;return 0;}
int gpu_on_dot(const double* a,const double* b,double* result,std::size_t n){if(!a||!b||!result)return 1;double sum=0.0;for(std::size_t i=0;i<n;++i)sum+=a[i]*b[i];*result=sum;return 0;}
int gpu_on_matrix_multiply(const double* a,const double* b,double* out,std::size_t rows,std::size_t inner,std::size_t cols){
 if(!a||!b||!out||rows==0||inner==0||cols==0)return 1;
 for(std::size_t i=0;i<rows;++i)for(std::size_t j=0;j<cols;++j){double sum=0.0;for(std::size_t k=0;k<inner;++k)sum+=a[i*inner+k]*b[k*cols+j];out[i*cols+j]=sum;}
 return 0;
}
}