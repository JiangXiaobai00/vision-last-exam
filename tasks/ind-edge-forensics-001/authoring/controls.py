"""Check same layout without access to publication metadata. Grades only after features are fixed."""
from pathlib import Path
import hashlib,os,json,copy,runpy,collections,itertools,struct
from PIL import Image
import numpy as np
d=Path(__file__).resolve().parent.parent
a=d/'environment/assets'
def digest(x):return hashlib.sha256(x).hexdigest()
sig=set();visible={};probe=[]
radius=np.asarray(Image.open(a/'radius.png'))
for f in sorted(a.glob('site_*.png')):
    im=Image.open(f);arr=np.asarray(im)
    assert not im.info and not im.getexif() and im.mode=='RGB' and im.size==(321,321)
    rr,gg,bb=arr.astype('int16').transpose(2,0,1)
    assert not ((rr-gg>0)|(rr-bb>0)).any()
    withheld=(rr!=gg)|(gg!=bb)
    assert np.array_equal(withheld,radius==255)
    assert np.all(arr[withheld]==[26,44,65])
    raw=f.read_bytes();i=8;chunks=[]
    while i<len(raw):
        size=struct.unpack('>I',raw[i:i+4])[0]
        chunks.append((raw[i+4:i+8].decode(),size))
        i+=12+size
    assert i==len(raw) and set(v[0]for v in chunks)=={'IHDR','IDAT','IEND'}
    sig.add((im.size,im.mode,len(raw),tuple(chunks),digest(withheld.tobytes())))
    visible[f.stem]=digest(np.where(withheld[:,:,None],arr,128).tobytes())
    probe.append(f.stem)
assert len(set(visible.values()))==len(sig)==1 and len(probe)==22
# Fixed non-image guesses, no labels as inputs.
fixed={c:{'fields':dict.fromkeys(probe,c)}for c in 'ACFP'}
for pattern in itertools.permutations('ACFP'):
    fixed[''.join(pattern)]={'fields':dict(zip(probe,itertools.cycle(pattern)))}
gold=json.loads((d/'tests/gt.json').read_text())
grade=runpy.run_path(str(d/'tests/evaluate.py'))['grade']
def score(a):
    v=grade(a,gold)
    return sum(v.values()),int(bool(v) and all(v.values()))
assert score(gold)==(22,1)
scores={k:score(a)for k,a in fixed.items()}
assert not any(t[1]for t in scores.values())
n=0
for k in probe:
    for c in set('ACFP')-{gold['fields'][k]}:
        b=copy.deepcopy(gold);b['fields'][k]=c
        assert score(b)==(21,0);n+=1
    for c in [None,True,1,[],{},'',gold['fields'][k].lower(),'AA','X','A ']:
        b=copy.deepcopy(gold);b['fields'][k]=c;assert score(b)==(0,0)
    b=copy.deepcopy(gold);del b['fields'][k];assert score(b)==(0,0)
envmask=collections.Counter(int(z)for z in radius.ravel())
y,x=np.indices(radius.shape)-160
result={'sites':len(probe),'mask_digests':len(set(visible.values())),'red_or_orange_pixels':0,'site_bytes':next(iter(sig))[2],'mask_pixels':envmask[255],'direct_pixels':envmask[0],'pooled_pixels':int(radius.size-envmask[255]-envmask[0]),'substitutions':n,'invalid':len(probe)*10,'omitted':len(probe),'guesses':scores}
for r in [16,32,64,128]:
    v=radius[x*x+y*y<=r*r]
    result[str(r)]=[int((v==0).sum()),int(((v>0)&(v<255)).sum()),int((v==255).sum())]
print(json.dumps(result,indent=2))
