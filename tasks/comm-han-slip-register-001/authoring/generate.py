from mah import *
from pack import *
# 32 columns with text in the central register. Independent numbering in each sheet.
xs=[54,88,137,163,190,243,274,302,328,353,382,449,478,509,539,595,
    626,658,717,747,778,809,841,874,908,932,957,1031,1056,1079,1131,1157]
R=np.random.default_rng(512046)
order=[list(map(int,R.permutation(32))) for _ in range(3)]
rot=R.integers(0,2,(3,32));rot[0]=0
images={};log=[]
for k in ('upper','middle','lower'):images[k]=np.full((4*240,8*72,3),40,'uint8')
pics={i:photo(i) for i in (6,7,8)}
regs={i:pair(i) for i in (6,8)}
def extract(i,c):
 a=pics[i];x,y=c; # central crop in the native pixel grid
 u=(x+.5)*a.shape[1]/1430-.5;v=(y+76+.5)*a.shape[0]/1073-.5
 w=round(16*a.shape[1]/1430);h=round(70*a.shape[0]/1073)
 return cv2.resize(cv2.getRectSubPix(a,(w,h),(float(u),float(v))),(48,210),interpolation=cv2.INTER_AREA)
for j,x in enumerate(xs):
 y=int(R.integers(280,305));i=8 if x<718 else 6
 M,u,v=regs[i];r=np.array([x,y]);ix=np.argsort(np.linalg.norm(u-r,axis=1))[:28]
 pt=(np.r_[r,1]@np.linalg.lstsq(np.c_[u[ix],np.ones(len(ix))],v[ix],rcond=None)[0]).round(2)
 log.append(dict(x=x,y=y,side=i,pt=pt.tolist()))
 for l,(k,q,c) in enumerate([('upper',7,(x,y-43)),('middle',i,pt),('lower',7,(x,y+43))]):
  f=extract(q,c)
  if rot[l,j]:f=f[::-1,::-1]
  pos=order[l].index(j);a=pos//8*240+15;b=pos%8*72+12;images[k][a:a+210,b:b+48]=f
ans={f'U{a+1:02}':[order[1].index(j)+1,int(rot[1,j])*180,order[2].index(j)+1,int(rot[2,j])*180] for a,j in enumerate(order[0])}
P('res/join.json').write_text(json.dumps(dict(log=log,order=order,rot=rot.tolist())))

for name, pixels in images.items():
 Image.fromarray(pixels).save(name+'.png')
print(json.dumps(ans))
