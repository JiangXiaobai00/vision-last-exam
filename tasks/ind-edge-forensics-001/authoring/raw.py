from pathlib import Path as P
from PIL import Image
import numpy as np,cv2 as cv,sys,json,hashlib
here=P(__file__).resolve().parent
read=lambda f:json.loads((here/f).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def trans(a,t):
    return np.rot90(a.swapaxes(0,1) if t>=4 else a,t%4)
def inv(a,t):
    a=np.rot90(a,-(t%4))
    return a.swapaxes(0,1) if t>=4 else a
def source(src):
    imgs={}
    for f,meta in read('sources-reviewed.json').items():
        rgb=np.asarray(Image.open(src/f).convert('RGB'))
        assert sha(rgb.tobytes())==meta['decoded_rgb']
        imgs[f[:-4]]=rgb
    points=read('v3.json');reg=read('regions.json');R={}
    for s,m in points.items():
        x,y=m['xy'];k=m['source']
        assert [x,y,m['label']] in reg[k]['tips']
        rgb=imgs[reg[k]['fig']][y-160:y+161,x-160:x+161]
        ink=(np.ptp(rgb,axis=2)>24)
        if k=='G':ink[:35,:]=True
        if k=='J':ink[:81,:206]=True
        omit=cv.dilate(ink.astype('uint8'),np.ones((3,3),'uint8')).astype(bool)
        R[s]=rgb,omit
    return R
def band(track,w=5):
    a=np.zeros((321,321),np.uint8)
    cv.polylines(a,[np.int32(track)],False,1,1)
    return cv.distanceTransform(1-a,cv.DIST_L2,cv.DIST_MASK_PRECISE)<=w
if __name__=='__main__':
    labels=read('v3.json')
    marks=read('marks.json')
    y,x=np.indices((321,321))-160
    z=x*x+y*y
    with open('masks.bin','wb') as f:
        for s,(rgb,bad) in source(P(sys.argv[1])).items():
            lines=marks.get(s[-2:],[])
            test=[band(t)&~bad for l,t in lines] if lines else [z<0,z<0]
            for t in range(8):
                for a in [bad,*test]:
                    r=np.packbits(trans(a,t)[::4,::4].ravel())
                    f.write(r.tobytes()+b'\0'*(824-len(r)))
        for a in [z<=50**2,z<=100**2]:
            r=np.packbits(a[::4,::4].ravel())
            f.write(r.tobytes()+b'\0'*(824-len(r)))
