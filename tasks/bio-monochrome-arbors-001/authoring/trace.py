import numpy as np,random
from PIL import Image
def generate(data,vol):
 rng=np.random.default_rng(790)
 imgs={};frames=vol.shape[0]
 for i,f in enumerate(vol):
  img=Image.fromarray(np.clip(57*np.log1p(np.maximum(0,f.astype(float)-31)/20),0,255).astype('uint8'))
  imgs[f's{i:02}.jpg']=img
 arr=[];gold=[];audit=[]
 for i,d in enumerate(data):
  q=np.unique(np.column_stack([d[0]//10,d[1],d[2]]),axis=0)
  # Strictly one instance on the whole projected 5x5 patch.
  lab=labels[q[:,0],q[:,1],q[:,2]]
  col=vol[q[:,0],q[:,1],q[:,2]]
  keep=(lab==(1<<i))&(col.max(1)>110)
  x=q[keep].astype(int);v=col[keep].astype(float)
  if len(x)<800:continue
  # spread the points within each arbor
  distance=np.ones(len(x));points=[]
  for k in range(5):
   j=np.argmax(distance*(1+rng.uniform(0,.05,len(x))))
   if k and distance[j]<14:break
   points.append(x[j].tolist());arr.append(x[j].tolist());gold.append(i)
   sep=np.linalg.norm((x-x[j])*[12,1,1],axis=1)
   distance=sep if not k else np.minimum(distance,sep)
  audit.append((i,len(x),np.median(v/v.sum(1)[:,None],axis=0).round(2).tolist(),points))
 order=rng.permutation(len(arr));return imgs,[arr[j]for j in order],[gold[j]for j in order],audit
def run(data,vol):
 import cv2
 global labels
 labels=np.zeros(vol.shape[:3],np.uint16)
 for i,d in enumerate(data):
  yy=np.zeros_like(labels,dtype=np.uint8);yy[d[0]//10,d[1],d[2]]=1
  for l,y in zip(labels,yy):l|=cv2.dilate(y,np.ones((5,5),np.uint8)).astype(np.uint16)<<i
 return generate(data,vol)
def local():
 return [*dict(np.load('gt.npz')).values()],np.stack([np.load('p%03d.npy'%i).transpose(1,2,0)for i in range(0,401,10)])
if __name__=='__main__':
 a,b,g,r=run(*local());print(*r,sep='\n')
 Image.fromarray(np.array([np.array(q)for q in a.values()]).max(0)).resize((600,658)).save('fly.jpg',quality=95)
