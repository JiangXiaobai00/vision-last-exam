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
def profile(edges,scale=32):
 a=np.zeros((24*scale,24*scale),'uint8')
 cv2.polylines(a,list(np.rint((edges-[6,8])*scale*256).astype('int32')),False,255,1,cv2.LINE_AA,8)
 return a
def pair(y):
 p,q=plane(ear,y),plane(brain,y)
 return p,q
def draw(p,q):
 a,b=profile(p),profile(q)
 return np.stack((a,b,np.maximum(a//3,b//2)),axis=2)
if __name__=='__main__':
 for key,y in json.load(open('planes.json')).items():Image.fromarray(draw(*pair(y))).save(key+'.png')
