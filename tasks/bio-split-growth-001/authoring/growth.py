import json,random,cv2
from pathlib import Path
import numpy as np
from PIL import Image
def make():
 im=Image.open('gt1.jpg').convert('RGB')
 a=json.loads(Path('gt1.json').read_text());assert im.size==(a['imageWidth'],a['imageHeight'])
 m=[np.float32(k['points']) for k in sorted(a['shapes'],key=lambda v:int(v['label']))]
 assert len(m)==26 and all(cv2.pointPolygonTest(x,(2638,1580),False)==1 for x in m)
 r=random.Random(1251);sites=[];ages=[];mins=[]
 # Three observed wedges, avoid the open split and instrument ruler.
 for lo,hi in [(3,79),(99,167),(192,324)]:
  n=len(sites)
  while len(sites)-n<19:
   d=r.uniform(65,1660);t=np.deg2rad(r.uniform(lo,hi))
   p=(round(2638+d*np.cos(t)),round(1580+d*np.sin(t)))
   if any(np.linalg.norm(np.subtract(q,p))<75 for q in sites):continue
   ds=np.array([cv2.pointPolygonTest(v,p,True)for v in m])
   if min(abs(ds))<14 or ds[-1]<0 or ds[0]>0 or np.any(np.diff((ds>0).astype(int))<0):continue
   if np.median(np.asarray(im.crop((p[0]-12,p[1]-12,p[0]+13,p[1]+13))))<92:continue
   sites.append(p);ages.append(int(sum(ds<0)));mins.append(min(abs(ds)))
 ix=list(range(57));r.shuffle(ix);p=[sites[i]for i in ix];y=[ages[i]for i in ix]
 # Independent raster fill check.
 acc=np.zeros((im.height,im.width),np.uint8)
 for v in m:acc+=cv2.fillPoly(np.zeros_like(acc),[v.round().astype(np.int32)],1)
 assert [26-int(acc[t,s])for s,t in p]==y
 print('containment margin',min(mins),'years',len(set(y)),flush=True)
 return im,p,{'offsets':[v-y[0] for v in y]}
if __name__=='__main__':print(make()[1:])
