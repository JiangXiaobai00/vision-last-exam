"""Rebuild from the two published plates. All paths under out are fresh."""
from pathlib import Path as P
import hashlib,random,sys,json
from PIL import Image
import numpy as np,cv2 as cv
here=P(__file__).parent
load=lambda f:json.loads((here/f).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def transform(a,t):
    if t>=4:a=a.swapaxes(0,1)
    return np.rot90(a,t%4)
def main(src,out):
    reg=load('regions.json');audit=load('sources-reviewed.json')
    imgs={}
    for name,meta in audit.items():
        im=np.asarray(Image.open(src/name).convert('RGB'))
        assert list(im.shape)==meta['shape'] and sha(im.tobytes())==meta['decoded_rgb']
        imgs[name[:-4]]=im
    tips=[(k,u,v,tag) for k,row in reg.items() for u,v,tag in row['tips']]
    codes={'BUE':'A','BUL':'A','Adhered material':'A','Built up edge':'A','Flank wear':'F','Micro-chipping':'C','Micro chipping':'C','Peeling off':'P','Peeling of coating':'P'}
    a=out/'environment/assets';a.mkdir(parents=True,exist_ok=False)
    (out/'tests').mkdir(exist_ok=True);(out/'authoring').mkdir(exist_ok=True)
    y,x=np.ogrid[-160:161,-160:161]
    bank={}
    for indices,transforms in load('layout.json'):
        for i,t in zip(indices,transforms):
            k,u,v,tag=tips[i]
            rgb=imgs[reg[k]['fig']][v-160:v+161,u-160:u+161]
            m=np.ptp(rgb,axis=2)>24
            if k=='G':m|=y<=-126
            if k=='J':m|=((y<=-80)&(x<=45))
            bad=cv.dilate(m.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
            bank[i]=(transform(np.median(rgb,axis=2).astype(np.uint8),t),transform(~bad,t),int(t))
    assert sorted(bank)==list(range(22))
    # All 22 consume exactly the same pixels, including inside pooled windows.
    shared=np.logical_and.reduce([z[1] for z in bank.values()]) & (x*x+y*y>36)
    bank={i:(z[0],shared,z[2]) for i,z in bank.items()}
    # Same measurement footprint at a given output coordinate across all sites.
    def box(z,h):
        return cv.boxFilter(z.astype(np.int32),cv.CV_32S,(2*h+1,)*2,normalize=False,borderType=cv.BORDER_CONSTANT)
    rr=np.full((321,321),255,dtype=np.uint8)
    reads=np.zeros((22,321,321),np.uint8)
    for h in (0,1,2,3,4,5,6,8,10,12,15,18,22,26,30):
        counts=np.stack([box(bank[i][1],h) for i in range(22)])
        include=(rr==255)&(counts.min(axis=0)*5 >= box(np.ones_like(rr),h))
        rr[include]=h
        for i in range(22):
            gray,good,t=bank[i]
            sums=box(gray*good,h)[include];ct=counts[i][include]
            reads[i][include]=(sums+ct//2)//ct
    rr[x*x+y*y<=6**2]=255
    Image.fromarray(rr).save(a/'radius.png',compress_level=0)
    items={}
    for i,(_,_,t) in bank.items():
        rgb=np.repeat(reads[i,:,:,None],3,axis=2)
        rgb[rr==255]=[26,44,65]
        items[i]=(rgb,t)
    order=list(range(22));random.Random(8291761).shuffle(order)
    key={};audit={}
    for pos,i in enumerate(order,1):
        k,u,v,tag=tips[i];tile,t=items[i];keyid=f'site_{pos:02d}'
        f=a/(keyid+'.png')
        Image.fromarray(tile).save(f,compress_level=0)
        key[keyid]=codes[tag]
        audit[keyid]=dict(source=k,xy=[u,v],label=tag,transform=t,sha256=sha(f.read_bytes()))
    (out/'authoring/manifest.json').write_text(json.dumps(audit,indent=2)+'\n')
    (out/'tests/gt.json').write_text(json.dumps(dict(fields=key))+'\n')
if __name__=='__main__':main(P(sys.argv[1]),P(sys.argv[2]))
