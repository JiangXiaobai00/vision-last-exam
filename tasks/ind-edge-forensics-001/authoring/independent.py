"""Read two original PNGs and a separate V1 registration ledger. No V2 generator, layout, manifest, labels, or assignment file used to match."""
from pathlib import Path
import json,sys,itertools,hashlib
from PIL import Image
import numpy as np
src,d=map(Path,sys.argv[1:])
a=d/'environment/assets'
here=Path(__file__).parent
read=lambda p:json.loads(p.read_text())
refs=read(here/'check.json')
rx=np.asarray(Image.open(a/'radius.png'))
yy,xx=np.indices((321,321))
samples=np.flatnonzero(rx.ravel()==0)
match_idx=np.random.default_rng(8812).choice(samples,4096,replace=False)
frames=[np.array(Image.open(src/f).convert('RGB'))for f in ['p0_8.png','p1_4.png']]
def raw(row):
    _,_,_,x,y,*_=row
    plate=frames[int(row[0] in ['field_01','field_03','field_04','field_07'])]
    rgb=plate[y-160:y+161,x-160:x+161].astype('int16')
    lo=rgb.min(2);hi=rgb.max(2)
    v=rgb.sum(2)-lo-hi
    exclude=hi-lo>=25
    if row[0]=='field_07':exclude[:35,:]=True
    if row[0]=='field_01':exclude[:81,:206]=True
    pad=np.pad(exclude,1)
    bad=np.logical_or.reduce([pad[i:i+321,j:j+321]for i,j in itertools.product(range(3),repeat=2)])
    return v,~bad
def trans(im,op):
    y,x=yy,xx
    if op[0]:x,y=y,x
    if op[1]:y=320-y
    if op[2]:x=320-x
    return im[y,x]
def integral(im):
    return np.pad(im.astype('int64').cumsum(0).cumsum(1),((1,0),(1,0)))
def measure(tab,h):
    u=np.maximum(xx-h,0);v=np.maximum(yy-h,0)
    w=np.minimum(xx+h+1,321);z=np.minimum(yy+h+1,321)
    return tab[z,w]+tab[v,u]-tab[z,u]-tab[v,w]
probes=[raw(row) for row in refs]
ops=list(itertools.product([False,True],repeat=3))
bank=np.stack([trans(z,op).ravel()[match_idx]for z,_ in probes for op in ops])
entries={};seen=set();ci={};valid=(rx!=255);expected=np.full(rx.shape,255,dtype='uint8')
for f in sorted(a.glob('site_*.png')):
    rgb=np.asarray(Image.open(f));gray=rgb[:,:,0].astype('int64')
    assert np.all(rgb[~valid]==[26,44,65]) and np.all(np.ptp(rgb[valid],axis=1)==0)
    dist=np.abs(bank-gray.ravel()[match_idx]).mean(axis=1)
    i,j=dist.argsort()[:2]
    assert dist[i]==0 and dist[j]>0 and i//8 not in seen
    n=i//8;seen.add(n);op=ops[i%8]
    v,good=[trans(im,op) for im in probes[n]]
    assert np.all(good[rx==0]);ci[f.stem]=good.copy();good=(rx==0)
    h=rx.astype('int32');cnt=measure(integral(good),h)
    total=measure(integral(v*good),h)
    assert np.all(cnt[valid]>0)
    assert np.array_equal(((total+cnt//2)//np.maximum(1,cnt))[valid],gray[valid])
    row=refs[n]
    entries[f.stem]=dict(field=row[0],origin=row[3:5],code=row[5],next_MAE=round(float(dist[j]),4),transform=op)
assert len(seen)==len(refs)==22
# Verify that each common footprint really is the smallest allowed scale.
shared=np.logical_and.reduce(list(ci.values())) & ((xx-160)**2+(yy-160)**2>36)
assert np.array_equal(shared,rx==0)
for h in (0,1,2,3,4,5,6,8,10,12,15,18,22,26,30):
    area=measure(integral(np.ones(rx.shape)),h)
    available=measure(integral(shared),h)
    expected[(expected==255)&(available*5>=area)]=h
expected[(xx-160)**2+(yy-160)**2<=36]=255
assert np.array_equal(expected,rx)
assert {k:e['code']for k,e in entries.items()}==read(d/'tests/gt.json')['fields']
out=dict(sites=entries,exact_pixels=int(valid.sum())*len(seen),runnerup=min(z['next_MAE']for z in entries.values()),radius_counts={int(r):int((rx==r).sum())for r in np.unique(rx)})
Path('independent.json').write_text(json.dumps(out,indent=2))
print('PASS',len(entries),out['exact_pixels'],out['runnerup'],out['radius_counts'])
