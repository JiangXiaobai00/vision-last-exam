"""No metadata used for matching. Match exact, non-flat 5x5 directly sampled patches under D4."""
from pathlib import Path
import itertools,json,numpy as np,cv2 as cv,collections
from PIL import Image
a=Path(__file__).resolve().parent.parent/'environment/assets'
from align import combine
def feature(f):
 g,_=combine(np.asarray(Image.open(f).convert("RGB")))
 z=np.maximum(0,g).astype("uint8")
 mask=cv.erode((g>=0).astype('uint8'),np.ones((5,5),'uint8'),borderType=cv.BORDER_CONSTANT,borderValue=0)
 # canonical orientation via unique corners. No lossy descriptor is used for matching.
 yy,xx=np.where(mask)
 v=np.lib.stride_tricks.sliding_window_view(z,(5,5))[yy-2,xx-2]
 corner=v[:,[0,0,4,4],[0,4,4,0]]
 select=(np.diff(np.sort(corner,1),axis=1).min(axis=1)>0)&(np.ptp(v,axis=(1,2))>=18)
 v=v[select];yy=yy[select];xx=xx[select]
 out={}
 for t in range(8):
  w=np.rot90(v.transpose(0,2,1) if t>=4 else v,t%4,axes=(1,2))
  sel=np.nonzero((w[:,0,0]==w[:,::4,::4].min((1,2)))&(w[:,0,4]<w[:,4,0]))[0]
  for i,p in zip(sel,w[sel]):
   key=p.tobytes()
   out[key]=(int(xx[i]),int(yy[i]),t) if key not in out else None
 return out
def mat(t):
 return np.linalg.matrix_power(np.array([[0,1],[-1,0]]),t%4)@(np.array([[0,1],[1,0]]) if t>=4 else np.eye(2,dtype=int))
ms=[mat(t)for t in range(8)]
f={k.stem:feature(k)for k in sorted(a.glob('site*.png'))}
edges=[];components=[{k}for k in f]
for k,h in itertools.combinations(f,2):
 common=f[k].keys()&f[h].keys()
 if len(common)<10:continue
 votes=collections.Counter()
 for patch in common:
  u=f[k][patch];v=f[h][patch]
  if u is None or v is None:continue
  M=ms[u[2]].T@ms[v[2]]
  delta=np.array(u[:2])-160-M@(np.array(v[:2])-160)
  votes[tuple(map(int,[*M.flat,*delta]))]+=1
 if votes and votes.most_common(1)[0][1]>=10:
  motion,count=votes.most_common(1)[0]
  edges.append([k,h,list(motion),count])
  x=next(c for c in components if k in c);y=next(c for c in components if h in c)
  if x!=y:x.update(y);components.remove(y)
graph=dict(edges=edges,components=[sorted(c)for c in components])
print(json.dumps(graph,indent=2))
