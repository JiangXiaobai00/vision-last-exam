from wedge33 import *
from collections import Counter
def height(path):
 v,s,j=parse(path)
 raw=Path(path).read_bytes();nf=int(raw.split(b'element face ')[1].split(b'\n')[0])
 face=np.ndarray((nf,3),'<i4',buffer=raw,offset=len(raw)-nf*13+1,strides=(13,4))
 a=j[face];a.sort(axis=1);l=a[(a[:,0]>1)&(a[:,0]!=a[:,2])]
 c=Counter(zip(l[:,0].tolist(),l[:,2].tolist()))
 step={i:int(s[j==i][0])for i in np.unique(j)}
 pairs=[(u,w,step[u],step[w],count)for (u,w),count in sorted(c.items())if count>=14 and step[u]!=step[w]]
 # Integer raster with barycentric linear heights.
 q=v.copy();q[:,0]=(q[:,0]+31)*50;q[:,1]=(22-q[:,1])*50
 im=np.zeros((2300,3300),np.float32)
 for start in range(0,nf,30000):
  f=q[face[start:start+30000]];A=f[:,0];B=f[:,1]-A;C=f[:,2]-A
  x0=np.ceil(f[:,:,0].min(1)).astype(int);x1=np.floor(f[:,:,0].max(1)).astype(int)
  y0=np.ceil(f[:,:,1].min(1)).astype(int);y1=np.floor(f[:,:,1].max(1)).astype(int)
  det=B[:,0]*C[:,1]-B[:,1]*C[:,0];det[det==0]=np.nan
  for i in range(min(16,max(x1-x0)+1)):
   for h in range(min(16,max(y1-y0)+1)):
    x=x0+i;y=y0+h;dx=x-A[:,0];dy=y-A[:,1]
    u=(dx*C[:,1]-dy*C[:,0])/det;w=(dy*B[:,0]-dx*B[:,1])/det
    good=(x<=x1)&(y<=y1)&(u>=0)&(w>=0)&(u+w<=1)
    im[y[good],x[good]]=(A[:,2]+B[:,2]*u+C[:,2]*w)[good]+2.4
 y,x=np.gradient(cv2.GaussianBlur(im,(5,5),1)*50)
 view=np.clip(140+115*(x-y),0,255).astype('uint8');view[im==0]=0
 return q,s,j,pairs,im,view
if __name__=='__main__':
 v,s,j,pairs,im,view=height('thirtythree.ply');print(len(pairs),pairs[:12]);cv2.imwrite('wg33.jpg',cv2.resize(view,(780,612)))
