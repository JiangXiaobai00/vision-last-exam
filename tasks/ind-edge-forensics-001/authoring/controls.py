"""Metadata, layout and post-alignment diagnostics. No model calls."""
from pathlib import Path
import hashlib,os,json,copy,runpy,collections,itertools,struct
from PIL import Image
import numpy as np
from align import combine
d=Path(__file__).resolve().parent.parent
a=d/'environment/assets'
def digest(x):return hashlib.sha256(x).hexdigest()
sig=set();before={};after={};probe=[];turns={}
for f in sorted(a.glob('site_*.png')):
    im=Image.open(f);arr=np.asarray(im.convert('RGB'))
    assert not im.info and not im.getexif() and im.mode=='P' and im.size==(642,642)
    withheld=np.ptp(arr,axis=2)!=0
    assert np.array_equal(withheld,np.asarray(im)==0)
    assert np.all(arr[withheld]==[26,44,65])
    raw=f.read_bytes();i=8;chunks=[]
    while i<len(raw):
        size=struct.unpack('>I',raw[i:i+4])[0]
        chunks.append((raw[i+4:i+8].decode(),size))
        i+=12+size
    assert i==len(raw) and set(v[0]for v in chunks)=={'IHDR','IDAT','IEND','PLTE'}
    sig.add((im.size,im.mode,len(raw),tuple(chunks),digest(bytes(im.getpalette()))))
    before[f.stem]=digest(withheld.tobytes())
    gray,info=combine(arr)
    after[f.stem]=digest((gray<0).tobytes())
    turns[f.stem]=tuple(t['turn'] for t in info)
    probe.append(f.stem)
assert len(sig)==1 and len(set(before.values()))==2 and len(probe)==22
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
def group(z):
    counts=[collections.Counter(gold['fields'][s] for s,val in z.items() if val==x) for x in sorted(set(z.values()))]
    upper=sum(max(row.values()) for row in counts)
    return dict(counts=counts,majority_ceiling=upper,all_correct=int(upper==22))
views=dict(raw_mask=group(before),aligned_mask=group(after),matched_turns=group(turns))
assert all(x['majority_ceiling']==12 for x in views.values())
assert all(x=={'A':6,'C':1,'F':3,'P':1} for x in views['raw_mask']['counts'])
print(json.dumps(dict(views=views,sites=22,site_bytes=next(iter(sig))[2],metadata_variants=len(sig),single_wrong=n,invalid=220,omitted=22,guesses=scores),indent=2))
