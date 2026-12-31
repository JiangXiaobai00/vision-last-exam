"""Recalculate every V3 contextual value without either paper or any author metadata."""
from pathlib import Path
from PIL import Image
import numpy as np,json
a=Path(__file__).resolve().parent.parent/'environment/assets'
radius=np.asarray(Image.open(a/'radius.png'))
rr,cc=np.where((radius>0)&(radius<255))
sizes=radius[rr,cc].astype('int64')
y1=np.maximum(0,rr-sizes);y2=np.minimum(321,rr+sizes+1)
x1=np.maximum(0,cc-sizes);x2=np.minimum(321,cc+sizes+1)
direct=(radius==0)
def sums(z):
 t=np.pad((np.array(z,dtype='int64')*direct).cumsum(1).cumsum(0),((1,0),(1,0)))
 return (t[y2,x2]-t[y2,x1])-(t[y1,x2]-t[y1,x1])
den=sums(np.ones(radius.shape))
assert (den>0).all()
files=sorted(a.glob('site_*.png'))
assert len(files)==22
for f in files:
 rgb=np.asarray(Image.open(f));gray=rgb[:,:,0]
 assert np.array_equal(gray[rr,cc],(sums(gray)+den//2)//den)
 assert np.array_equal(radius==255,np.ptp(rgb,axis=2)!=0)
print(json.dumps(dict(mean_values_verified=int(len(den)*len(files)),mean_values_per_site=int(len(den)),direct_count=int(direct.sum()),missing_count=int((radius==255).sum()),min_denominator=int(den.min()),sites=len(files))))
