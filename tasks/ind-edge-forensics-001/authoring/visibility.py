from raw import *
from align import combine
from PIL import ImageDraw
root=P(__file__).parent
src=source(P(sys.argv[1]))
d=P(sys.argv[2])
man=json.loads((d/'authoring/manifest.json').read_text())
marks=read('marks.json')
graph=read('overlap.json')
yy,xx=np.indices((321,321))
def matrix(t):
    return np.linalg.matrix_power(np.array([[0,1],[-1,0]]),t%4)@(np.array([[0,1],[1,0]]) if t>=4 else np.eye(2,dtype=int))
for s,h,M,n in graph['edges']:
    a,b=man[s],man[h];A=matrix(a['transform']);B=matrix(b['transform'])
    assert a['source']==b['source'] and M==[*((A@B.T).flatten()),*(A@(np.array(b['xy'])-a['xy']))]
data={}
for s,m in man.items():
    arr=np.asarray(Image.open(d/'environment/assets'/(s+'.png')).convert('RGB'))
    z=inv(combine(arr)[0],m['transform'])
    raw,bad=src[s]
    good=z>=0
    assert not (good&bad).any() and np.array_equal(z[good],np.median(raw,axis=2)[good])
    data[s]=z
results={}
if len(sys.argv)>3:
    panels=P('panels');panels.mkdir(exist_ok=True)
    old=P(sys.argv[3]);v3=read('v3.json')
    prev=np.asarray(Image.open(old/'radius.png'))
    contact=Image.new('RGB',(321*5,341*5),'#15273c')
    draw=ImageDraw.Draw(contact)
for i,(s,z) in enumerate(data.items()):
    raw,bad=src[s]
    direct=z>=0
    visible=direct.copy()
    for other in next(group for group in graph['components'] if s in group):
        if s==other:continue
        dx,dy=np.array(man[s]['xy'])-man[other]['xy']
        x=xx+dx;y=yy+dy
        ok=(x>=0)&(x<321)&(y>=0)&(y<321)&~bad
        seen=np.zeros_like(visible);seen[ok]=data[other][y[ok],x[ok]]>=0
        assert np.array_equal(np.median(raw,2)[seen],data[other][y[seen],x[seen]])
        visible|=seen
    def gap(path,seen):
        dist=cv.distanceTransform((~seen).astype('uint8'),cv.DIST_L2,cv.DIST_MASK_PRECISE)
        points=np.asarray(path)
        lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        steps=np.arange(0,lengths[-1]+1e-6)
        x,y=[np.rint(np.interp(steps,lengths,t)).astype(int) for t in points.T]
        hits=(dist[y,x]>5)&(~bad[y,x])
        runs=np.diff(np.r_[0,hits,0])
        return int((np.where(runs==-1)[0]-np.where(runs==1)[0]).max(initial=0))
    def stats(zone):
        area=zone&~bad
        return [int(area.sum()),int((area&direct).sum()),int((area&visible).sum())]
    tracks=[]
    for name,path in marks[s[-2:]]:
        tracks.append(dict(name=name,width={str(w):stats(band(path,w)) for w in [3,5,8]},gap=[gap(path,v) for v in [direct,visible]]))
    results[s]=dict(tracks=tracks,full=stats(~bad),r25=stats((xx-160)**2+(yy-160)**2<=625))
    if len(sys.argv)>3:
        v=inv(np.asarray(Image.open(old/(s+'.png'))),v3[s]['transform'])
        v4=np.repeat(z[:,:,None],3,2);v4[~direct]=[26,44,65];v4=v4.astype('uint8')
        row=Image.fromarray(np.hstack([raw,v,v4]))
        row.save(panels/(s+'.jpg'),quality=94,subsampling=0)
        x=i%5*321;y=i//5*341
        contact.paste(Image.fromarray(v4),(x,y+20));draw.text((x+4,y+2),s+' '+man[s]['label'],fill='white')
if len(sys.argv)>3:
    contact.thumbnail((1300,1400));contact.save('v4.jpg',quality=91)
P('visibility.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
