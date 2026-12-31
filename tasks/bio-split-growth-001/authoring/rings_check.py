"""Recount the age field by ray crossing and test polar baselines. Arguments are task folder and LabelMe annual_rings/gt1.json."""
import numpy as np,json,sys,cv2,ast
from pathlib import Path as P
t=P(sys.argv[1])
points=np.array(ast.literal_eval('['+next(s for s in (t/'instruction.md').read_text().splitlines() if s.startswith('('))+']'))
gt=np.array(json.loads((t/'tests/gt.json').read_text())['offsets'])
a=json.loads(P(sys.argv[2]).read_text())
p=[np.array(m['points'],float)-[650,0]for m in sorted(a['shapes'],key=lambda u:int(u['label']))]
def checks(xy):
 contain=[];margins=[]
 for verts in p:
  u,v=verts,np.roll(verts,-1,axis=0)
  d=v-u
  den=np.maximum(np.sum(d*d,axis=1),1e-12)
  num=[];margin=[]
  for x,y in xy:
   f=((y<u[:,1])!=(y<v[:,1]))
   num.append(((x<u[f,0]+(y-u[f,1])*d[f,0]/d[f,1]).sum()%2))
   w=np.clip(((np.array([x,y])-u)*d).sum(axis=1)/den,0,1)
   margin.append(np.linalg.norm(u+d*w[:,None]-[x,y],axis=1).min())
  contain.append(num);margins.append(margin)
 return np.array(contain).T,np.min(margins,axis=0)
c,m=checks(points);n=np.sum(1-c,axis=1)
assert np.all(np.diff(c,axis=1)>=0) and np.array_equal(n-n[0],gt)
print('57 consistent, distinct bands, min margin, anchor count',len(set(n)),m.min(),n[0])
for j in (12,20,21,35):print(j,points[j-1],n[j-1],gt[j-1],round(m[j-1],2))
I=[cv2.imread(str(t/'environment/assets'/f'{name}.jpg'),0)for name in ('west','east')]
J=np.hstack((I[0][:,:1890],I[1]))
print('overlap error',np.mean(np.abs(I[0][:,1890:].astype(float)-I[1][:,:200])))
# Give the null models the approximate pith too.
o=np.array([1988,1580]);d=points-o;rad=np.linalg.norm(d,axis=1)
alpha=np.arctan2(d[:,1],d[:,0])
r=np.arange(1830);phi=np.linspace(-np.pi,np.pi,1440,endpoint=False)
j=cv2.remap(J,(o[0]+np.outer(np.cos(phi),r)).astype('f'),(o[1]+np.outer(np.sin(phi),r)).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
print('expected exact 57; polar median peak count, trough count and radial fit')
print('linear matches',[int(np.sum(gt==np.rint((rad-rad[0])/width)))for width in (40,50,60,70,80,90)])
for w in [1,5,15,45,180]:
 f=np.array([np.median(j[np.abs(np.angle(np.exp(1j*(phi-a))))<=np.deg2rad(w)],axis=0)for a in alpha]).astype('f')
 for sigma in (3,5,9,15):
  h=cv2.GaussianBlur(f,(sigma*8+1,1),sigma)
  def count(x):
   n=np.sum((x[:,1:-1]>x[:,:-2])&(x[:,1:-1]>=x[:,2:])&(r[None,1:-1]<rad[:,None]),axis=1);return int((n-n[0]==gt).sum())
  print(w,sigma,count(h),count(-h))
