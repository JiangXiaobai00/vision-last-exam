"""Cross sections of the published Therizinosaurus claw. Use res/model5010412.0.
Run with numpy, Pillow and OpenCV. No private annotation is needed."""
from pack import *
import cv2
v=stl('res/model5010412.0')
# Fixed unit basis with a reproducible sign convention
B=np.linalg.eigh(np.cov(v.reshape(-1,3).T))[1]
B*=np.sign(B[[1,2,0],[0,1,2]])
A=v@B
def section(z):
 a=A[(A[:,:,2].min(1)<z)&(A[:,:,2].max(1)>z)]
 q=np.roll(a,-1,axis=1);j=(a[:,:,2]<z)!=(q[:,:,2]<z)
 m,n=a[j],q[j]
 p=(m+(z-m[:,2:3])/(n[:,2:3]-m[:,2:3])*(n-m))[:,:2].reshape(-1,2,2)
 E={}
 for u,w in p:
  i,h=tuple(u.round(8)),tuple(w.round(8))
  if i==h:continue
  E.setdefault(i,[]).append(h);E.setdefault(h,[]).append(i)
 if any(len(L)!=2 for L in E.values()):return None
 r=[min(E)];prev=None
 while len(r)<=len(E):
  nxt=next(f for f in E[r[-1]] if f!=prev)
  if nxt==r[0]:break
  prev=r[-1];r.append(nxt)
 if len(r)!=len(E):return None
 return np.array(r)
def angle(p):
 u=p-p.mean(0);w=np.roll(u,-1,axis=0)
 a,b=u.T;c,d=w.T;h=a*d-c*b;Area=h.sum()/2
 center=((u+w)*h[:,None]).sum(0)/(6*Area)
 def moment(x,y):return ((x*x+x*y+y*y)*h).sum()/(12*Area)
 ab=((2*a*b+a*d+c*b+2*c*d)*h).sum()/(24*Area)
 Q=np.array([[moment(a,c),ab],[ab,moment(b,d)]])-np.outer(center,center)
 return Q
def scan(p,t):
 R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
 a=p@R;a=255.5+(a-(a.min(0)+a.max(0))*.5)*(460/np.ptp(a,axis=0).max())
 points=a-255.5
 area=angle(points)
 detector=np.arange(832)-415.5
 rows=[]
 for angle_deg in range(0,180,15):
  c,s=np.cos(np.deg2rad(angle_deg)),np.sin(np.deg2rad(angle_deg))
  x,y=(points@np.array([[c,-s],[s,c]])).T
  u,w=np.roll(x,-1),np.roll(y,-1)
  assert max(abs(x))<415
  lengths=np.zeros(832)
  for i in np.flatnonzero((detector>=x.min())&(detector<=x.max())):
   h=detector[i]
   m=(x>h)!=(u>h)
   r=np.sort(y[m]+(w[m]-y[m])*(h-x[m])/(u[m]-x[m]))
   lengths[i]=(r[1::2]-r[::2]).sum()
  rows.append(np.rint(65535*np.exp(-lengths/100)).astype('uint16'))
 return np.array(rows),area
def read(Q):
 e,U=np.linalg.eigh(Q);t=np.rad2deg(np.arctan2(*U[::-1,1]))%180
 return np.array([t/10,np.log2(e[1]/e[0])*4])
def label(d):
 a=np.floor(d+.5).astype(int);return [int(a[0]%18*10),int(a[1])]
if __name__=='__main__':
 for k,(z,t) in json.load(open("planes.json")).items():
  im,Q=scan(section(z),t);Image.fromarray(im).save(k+'.png');print(k,label(read(Q)))
