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
  if n>200000000 or m>len(v)-q:print('stop',n,m,q);break
  b=C.create_string_buffer(n)
  a=v[q:q+m]
  q+=m
  while m==131591:
   m=struct.unpack_from('<Q',v,q)[0];q+=8
   a+=v[q:q+m];q+=m
  ret=lib.ZSTD_decompress(b,n,a,len(a))
  if ret!=n:break
  blobs.append(b.raw)
 return head,blobs
if __name__=='__main__':
 for f in sorted(P('data/19472886').glob('*.ORSObject')):
  hd,b=chunks(f)
  print(f.name[:32],len(b),collections.Counter(len(x)for x in b).most_common(8))
  print([(el.tag,(el.text or '')[:23])for el in hd.iter()if str(el.text) not in ['None','']and not el.text.isspace()and not el.text[0].isdigit() and el.text[0].isalpha()][:17])
  print([(el.tag,list(el.attrib)[:8])for el in hd.iter()if el.tag in ['orientationBox','Array','Volume']][:3])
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
