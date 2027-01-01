from trace import local
import numpy as np,cv2
from PIL import Image
def make(data,vol):
 labels=np.zeros(vol.shape[:3],np.uint16)
 for i,d in enumerate(data):
  yy=np.zeros_like(labels,dtype=np.uint8);yy[d[0]//10,d[1],d[2]]=1
  for l,y in zip(labels,yy):l|=cv2.dilate(y,np.ones((5,5),np.uint8)).astype(np.uint16)<<i
 r=np.random.default_rng(394);p=[];g=[]
 for i,d in enumerate(data):
  a=np.unique(np.column_stack([d[0]//10,d[1],d[2]]),axis=0).astype(int)
  v=vol[tuple(a.T)].max(1)
  ok=(labels[tuple(a.T)]==1<<i)&(v>=64)
  a=a[ok];v=v[ok];n=len(a);print(i,n,flush=True);assert n>5
  score=v.copy().astype(float);distance=np.ones(n)*np.inf
  for j in range(4+int(np.log10(n))):
   k=np.argmax(score)
   if distance[k]<15:break
   loc=a[k];p.append(loc.tolist());g.append(i)
   distance=np.minimum(distance,np.linalg.norm((a-loc)*[15,1,1],axis=1))
   score=distance*(1+.15*r.random(n))*np.minimum(v/90,1)
  assert g.count(i)>=2
 order=r.permutation(len(g));p=[p[j]for j in order];g=[g[j]for j in order]
 f={f's{i:02}.jpg':Image.fromarray(np.clip(54*np.log1p(np.maximum(0,w.astype(float)-25)/18),0,255).astype('uint8'))for i,w in enumerate(vol)}
 return f,p,{'owners':[g.index(i)+1 for i in g]}
if __name__=='__main__':print(make(*local())[1:])
