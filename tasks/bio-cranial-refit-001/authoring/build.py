from pathlib import Path
T=Path(__file__).resolve().parents[1]
A=T/'environment/assets'
from pathlib import Path as P
import lzma,struct,json,os
import numpy as np
root=P(os.getenv('HYLO','data/23074709/data/test/000103638/v00'))
def fetch(i):
    name=f'frag_{i:02d}'
    b=lzma.open(root/'fragments'/(name+'.hfm.xz'),'rb').read()
    fmt,n,m,x,y,z,scale=struct.unpack_from('<BII4d',b,4)
    assert fmt==1 and len(b)==45+6*n+12*m
    v=np.frombuffer(b,'<u2',3*n,45).reshape(-1,3)*scale/65535+[x,y,z]
    triangles=np.frombuffer(b,'<u4',3*m,45+6*n).reshape(-1,3)
    j=json.loads((root/'gt/transforms.json').read_text())['fragments'][name]
    return v,triangles,np.array(j['R']),np.array(j['t'])

from PIL import Image
# Six height scans. Rasterise only triangle bounding boxes, in bounded blocks.
def projection(v,f):
    img=np.zeros((2048,2048),dtype=np.uint16)
    xy=v[:,:2]*2048+1023.5
    assert xy.min()>0 and xy.max()<2047
    for j in range(0,len(f),8192):
        ids=f[j:j+8192]
        arr=xy[ids]
        lo=np.ceil(arr.min(axis=1)).astype(int)
        extent=(np.floor(arr.max(axis=1)).astype(int)-lo+1).clip(min=0)
        n=extent.prod(axis=1)
        if n.sum()==0: continue
        h=np.repeat(np.arange(len(n)),n)
        offset=np.arange(len(h))-(np.cumsum(n)-n)[h]
        x=lo[h,0]+offset%extent[h,0]
        y=lo[h,1]+offset//extent[h,0]
        a,b,c=arr.transpose(1,2,0)
        u=b-a
        w=c-a
        dx=x-a[0,h]
        dy=y-a[1,h]
        den=(u[0]*w[1]-u[1]*w[0])[h]
        with np.errstate(divide='ignore',invalid='ignore'):
            m=(dx*w[1,h]-dy*w[0,h])/den
            r=(dy*u[0,h]-dx*u[1,h])/den
            good=(m>=0)&(r>=0)&(m+r<=1)
        za,zb,zc=v[ids,2].T
        h=h[good]
        z=za[h]+(zb[h]-za[h])*m[good]+(zc[h]-za[h])*r[good]
        np.maximum.at(img,(y[good],x[good]),np.rint(32768+z*65536).astype(np.uint16))
    return img

rng=np.random.default_rng(4721)
pool=rng.permutation([0,1,2,3,6,7,8,9,10,11,12,13]).tolist()
data=json.loads((root/'gt/adjacency.json').read_text())
edges={}
for e in data['edges']:
    a,b=sorted(pool.index(e['frag_'+i])+1 for i in 'ij')
    edges[a,b]=e['area']

def plans(left):
    if not left:
        yield (0.0,[])
        return
    a=left[0]
    yield from plans(left[1:])
    for b in left[1:]:
        if (a,b) in edges:
            for total,p in plans([i for i in left[1:] if i!=b]):
                yield total+edges[a,b],[[a,b]]+p

ranked=sorted(plans(list(range(1,len(pool)+1))),reverse=True)
assert ranked[0][0]>ranked[1][0]
ans=ranked[0][1]
for number,i in enumerate(pool,1):
    v,f,_,_=fetch(i)
    # Independent scanner frames, preserving handedness and physical scale.
    M=np.linalg.qr(rng.normal(size=(3,3)))[0]
    signs=rng.choice([-1,1],3)
    M=M*signs
    if np.linalg.det(M)<0:M[:,2]*=-1
    v=v@M
    for j,name in enumerate(('xyz','yzx','zxy')):
        q=np.roll(v,-j,axis=1)
        for face,sign in [('high',1),('low',-1)]:
            grid=projection(q*[1,1,sign],f)
            Image.fromarray(grid).save(A/f'p{number:02d}_{name}_{face}.png')
(T/'tests/gt.json').write_text(json.dumps({'plan':ans})+'\n')
