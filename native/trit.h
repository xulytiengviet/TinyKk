#ifndef TINYKK_TRIT_H
#define TINYKK_TRIT_H
#include <stdint.h>
#include <stddef.h>
int tinykk_t5_dot(const uint8_t*,size_t,const int8_t*,size_t,int32_t*);
int tinykk_t5_matvec(const uint8_t*,size_t,const int8_t*,size_t,size_t,int32_t*);
#endif
