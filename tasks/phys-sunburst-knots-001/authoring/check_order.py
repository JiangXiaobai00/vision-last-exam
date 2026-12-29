import json,re,numpy as np
from pathlib import Path as P
from PIL import Image
def audit(d):
 data=(d/'instruction.md').read_text()
 coords={int(i):np.array([float(x),float(y)]) for i,x,y in re.findall(r'^ +[EF] +(\d+) +([0-9.]+) +([0-9.]+)',data,re.M)}
 gt=json.load(open(d/'tests/gt.json'))
 for z,lo,near,far in [('E',501,508,506),('F',601,607,605)]:
  for i,h in enumerate(gt[z],lo):
   if h in (506,508):continue
   u=coords[near]-coords[i];v=coords[far]-coords[i]
   a,b=map(np.linalg.norm,(u,v))
   bound=b-a-4-2*(np.linalg.norm(u/a-v/b)+4/a+4/b)
   print(i,h,round(a,2),round(b,2),round(bound,4));assert bound>1.18
if __name__=='__main__':audit(P(__file__).resolve().parent.parent)
