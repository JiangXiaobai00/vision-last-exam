"""Use res/model10081227.3 and .4 as in NOTICE. Run with numpy, Pillow and OpenCV."""
from pack import *
import cv2
ear,brain=[stl('res/model10081227.%d'%j)for j in [3,4]]
def plane(mesh,y):
 a=mesh[(mesh[:,:,1].min(1)<y)&(mesh[:,:,1].max(1)>y)]
 f=np.roll(a,1,axis=1)
 keep=(a[:,:,1]>y)!=(f[:,:,1]>y)
 i,j=a[keep],f[keep]
 p=i+(y-i[:,1:2])/(j[:,1:2]-i[:,1:2])*(j-i)
 return p[:,[0,2]].reshape(-1,2,2)
def sinogram(edges):
 # Segment length density on an orthographic detector.
 pts=[];wt=[]
 for a,b in edges:
  l=np.linalg.norm(b-a)
  n=max(1,int(np.ceil(l/.015)))
  pts.extend(a+(b-a)*(np.arange(n)[:,None]+.5)/n)
  wt.extend([l/n]*n)
 pts=(np.array(pts)-[18,20])*24
 wt=np.asarray(wt)
 assert np.linalg.norm(pts,axis=1).max()<414
 ans=[]
 for i in range(360):
  x=pts@np.array([np.cos(i*np.pi/360),np.sin(i*np.pi/360)])+415.5
  j=x.astype(int)
  ans.append(np.bincount(j,wt*(j+1-x),832)+np.bincount(j+1,wt*(x-j),832))
 a=np.array(ans)
 return np.rint(255*np.sqrt(a/a.max())).astype('uint8')
if __name__=='__main__':
 for key,y in json.load(open('planes.json')).items():
  Image.fromarray(np.vstack([sinogram(plane(m,y))for m in (ear,brain)])).save(key+'.png')
