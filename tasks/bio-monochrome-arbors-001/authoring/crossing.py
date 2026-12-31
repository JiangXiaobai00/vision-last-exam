"""Report contact of each confused pair in delivered coordinates and grey levels.
This analysis is guided by the published labels. Run arguments as in arbors_check.py.
"""
from pathlib import Path as P
exec(P(__file__).with_name('arbors_check.py').read_text().split('for i,d in enumerate(data):\n lut')[0])
for n,w in [(37,3),(51,2),(65,27)]:
 i,k=owner[n-1],owner[w-1]
 good=data[i].T.copy();good[:,0]//=5
 wrong=data[k].T.copy();wrong[:,0]//=5
 p=q[n-1]
 at=lambda d:np.linalg.norm((d-p)*[7,1,1],axis=1)
 both=good[occ[tuple(good.T)]&(1<<k)!=0]
 print('site',n, 'coordinates',p,'wrong owner',w,'closest voxel',wrong[at(wrong).argmin()],'overlap',len(both))
 if not len(both):continue
 meet=both[at(both).argmin()]
 print('closest crossing',meet)
 for u,xx in [('correct',good),('alternative',wrong)]:
  print(u)
  for z in range(meet[0]-3,meet[0]+4):
   d=xx[xx[:,0]==z]
   if not len(d):continue
   y,x=meet[1:];d=d[np.linalg.norm(d[:,1:]-[y,x],axis=1)<36]
   if len(d):
    print(z,np.round(np.mean(d[:,1:],axis=0),1),'median',int(np.median(vol[tuple(d.T)])))
