import numpy as np,ctypes as c
from pathlib import Path as P
def depth(v,w=512,h=512):
 dll=c.CDLL(str(P('raster.so').resolve()));v=np.ascontiguousarray(v,dtype='d')
 lo=np.full((h,w),np.inf);hi=-lo
 ptr=lambda x:c.c_void_p(x.ctypes.data)
 dll.bounds(ptr(v),len(v),w,h,ptr(lo),ptr(hi))
 return lo,hi
