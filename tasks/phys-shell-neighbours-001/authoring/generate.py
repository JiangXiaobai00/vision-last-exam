from pack import *
import zipfile
Z=zipfile.ZipFile('res/model5539406.7')
names=sorted(k for k in Z.namelist() if k.startswith('Shell Fragment ') and k.endswith('.stl'))
np.random.default_rng(5539406).shuffle(names)
def load(k):
 b=Z.read(k)
 if b.startswith(b"solid ascii"):
  v=np.array([line.split()[1:] for line in b.splitlines() if line.strip().startswith(b"vertex")],float).reshape(-1,3,3)
  assert len(v)==b.count(b"endfacet")
  return v
 a=np.frombuffer(b,dtype=[("n","<f",(3,)),("v","<f",(3,3)),("x","<u2")],offset=84,count=int.from_bytes(b[80:84],"little"))
 assert len(a)==int.from_bytes(b[80:84],'little')
 return a['v'].astype(float)
def mass(t):
 ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*0.5
 return t.mean(axis=1),ar
pts=[];lo=[];hi=[]
for k in names:
 t=load(k);p,a=mass(t);pts.append(np.average(p,axis=0,weights=a));lo.append(p.min(0));hi.append(p.max(0))
N=len(names);pts=np.array(pts)
print(N,np.min(lo,0),np.max(hi,0))
def measure(c):
 d=np.linalg.norm(c[:,None]-c[None,:],axis=-1)
 o=np.argsort(d,axis=1)
 s=np.sort(d,axis=1)
 return {'F%02d'%(i+1):[int(a+1),int(b+1)]for i,(a,b) in enumerate(o[:,1:3])},np.diff(s[:,1:4],axis=1).min()
ans,margin=measure(pts)
for L in [256,512,768]:
 start=np.min(lo,0)
 scale=(L-4)/np.max(np.max(hi,0)-start)
 images={};re=[]
 for i,k in enumerate(names):
  p,a=mass(load(k));x,y,z=((p-start)*scale+1).T
  def expose(u,v):
   A=np.zeros((L,L),float)
   for h in (0,1):
    for w in (0,1):
     r=v.astype(int)+h;c=u.astype(int)+w
     np.add.at(A,(r,c),a*(1-abs(c-u))*(1-abs(r-v)))
   return np.rint(np.sqrt(A/A.max())*65535).astype('uint16')
  img=np.hstack((expose(x,y),expose(x,z)))
  images['F%02d'%(i+1)]=img
  def moment(q):return np.average(np.arange(L),weights=q)
  xy,xz=np.hsplit((img.astype(float)/65535)**2,2)
  re.append([(moment(xy.sum(0))+moment(xz.sum(0)))/2,moment(xy.sum(1)),moment(xz.sum(1))])
 re=(np.array(re)-1)/scale+start
 err=np.linalg.norm(re-pts,axis=1).max()
 print('L',L,'margin',margin,'err',err,'ratio',margin/err)
 if 4*err<margin and measure(re)[0]==ans:break
else:raise ValueError
print(ans)
if __name__=='__main__':
 for k,u in images.items():Image.fromarray(u).save(k+'.png')
