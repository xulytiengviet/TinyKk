"""Checked ctypes scalar kernel; row-packed T5, symmetric INT8 activations."""
import ctypes as C
import numpy as np
def pack_rows(w):
    w=np.asarray(w)
    if w.ndim!=2 or not w.size or not np.isin(w,[-1,0,1]).all():raise ValueError('invalid trits')
    d=w.astype(np.uint16)+1;d=np.pad(d,((0,0),(0,(-w.shape[1])%5)))
    return (d.reshape(w.shape[0],-1,5)*np.array([1,3,9,27,81],dtype=np.uint16)).sum(2).astype(np.uint8)
class Native:
    def __init__(self,path):
        self.lib=C.CDLL(str(path));self.fn=self.lib.tinykk_t5_matvec
        self.fn.argtypes=[C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t,C.c_size_t,C.c_void_p];self.fn.restype=C.c_int
    def matvec(self,packed,x,cols,scale=1.):
        p=np.asarray(packed);x=np.asarray(x,dtype=np.float32)
        if p.dtype!=np.uint8 or p.ndim!=2 or not 1<=cols<=1000000 or p.shape[1]!=(cols+4)//5 or x.shape!=(cols,) or not np.isfinite(x).all() or not np.isfinite(scale) or scale<=0:raise ValueError('native shape/scale')
        p=np.ascontiguousarray(p);s=max(float(np.abs(x).max())/127,1e-8)
        q=np.ascontiguousarray(np.rint(x/s).clip(-127,127).astype(np.int8));o=np.empty(p.shape[0],dtype=np.int32)
        rc=self.fn(p.ctypes.data,p.nbytes,q.ctypes.data,cols,p.shape[0],o.ctypes.data)
        if rc:raise ValueError('native ABI error '+str(rc))
        return o.astype(np.float32)*(s*scale)
