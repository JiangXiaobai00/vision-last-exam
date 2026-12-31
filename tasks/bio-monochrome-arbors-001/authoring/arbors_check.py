"""Audit five-section probes against original full-depth expert labels and delivered grayscale.
Run with the original sparse masks gt.npz (np.savez of np.array(np.nonzero(mask))
per source instance), then pass the task root and gt.npz as arguments.
"""
import sys,json,ast,collections
from pathlib import Path as P
from PIL import Image
import numpy as np
t=P(sys.argv[1]);data=list(dict(np.load(sys.argv[2])).values())
q=np.array(ast.literal_eval('['+next(l for l in (t/'instruction.md').read_text().splitlines() if l.startswith('('))+']'))
vol=np.stack([np.array(Image.open(f))for f in sorted((t/'environment/assets').glob('z*.jpg'))])
assert vol.shape==(81,982,895)
ref=json.loads((t/'tests/gt.json').read_text())['owners']
occ=np.zeros_like(vol,np.uint16)
for i,d in enumerate(data):np.bitwise_or.at(occ,(d[0]//5,d[1],d[2]),1<<i)
owner=[]
for z,y,x in q:
 b=int(occ[z,y,x]);assert b and not b&(b-1)
 assert np.bitwise_or.reduce(occ[z//2*2:z//2*2+2,y-2:y+3,x-2:x+3].ravel())==b
 owner.append(b.bit_length()-1)
assert [1+owner.index(i)for i in owner]==ref
print('instances',len(set(owner)),'sites',len(q),'brightness',np.percentile(vol[tuple(q.T)],[0,25,50,95,100]),'background',np.percentile(vol,[50,90,98,99,99.9]))
from itertools import product
res=[]
moves=[(a*1024+b)*1024+c for a,b,c in product([-1,0,1],repeat=3) if (a,b,c)!=(0,0,0)]
def encode(z,y,x):return (int(z)*1024+int(y))*1024+int(x)
def unpack(u):return u//1048576,(u//1024)%1024,u%1024
for i,d in enumerate(data):
 lut={encode(*p) for p in d.T}
 src={}
 for n,(z,y,x) in enumerate(q,1):
  if owner[n-1]==i:src[n]=set(encode(k,y,x)for k in range(5*z,5*z+5))&lut
 hits={u:n for n,s in src.items() for u in s}
 def reach(n,far=False):
  prev={u:None for u in src[n]};todo=collections.deque(src[n]);r={}
  while todo:
   u=todo.popleft()
   if u in hits and hits[u] not in r and hits[u]!=n:
    h=hits[u];p=u;path=[]
    while p is not None:path.append(unpack(p));p=prev[p]
    path=np.asarray(path)[::-1];path[:,0]//=5
    v=vol[tuple(path.T)]
    ov=np.sum(occ[tuple(path.T)]!=(1<<i))
    r[h]=(len(path)-1,int(ov),int(v.min()),int(np.median(v)),int((v<18).sum()))
    if not far:break
   for step in moves:
    w=u+step
    if w in lut and w not in prev:todo.append(w);prev[w]=u
  return r
 root=min(src);paths=reach(root,True)
 print('cell',root,'linked',len(paths)+1,'/',len(src),'isolated',sorted(set(src)-set(paths)-{root}))
 for n in src:
  near=reach(n)
  if n in (37,51,65):print('nearest same-cell site, steps, projected overlaps, min, median, dark',n,near)
  res.append([n,near])
print('all nearest paths observed',sum(bool(x)for n,x in res),'of',len(res))
print('nearest-path quantiles for steps/overlap/min/median/dark',np.percentile([next(iter(x.values())) for n,x in res if x],[0,50,100],axis=0))
