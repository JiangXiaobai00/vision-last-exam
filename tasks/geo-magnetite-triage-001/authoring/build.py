from pathlib import Path
T=Path(__file__).resolve().parents[1]
A=T/'environment/assets'
from pathlib import Path as P
import struct,xml.etree.ElementTree as ET,ctypes as C,ctypes.util,collections
import numpy as np
def chunks(f):
 v=f.read_bytes();q=20+struct.unpack_from('<Q',v,12)[0]
 head=ET.fromstring(v[20:v.index(b'</XVision_Objects>')+len(b'</XVision_Objects>')]);blobs=[]
 lib=C.CDLL(C.util.find_library('zstd'))
 lib.ZSTD_decompress.argtypes=(C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t);lib.ZSTD_decompress.restype=C.c_size_t
 while q<len(v):
  n,m=struct.unpack_from('<QQ',v,q);q+=16
  if n>200000000 or m>len(v)-q:break
  b=C.create_string_buffer(n)
  a=v[q:q+m]
  q+=m
  while m==131591:
   m=struct.unpack_from('<Q',v,q)[0];q+=8
   a+=v[q:q+m];q+=m
  ret=lib.ZSTD_decompress(b,n,a,len(a))
  if ret!=n:break
  blobs.append(b.raw)
  if len(blobs)==11 or (len(blobs)==1 and n==10485760):break
 return head,blobs
def load(d,match):
 hd,b=chunks(next(d.glob('*'+match+'*.ORSObject')))
 if len(b)==1:return np.frombuffer(b[0],np.uint8).reshape(-1,1024,1024)
 n,x,y=[np.frombuffer(r,'<i4')for r in b[8:11]]
 keep=n!=0;x=x[keep];y=y[keep];n=n[keep]
 assert np.all(y>=x)
 assert len(n)==len(b[6])-1
 order=np.argsort(x);x=x[order];y=y[order];n=n[order]
 assert np.all(x[1:]>y[:-1])
 t=np.zeros(10485761,dtype=np.int8);np.add.at(t,x,n);np.add.at(t,y+1,-n)
 return np.cumsum(t[:-1],dtype=np.uint8).reshape(10,1024,1024)

from PIL import Image
import cv2,json,os
d=P(os.getenv("WIS","data/19472886"))
a=load(d,'Selected');g=load(d,'Ground');p=load(d,'feature')
assert a.shape==g.shape==p.shape==(10,1024,1024)
assert set(np.unique(g))==set(np.unique(p))==set(range(1,8))
order=np.random.default_rng(19472886).permutation(10)
regions=[]
for i,t in enumerate(order,1):
 Image.fromarray(a[t]).save(A/f'field{i:02}.png')
 Image.fromarray(p[t]*30).save(A/f'map{i:02}.png')
 missed=np.count_nonzero((p[t]==7)&(g[t]==1))
 regions.append((int(missed),i))
import itertools
pairs=sorted([(u+v,[a,b]) for (u,a),(v,b) in itertools.combinations(regions,2)],reverse=True)
assert pairs[0][0]>pairs[1][0]
print(pairs[:3])
(T/'tests/gt.json').write_text(json.dumps({'fields':pairs[0][1]})+'\n')
