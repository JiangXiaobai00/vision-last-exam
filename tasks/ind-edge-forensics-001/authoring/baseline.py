from pathlib import Path as P
import json,itertools,os,numpy as np
from PIL import Image
from collections import Counter
d=P(__file__).resolve().parents[1]
a=json.load(open(d/'authoring/manifest.json'))
data=[]
for k,info in a.items():
 p=d/'environment/assets'/(k+'.png')
 w,h=Image.open(p).size
 for i,(x,y,v) in enumerate(info['probes']):
  data.append((k,i,v,[x/w,y/h,len(info['probes'])/4,w/1600,h/1600,p.stat().st_size/1e6]))
res={}
for name,inds in [('position',[0,1]),('size_count',[2,3,4,5]),('combined',range(6))]:
 for top in [1,3,5]:
  hits=[]
  for k,i,v,f in data:
   ix=list(inds)
   cand=sorted((np.linalg.norm(np.array(g)[ix]-np.array(f)[ix]),u)for n,j,u,g in data if n!=k)
   pred=Counter(x for _,x in cand[:top]).most_common(1)[0][0]
   hits.append(pred==v)
  res[name+'_'+str(top)]=sum(hits)
print(Counter(x[2]for x in data),res)
P('controls.json').write_text(json.dumps(res,indent=2))
