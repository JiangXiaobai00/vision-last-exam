"""Independent graph and source-face audit. Provide HYLO and the task root."""
from pathlib import Path as P
import os,sys,json,itertools,struct,lzma,collections
import numpy as np
from PIL import Image
root=P(os.environ['HYLO'])
T=P(sys.argv[1])
ids=[6,3,9,11,7,2,0,10,1,12,8,13]
def label(i,j):return tuple(sorted((ids.index(i)+1,ids.index(j)+1)))
w={label(e['frag_i'],e['frag_j']):e['area'] for e in json.loads((root/'gt/adjacency.json').read_text())['edges']}
def test(weights,name):
    # Include/skip each actual contact. No recursion over vertex numbers.
    sets=[(frozenset(),(),0.0)]
    for e,s in sorted(weights.items()):
        sets.extend([(used.union(e),plan+(e,),cost+s) for used,plan,cost in sets if used.isdisjoint(e)])
    ranked=sorted(sets,key=lambda v:-v[-1])
    print(name,len(ranked),[(round(sc,8),p) for u,p,sc in ranked[:3]])
    return ranked[0][1]
best=test(w,'release')
assert list(map(list,best))==json.loads((T/'tests/gt.json').read_text())['plan']
raw={}
visible={}
heights={}
rng=np.random.default_rng(4721)
assert rng.permutation(sorted(ids)).tolist()==ids
for j,i in enumerate(ids,1):
    M=np.linalg.qr(rng.normal(size=(3,3)))[0]*rng.choice([-1,1],3)
    if np.linalg.det(M)<0:M[:,2]*=-1
    files=sorted((root/'gt/contact_faces').glob('contact_%02d_*.hfc.xz'%i))
    if not files:continue
    b=lzma.decompress((root/f'fragments/frag_{i:02d}.hfm.xz').read_bytes())
    n=struct.unpack_from('<I',b,5)[0]
    origin=np.array(struct.unpack_from('<3d',b,13))
    scale=struct.unpack_from('<d',b,37)[0]/65535
    v=(np.frombuffer(b,'<u2',count=3*n,offset=45).reshape(-1,3)*scale+origin)@M
    faces=np.frombuffer(b,'<u4',offset=45+n*6).reshape((-1,3))
    scans=[]
    for view in sorted((T/'environment/assets').glob(f'p{j:02d}_*.png')):
        coords=view.stem.split('_')[1]
        scans.append(([ord(c)-120 for c in coords],1 if 'high' in view.stem else -1,np.array(Image.open(view))))
    for f in files:
        b=lzma.decompress(f.read_bytes())
        parent,k=struct.unpack_from('<II',b,4)
        assert i==parent
        idx=np.frombuffer(b,'<u4',offset=12)
        assert len(idx)==k and k==len(np.unique(idx))
        tri=v[faces[idx]]
        a,b,c=np.linalg.norm(tri-np.roll(tri,1,axis=1),axis=2).T
        s=(a+b+c)/2
        area=np.sqrt(np.maximum(0,s*(s-a)*(s-b)*(s-c)))
        key=label(i,int(f.name.split('.')[0].split('_')[-1]))
        raw[key]=float(area.sum())
        heights[key]=float(area[area>=1/2048**2].sum())
        centre=tri.mean(1)
        error=np.full(len(centre),np.inf)
        for axes,sign,q in scans:
            u,vv,z=centre[:,axes].T
            x,y=np.rint(np.array([u,vv])*2048+1023.5).astype(int)
            d=q[y,x].astype(float)
            error=np.minimum(error,np.where(d==0,np.inf,np.abs((d-32768)*sign/65536-z)))
        visible[key]=float(area[error<1/2048].sum())
        if key in best:print(key,len(area),round(w[key],8),round(raw[key],8),round(visible[key]/raw[key],4),flush=True)
assert raw.keys()==w.keys()
assert test(raw,'triangles')==best
test(heights,'omit subpixel triangles')
test(visible,'face centroids supported in parent views')
print('largest nonselected area',max(x for e,x in w.items()if e not in best))
print('maximum absolute discrepancy',max((abs(raw[e]-w[e]),e) for e in w))
alternate=((1,7),(3,11),(4,9),(5,8))
for name,edges in [('release',w),('face sum',raw)]:
    print(name,'trial total',sum(edges[q]for q in alternate),'correct total',sum(edges[q]for q in best))
    print('weights',[(q,round(edges[q],8))for q in sorted(set(best+alternate))])
    seen=set()
    greedy=[]
    for e,weight in sorted(edges.items(),key=lambda p:-p[1]):
        if seen.isdisjoint(e):
            greedy.append(e)
            seen.update(e)
    print('greedy',greedy,sum(edges[e]for e in greedy))
