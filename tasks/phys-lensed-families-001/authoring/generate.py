"""Rebuild two fields, 96 positions and the reference triples. Run python generate.py IMAGE.jpg TABLE.tsv OUT_DIR. The script prints the positions and then the unordered families."""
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
        _,id,flags,ra,dec,z=s.split()
        if '.' in id:continue
        a,d=map(math.radians,(float(ra)-64.0366570303,float(dec)))
        d0=math.radians(-24.0746335883)
        t=math.radians(24.02)
        h=math.sin(d)*math.sin(d0)+math.cos(d)*math.cos(d0)*math.cos(a)
        e=math.cos(d)*math.sin(a)/h
        n=(math.sin(d)*math.cos(d0)-math.cos(d)*math.sin(d0)*math.cos(a))/h
        step=math.radians(1.50694182545e-5)
        x=round(1607-(math.cos(t)*e+math.sin(t)*n)/step)
        y=round(1799.5+(math.sin(t)*e-math.cos(t)*n)/step)
        patch=np.asarray(im.crop((x-14,y-14,x+15,y+15)).convert('L'))
        assert id[-1] not in cat[id[:-1]]
        cat[id[:-1]][id[-1]]=(x,y,float(z),float(patch[12:17,12:17].mean()-np.median(patch)))
    rows={k:d for k,d in cat.items()if set(d)==set('abc') and min(i[-1]for i in d.values())>=15}
    assert len(rows)==22
    return im,rows

def build(imgfile,tsv,dest):
    im,rows=project(imgfile,tsv)
    dest=P(dest);dest.mkdir(parents=True,exist_ok=True)
    # Round detections once. Only singleton candidates may share a pixel.
    singletons={}
    for line in P(tsv).read_text().splitlines():
        if not re.match(r'^ *\d+\t',line): continue
        _,name,_,ra,dec,z=line.split()
        if not name.endswith("c") or name[:-1] in rows:continue
        x,y=skypos(ra,dec)
        if min(x-430,y-790,2639-x,2629-y)<21:continue
        p=np.asarray(im.crop((x-14,y-14,x+15,y+15)).convert('L'))
        if p[12:17,12:17].mean()-np.median(p)>=15:singletons[x,y]=name
    assert len(singletons)==30
    rng=random.Random(534013)
    keys=sorted(rows)
    rng.shuffle(keys)
    right=[]
    allc=set(singletons)|{r['c'][:2]for r in rows.values()}
    for line in P(tsv).read_text().splitlines():
        if re.match(r'^ *\d+\t',line):
            _,name,_,ra,dec,z=line.split()
            if name.endswith('c'):
                xy=skypos(ra,dec)
                if xy in allc and xy not in right:right.append(xy)
    rng.shuffle(right)
    left=[]
    for k in keys:
        pair=[rows[k][l][:2] for l in ('a','b')]
        rng.shuffle(pair)
        left.extend(pair)
    both=left+right
    random.Random(20261230534).shuffle(both)
    labels={p:f'S{i:02}'for i,p in enumerate(both,1)}
    assert len(labels)==96
    for fn,box in [('north.png',(430,790,2640,1820)),('south.png',(430,1600,2640,2630))]:
        roi=im.crop(box);roi.info.clear();roi.save(dest/fn)
    print('\n'.join(f'{tag} {x-430} {y-790}' for (x,y),tag in labels.items()))
    print(json.dumps({'families':sorted(sorted(labels[r[l][:2]]for l in 'abc')for r in rows.values())}))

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
