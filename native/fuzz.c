#include "trit.h"
#include <assert.h>
#include <stdint.h>
int main(void){
 uint32_t s=27;uint8_t p[64];int8_t x[320];int32_t result;
 for(unsigned trial=0;trial<100000;trial++){
  s=s*1664525u+1013904223u;size_t n=s%320u+1u,b=(n+4u)/5u;
  for(size_t i=0;i<b;i++){s=s*1664525u+1013904223u;p[i]=(uint8_t)(s%256u);}
  for(size_t i=0;i<n;i++){s=s*1664525u+1013904223u;x[i]=(int8_t)(s%255u-127u);}
  int rc=tinykk_t5_dot(p,b,x,n,&result);assert(rc>=-3&&rc<=0);
  assert(tinykk_t5_dot(p,b-1,x,n,&result)==-1);
 }
 return 0;
}
