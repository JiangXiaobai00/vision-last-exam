from pathlib import Path
from PIL import Image
import numpy as np,cv2,random
def make():
 layers=[]
 for d,suffix in [('input_image','png'),('expert_label','png'),('expert_inv_label_thin','jpg')]:
  rows=[]
  for y in [0,128]:
   r=[]
   for x in [0,128,256,384]:
    name=f'11-0-{x//256*256}-{y}-{x%256}.{suffix}'
    p=Path(d,name)
    if not p.exists():p=Path('tb',d+'_'+name)
    r.append(np.asarray(Image.open(p).convert('RGB')))
   rows.append(np.hstack(r))
  layers.append(np.vstack(rows))
 img,wide,thin=layers
 maps=[]
 for m in [wide[:,:,0]>127,thin[:,:,0]<127]:
  maps.extend(cv2.connectedComponents(m.astype('uint8'),connectivity=k)[1]for k in ((4,8)if not maps else (4,)))
 safe=cv2.distanceTransform((wide[:,:,0]>127).astype('uint8'),cv2.DIST_L2,5)
 safe[:5]=safe[-5:]=0;safe[:,:5]=safe[:,-5:]=0
 safe[:,126::128]=0
 # Compare the thick and skeleton representations. Avoid grain necks.
 groups={}
 for y,x in np.transpose(np.nonzero(safe>=6)):
  key=tuple(int(a[y,x]) for a in maps)
  if min(key)>0:groups.setdefault(key,[]).append((int(x),int(y)))
 valid=[]
 for k,sites in groups.items():
  if not all(sum(q[i]==v for q in groups)==1 for i,v in enumerate(k)):continue
  v=np.array(sites);j=max(sites,key=lambda p:safe[p[1],p[0]]);pick=[j]
  for rep in range(3):
   ds=np.linalg.norm(v[:,None]-np.array(pick)[None],axis=-1).min(1)
   if ds.max()<15:break
   pick.append(sites[ds.argmax()])
  if len(pick)>1:valid+=pick
 random.Random(723).shuffle(valid)
 partitions=[]
 for a in maps:
  g=[a[y,x]for x,y in valid];partitions.append([g.index(v)+1 for v in g])
 assert all(k==partitions[0]for k in partitions)
 return img,valid,{'grain':partitions[0]}
if __name__=='__main__':
 i,p,g=make();print(len(p),len(set(g['grain'])),g)
