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
yy,xx=np.indices((321,321))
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
probes=[raw(row) for row in refs]
ops=list(itertools.product([False,True],repeat=3))
bank=np.stack([trans(z,op).ravel() for z,_ in probes for op in ops]).astype(np.int16)
runs={};seen=set();actual={};hidden={};total=0
rng=np.random.default_rng(140761)
for f in sorted(a.glob('site_*.png')):
    tile=np.asarray(Image.open(f).convert('RGB'))
    pieces=[];indices=set()
    for j,(y,x) in enumerate(itertools.product([0,321],repeat=2)):
        rgb=tile[y:y+321,x:x+321]
        mask=np.ptp(rgb,2)>0
        assert np.all(rgb[mask]==[26,44,65])
        gray=rgb[:,:,0].astype('int16')
        idx=rng.choice(np.flatnonzero(~mask),4096,replace=False)
        mae=np.abs(bank[:,idx]-gray.ravel()[idx]).mean(1)
        b,z=mae.argsort()[:2]
        assert mae[b]==0 and mae[z]>0
        n=int(b//8);op=ops[b%8];indices.add(n)
        val,valid=[trans(u,op) for u in probes[n]]
        assert np.all(valid[~mask]) and np.array_equal(val[~mask],gray[~mask])
        total+=int((~mask).sum())
        pieces.append(dict(op=op,runner=float(mae[z]),pixels=int((~mask).sum())))
        hidden.setdefault(f.stem,[]).append(~valid)
        actual.setdefault(f.stem,[]).append(mask)
    assert len(indices)==1 and n not in seen
    seen.add(n)
    runs[f.stem]=dict(field=refs[n][0],xy=refs[n][3:5],code=refs[n][5],views=pieces)
assert len(runs)==len(refs)==len(seen)==22
buckets={}
for s,masks in actual.items():
    buckets.setdefault(hashlib.sha256(np.stack(masks).tobytes()).hexdigest(),[]).append(s)
assert len(buckets)==2
for group in buckets.values():
    assert len(group)==11 and sorted(runs[s]['code'] for s in group)==sorted('AAAAAACFFFP')
    req=np.any([hidden[s] for s in group],axis=0) | ((yy-160)**2+(xx-160)**2<=9)
    for s in group:assert np.array_equal(req,actual[s])
assert {k:e['code'] for k,e in runs.items()}==read(d/'tests/gt.json')['fields']
manifest=read(d/'authoring/manifest.json')
for s,m in manifest.items():
    assert m['xy']==runs[s]['xy']
    for t,v in zip(m['views'],runs[s]['views'],strict=True):
        q=yy*321+xx
        assert np.array_equal(np.rot90(q.T if t>=4 else q,t%4),trans(q,v['op']))
result=dict(observations=88,direct_including_repeats=total,minimum_runner_up_MAE=min(a['runner'] for r in runs.values() for a in r['views']),sites=runs)
Path('independent.json').write_text(json.dumps(result,indent=2))
print('PASS',total,result['minimum_runner_up_MAE'])
