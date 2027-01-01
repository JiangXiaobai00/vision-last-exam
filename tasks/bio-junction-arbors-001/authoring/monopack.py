from PIL import Image
from fullarbor import make,local
import numpy as np
def create(raw):
 data,v=local()
 assert all(np.array_equal(v[j],raw[:,10*j:10*j+10].max(axis=1).transpose(1,2,0))for j in range(41))
 f,p,g=make(data,v);del f
 q=[]
 for l,y,x in p:
  pick=[]
  for i,d in enumerate(data):
   zs=d[0,(d[1]==y)&(d[2]==x)&(d[0]//10==l)]
   pick.extend((int(z),i) for z in zs)
  assert len(set(i for _,i in pick))==1
  z,i=max(pick,key=lambda r:raw[:,r[0],y,x].sum())
  q.append((z//5,y,x,i))
 assert [next(j for j,b in enumerate(q,1)if b[-1]==a[-1])for a in q]==g['owners']
 f={}
 for z in range(0,401,5):
  r=raw[:,z:z+5].astype(np.float32).sum(axis=0).max(axis=0)
  f[f'z{z//5:02}.jpg']=Image.fromarray(np.clip(49*np.log1p(np.maximum(r-75,0)/28),0,255).astype('uint8'))
 return f,q,g
