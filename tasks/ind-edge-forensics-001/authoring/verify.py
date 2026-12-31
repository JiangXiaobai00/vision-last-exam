"""Register each uncaptioned field back onto the source without using crop origins or the generation key."""
from pathlib import Path as P
import cv2 as cv,numpy as np,json,itertools,sys,hashlib
from PIL import Image
cv.setNumThreads(2)
src,d=map(P,sys.argv[1:])
# A separate reading on 1049x1130 and 1150x869 proof sheets, in xy coordinates.
proof=[[(410,151,'A'),(405,208,'F'),(314,268,'A'),(957,80,'F'),(944,151,'A'),(948,221,'A'),
 (443,442,'A'),(463,539,'F'),(364,622,'A'),(944,526,'F'),(914,544,'A'),(865,609,'A'),
 (425,871,'F'),(414,931,'C'),(396,942,'P'),(375,944,'A'),(977,908,'F'),(900,986,'A')],
 [(329,312,'A'),(872,210,'P'),(141,678,'C'),(825,641,'A')]]
images=[cv.imread(str(src/f))for f in ['p0_8.png','p1_4.png']]
refs=[]
for i,(w,h)in enumerate([(1049,1130),(1150,869)]):
 H,W=images[i].shape[:2]
 refs.append([(x*W/w,y*H/h,a)for x,y,a in proof[i]])
got={};seen=set();details=[]
import re
for line in (d/'authoring/probes.txt').read_text().splitlines():
 name,ink=line.split()[:2];p=d/'environment/assets'/(name+'.png')
 a=cv.imread(str(p));h,w=a.shape[:2]
 assert not Image.open(p).info
 i=int(ink=='red');b=images[i]
 # Search with an intact stripe near the right, then compare all retained pixels.
 u=w-150;v=h//2-65
 scores=cv.matchTemplate(b,a[v:v+130,u:u+140],cv.TM_CCOEFF_NORMED)
 _,c,_,(xx,yy)=cv.minMaxLoc(scores)
 x=xx-u;y=yy-v
 assert c>.996 and x>=0 and y>=0,(name,c,x,y)
 keep=np.any(a!=[56,42,23],axis=2)
 assert np.array_equal(a[keep],b[y:y+h,x:x+w][keep])
 word=''
 for px,py in re.findall(r'\((\d+),(\d+)\)',line):
  px,py=int(px),int(py)
  sub=a[py-9:py+10,px-9:px+10].astype(int)
  assert keep[py-15:py+16,px-15:px+16].all()
  blue,green,red=cv.split(sub.astype('float32'))
  mask=((red-blue>54)&(green-blue>20)&(red-green>16))if not i else ((red-green>80)&(red-blue>80))
  assert mask.sum()>=5,(name,px,py,mask.sum())
  candidates=sorted((float(np.hypot(ax-x-px,ay-y-py)),j,label) for j,(ax,ay,label)in enumerate(refs[i]))
  err,j,label=candidates[0]
  assert err<10 and candidates[1][0]>40 and (i,j)not in seen,(name,candidates[:2])
  seen.add((i,j));word+=label
  details.append([name,px,py,x+px,y+py,label,round(err,2),round(candidates[1][0],2)])
 got[name]=word
assert len(seen)==22 and got==json.loads((d/'tests/gt.json').read_text())['fields']
P('check.json').write_text(json.dumps(details,indent=2))
print('PASS all 22 source mappings and 10 retained pixel fields. Max readout offset',max(x[-2]for x in details),'min to second',min(x[-1]for x in details))
