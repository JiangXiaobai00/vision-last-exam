"""Rebuild blinded field and three catalogues from the archived ESA JPEG and the CDS TSV."""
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
    table=[];gold={};perm={}
    rng=random.Random(3346721)
    detections=[(k,letter)for k in sorted(rows,key=int)for letter in 'abc']
    rng.shuffle(detections)
    for ix,(k,letter) in enumerate(detections,1):
        tag='S'+str(ix).zfill(2)
        x,y,z,contrast=rows[k][letter]
        table.append(f'{tag} {x-430} {y-790} {int(z>=3)}')
        perm[tag]=k+letter
        gold.setdefault(k,[]).append(tag)
    # One continuous sky field in two overlapping plates, with a common, documented coordinate frame.
    for fn,box in [('north.png',(430,790,2640,1820)),('south.png',(430,1600,2640,2630))]:
        roi=im.crop(box);roi.info.clear();roi.save(dest/fn)
    answer={'families':sorted(gold.values())}
    return '\n'.join(table),answer,perm
if __name__=='__main__':
    import sys
    tab,ans,lookup=build(*sys.argv[1:])
    print(tab);print(json.dumps(ans));print(json.dumps(lookup))
