"""Rebuild two fields, the detection list and the reference families. Run python generate.py IMAGE.jpg TABLE.tsv OUT_DIR. The script prints the positions and then the unordered families."""
from pathlib import Path as P
import re, math, random, hashlib, json, collections
from PIL import Image
import numpy as np

def project(imgfile,tsv):
    raw=P(imgfile).read_bytes()
    if hashlib.sha256(raw).hexdigest()!='2fd884a07d0441d3d74981b77be8a0e512e79e6c4c2fe2ab90309c84598ac788':
        raise ValueError('Wrong Hubble colour release')
    im=Image.open(imgfile).convert('RGB')
    assert im.size==(3214,3599)
    cat=collections.defaultdict(dict)
    for s in P(tsv).read_text().splitlines():
        if not re.match(r'^ *\d+\t',s): continue
        _,name,flag,ra,dec,z=s.split()
        x,y=skypos(ra,dec)
        if min(x-430,y-790,2639-x,2629-y)<21: continue
        patch=np.asarray(im.crop((x-14,y-14,x+15,y+15)),dtype=np.int32)
        patch=(patch @ np.array([299,587,114])+500)//1000
        signal=patch[12:17,12:17].mean()-np.median(patch)
        cat[name[:-1]][name[-1]]=(x-430,y-790,float(signal))
    return im,cat

def organize(cat):
    groups={k:[tuple(v[l][:2]) for l in sorted(v) if v[l][2]>=15] for k,v in cat.items()}
    count=collections.Counter(p for g in groups.values() for p in g)
    groups={k:[p for p in v if count[p]==1]for k,v in groups.items()}
    groups={k:v for k,v in groups.items()if v}
    pts=sorted(p for v in groups.values() for p in v)
    random.Random(314443).shuffle(pts)
    tags={p:f'S{i:03}' for i,p in enumerate(pts,1)}
    return tags,{'families':sorted(sorted(tags[p]for p in v) for v in groups.values())}

def build(imgfile,tsv,dest):
    im,cat=project(imgfile,tsv)
    labels,answer=organize(cat)
    dest=P(dest);dest.mkdir(parents=True,exist_ok=True)
    for fn,box in [('north.png',(430,790,2640,1820)),('south.png',(430,1600,2640,2630))]:
        roi=im.crop(box);roi.info.clear();roi.save(dest/fn)
    print('\n'.join(f'{tag} {x} {y}' for (x,y),tag in labels.items()))
    print(json.dumps(answer))

def skypos(ra,dec):
    a,d=map(math.radians,(float(ra)-64.0366570303,float(dec)))
    d0=math.radians(-24.0746335883)
    t=math.radians(24.02)
    h=math.sin(d)*math.sin(d0)+math.cos(d)*math.cos(d0)*math.cos(a)
    e=math.cos(d)*math.sin(a)/h
    n=(math.cos(d0)*math.sin(d)-math.sin(d0)*math.cos(d)*math.cos(a))/h
    step=math.radians(1.50694182545e-5)
    return (round(1607-(math.cos(t)*e+math.sin(t)*n)/step),
            round(1799.5+(math.sin(t)*e-math.cos(t)*n)/step))

if __name__=='__main__':
    import sys
    build(*sys.argv[1:])
