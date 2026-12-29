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
"""Append to the source mesh loader; render the two oblique surveys."""
# Shared detector horizontal directions are different. A sees x,y.
# B sees (x+z)/sqrt(2), (x+2y-z)/sqrt(6) in the same frame.
M=np.array([[1.,0,0],[0,1,0],[1,0,1],[1,2,-1]])
M/=np.linalg.norm(M,axis=1)[:,None]
# Published view origins use fixed per-camera translation.
scale=1
origin=(np.min(lo,0)+np.max(hi,0))/2
scale=244/(np.linalg.norm(np.max(hi,0)-np.min(lo,0)))
print('basis',M,'scale',scale)
perm=np.random.default_rng(143542).permutation(N)
def expose(u,v,a):
    A=np.zeros((256,256),float)
    for h in (0,1):
        for w in (0,1):
            r=v.astype(int)+h;c=u.astype(int)+w
            np.add.at(A,(r,c),a*(1-abs(c-u))*(1-abs(r-v)))
    return np.rint(np.sqrt(A/A.max())*65535).astype('uint16')
def render():
    from pathlib import Path
    dest=Path('plates');dest.mkdir(exist_ok=True)
    for i,k in enumerate(names):
        p,a=mass(load(k));x,y,u,v=((p-origin)@M.T*scale+127.5).T
        for tag,im in [('A%02d'%(i+1),expose(x,y,a)),('B%02d'%(perm[i]+1),expose(u,v,a))]:
            Image.fromarray(im).save(dest/(tag+'.png'))
    ans,margin=measure(pts)
    for i,key in enumerate(sorted(ans)):ans[key].insert(0,int(perm[i]+1))
    print(json.dumps(ans))
    Path('survey.json').write_text(json.dumps([ans,(pts-origin).tolist(),scale,margin]))
if __name__=='__main__':render()
