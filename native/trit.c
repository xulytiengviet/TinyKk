/* T5 ABI: little-endian base-3 digits, digit-1 is trit; no full weight expansion. */
#include <stdint.h>
#include <stddef.h>
#include <math.h>
#include <limits.h>
int tinykk_t5_dot(const uint8_t *w,size_t bytes,const int8_t *x,size_t n,int32_t *out){
 if(!w||!x||!out||n==0||n>INT32_MAX/128u||bytes!=(n+4u)/5u)return -1;
 int32_t sum=0;size_t i=0;
 for(size_t j=0;j<bytes;j++){unsigned b=w[j];if(b>=243)return -2;
  for(unsigned k=0;k<5;k++){unsigned digit=b%3u;b/=3u;if(i<n){sum+=((int)digit-1)*(int)x[i++];}else if(digit!=0)return -3;}
 }
 *out=sum;return 0;
}
int tinykk_t5_matvec(const uint8_t *w,size_t bytes,const int8_t *x,size_t cols,size_t rows,int32_t *out){
 if(!w||!x||!out||!cols||!rows||cols>INT32_MAX/128u)return -1;
 size_t stride=(cols+4u)/5u;if(rows>SIZE_MAX/stride||bytes!=rows*stride)return -1;
 for(size_t i=0;i<rows;i++){int rc=tinykk_t5_dot(w+i*stride,stride,x,cols,out+i);if(rc)return rc;}return 0;
}
