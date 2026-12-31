"""Create four complementary direct observations at each published location."""
from raw import *
def build(src,d):
    R=source(src);points=read('v3.json');layout=read('layout.json')
    y,x=np.indices((321,321))-160
    masks=np.zeros((2,4,321,321),bool)
    masks[:]=x*x+y*y<=9
    bank={}
    for s,(k,t) in zip(R,layout,strict=True):
        g=int(k in (1,2));rot=[(t%4+j*(1+(k>=2)))%4+4*(t//4) for j in range(4)]
        for j,h in enumerate(rot):masks[g,j]|=trans(R[s][1],h)
        bank[s]=g,rot
    a=d/'environment/assets';a.mkdir(parents=True,exist_ok=False)
    (d/'authoring').mkdir(exist_ok=True);(d/'tests').mkdir(exist_ok=True)
    out={};key={}
    codes={'BUE':'A','BUL':'A','Adhered material':'A','Built up edge':'A','Flank wear':'F','Micro-chipping':'C','Micro chipping':'C','Peeling off':'P','Peeling of coating':'P'}
    for s,(g,rot) in bank.items():
        original=np.median(R[s][0],axis=2).astype(np.uint8)
        parts=[]
        for j,h in enumerate(rot):
            img=np.repeat(trans(original,h)[:,:,None],3,2)
            img[masks[g,j]]=[26,44,65];parts.append(img)
        tile=np.vstack([np.hstack(parts[:2]),np.hstack(parts[2:])])
        f=a/(s+'.png')
        ok=tile[:,:,0]==tile[:,:,1]
        assert tile[:,:,0][ok].min()>0
        outpic=Image.fromarray(np.where(ok,tile[:,:,0],0).astype('uint8'))
        outpic.putpalette([26,44,65]+[j for j in range(1,256) for _ in range(3)])
        outpic.save(f,compress_level=0,bits=8)
        m=points[s];key[s]=codes[m['label']]
        out[s]=dict(source=m['source'],xy=m['xy'],label=m['label'],transform=rot[0],views=rot,sha256=sha(f.read_bytes()))
    (d/'authoring/manifest.json').write_text(json.dumps(out,indent=2)+'\n')
    (d/'tests/gt.json').write_text(json.dumps(dict(fields=key))+'\n')
if __name__=='__main__':build(P(sys.argv[1]),P(sys.argv[2]))
