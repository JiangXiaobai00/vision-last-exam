from pack import *
import cv2
v=np.load('res/ct.npy')[64:192,64:192,64:192]
assert v.dtype==np.uint8 and v.shape==(128,128,128)
images={'stack%d'%i:b.reshape(4,4,128,128).transpose(0,2,1,3).reshape(512,512) for i,b in enumerate(np.split(v,8))}
K=np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8)
def capacity(V,a):
 p=np.zeros_like(V[0]);p[a]=V[0][a];r=[p]
 for z in V[1:]:
  p=np.minimum(cv2.dilate(p,K),z);r.append(p)
 return np.stack(r)
def certify(V,a,h):
 p=np.zeros_like(V[0],bool);p[a]=V[0][a]>=h;r=[p]
 for z in V[1:]:
  q=p.copy();q[:,:-1]|=p[:,1:];q[:,1:]|=p[:,:-1];q[:-1]|=p[1:];q[1:]|=p[:-1]
  p=q&(z>=h);r.append(p)
 return np.stack(r)
rng=np.random.default_rng(172);ans={};rows=[]
w=np.stack([u.reshape(4,128,4,128).transpose(0,2,1,3).reshape(16,128,128) for u in images.values()]).reshape(v.shape)
assert np.array_equal(v,w)
for i in range(24):
 x=4+i%6*20;y=4+i//6*30
 def peak(z,y,x,dy,dx):
  a=v[z,y:y+dy,x:x+dx]
  j,k=np.unravel_index(a.argmax(),a.shape)
  return int(y+j),int(x+k)
 a=peak(0,y,x,30,20)
 b=peak(-1,int(rng.integers(2,102)),int(rng.integers(2,102)),24,24)
 while sum(abs(s-t) for s,t in zip(a,b))>105 or sum(abs(s-t) for s,t in zip(a,b))<40:
  b=peak(-1,int(rng.integers(2,102)),int(rng.integers(2,102)),24,24)
 f=capacity(v,a);h=int(f[-1][b]);g=capacity(v[::-1],b)[::-1]
 n=(np.minimum(f,g)>=h).sum((1,2))
 m=(certify(w,a,h)&certify(w[::-1],b,h)[::-1]).sum((1,2))
 assert (m>0).all() and np.array_equal(n,m) and not certify(w,a,h+1)[-1][b]
 id='Q%02d'%(i+1);ans[id]=[h,int((n[1:-1]==1).sum())];rows.append('%s   %d %d   %d %d'%(id,*a[::-1],*b[::-1]))
print(ans)
if __name__=='__main__':
 for k,u in images.items():Image.fromarray(u).save(k+'.png')
