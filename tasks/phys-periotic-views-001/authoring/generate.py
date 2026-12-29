"""Run with source STL files res/model3245500.0 and .2. Build raster.so via
g++ -O3 -shared -fPIC raster.cc -o raster.so. x,y active image axes, z toward viewer.
"""
from pack import *
from ray import depth
import cv2
def rot(t,k):
 c,s=np.cos(np.deg2rad(t)),np.sin(np.deg2rad(t))
 R=np.array([[c,-s,0],[s,c,0],[0,0,1]])
 return np.roll(np.roll(R,k,axis=0),k,axis=1)
def render(q):
 _,v=depth(q*4+191.5,384,384)
 hit=np.isfinite(v)
 z=np.where(hit,v,0)
 b=np.clip(155+z*.2+np.gradient(z,axis=1)*16-np.gradient(z,axis=0)*22,45,249)
 return np.where(hit,b,0).astype('uint8')
p=[]
for i in [0,2]:
 a=stl('res/model3245500.%d'%i);p.append(a-a.reshape(-1,3).mean(0))
imgs={}
for j,base in enumerate(p):
 imgs[['left','right'][j]]=np.vstack([np.hstack([render(base@rot(k*30,1).T@rot(t,2).T)for k in range(m,m+4,2)])for t in [-25,25]for m in [0,4,8]])
rng=np.random.default_rng(93501);manifest={};ans={};stack=[]
for i in range(18):
 side=int(rng.integers(2));theta=int(rng.integers(12));sign=int(rng.integers(2));pitch=int(rng.choice([-25,25]));roll=int(rng.integers(4))
 phi=int(rng.integers(-7,8));psi=int(rng.integers(-6,7))
 a=p[side]@rot(theta*30+phi,1).T@rot(pitch+psi,2).T
 # registered pair, second view offset by one calibrated azimuth step
 def detail(q):
  v=render(q);h=np.rot90(v,-roll)
  return cv2.resize(h[55:329,55:329],(240,240),interpolation=cv2.INTER_AREA)
 b=p[side]@rot((theta+(1 if sign else -1))*30+phi,1).T@rot(pitch+psi,2).T
 stack.append(np.hstack([detail(a),detail(b)]))
 manifest['V%02d'%(i+1)]=[side,theta,sign,pitch,roll,phi,psi]
 ans['V%02d'%(i+1)]=[side,theta*30,30 if sign else -30,pitch,roll*90]
imgs['archive']=np.vstack([np.hstack(stack[j:j+3]) for j in range(0,18,3)])
if __name__=='__main__':
 for k,v in imgs.items():Image.fromarray(v).save(k+'.png')
 print(json.dumps(manifest))
