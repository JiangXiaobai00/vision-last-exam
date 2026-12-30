from wh33 import *
import random
def build():
 p=next(Path('.').glob('33-014*.ply'),Path('thirtythree.ply'))
 v,s,j,pairs,z,h=height(p)
 r=random.Random(549);pairs=[t for t in pairs if t[-1]>=40]
 ids=sorted(set(q for u,w,*_ in pairs for q in [u,w]));r.shuffle(ids);r.shuffle(pairs);table=[]
 for i in ids:
  m=(j==i);assert len(np.unique(s[m]))==1
  # Maximal clearance in projected area
  a=np.zeros_like(h);xy=np.rint(v[m,:2]).astype(int);a[xy[:,1],xy[:,0]]=1
  b=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
  dist=cv2.distanceTransform(b,cv2.DIST_L2,5)
  y,x=np.unravel_index(dist.argmax(),a.shape);assert dist[y,x]>5
  q=np.argmin(np.linalg.norm(v[:,:2]-[x,y],axis=1));assert j[q]==i
  table.append((int(x),int(y)))
 tests=[];g=[]
 for u,w,t1,t2,c in pairs:
  a,b=ids.index(u)+1,ids.index(w)+1
  tests.append(sorted((a,b)));g.append(a if t1>t2 else b)
 return z,h,table,tests,{'later':g}
if __name__=='__main__':print(build()[2:])
