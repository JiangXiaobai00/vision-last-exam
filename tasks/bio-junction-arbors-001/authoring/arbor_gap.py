exec(open("arbors_check.py").read().split("for i,d in enumerate(data):\n lut")[0])
i=owner[69]
d=data[i]
lut={encode(*p)for p in d.T}
parts=[]
while lut:
 start=lut.pop()
 todo=[start];part=[start]
 while todo:
  u=todo.pop()
  for step in moves:
   w=u+step
   if w in lut:todo.append(w);part.append(w);lut.remove(w)
 parts.append(np.array([unpack(u)for u in part]))
parts.sort(key=len,reverse=True)
def sites(arr):
 return [j for j,(z,y,x)in enumerate(q,1) if owner[j-1]==i and np.any((arr[:,0]//5==z)&(arr[:,1]==y)&(arr[:,2]==x))]
print(len(parts),'pieces',[(len(arr),sites(arr))for arr in parts if len(arr)>6][:25])
i70=next(j for j,a in enumerate(parts)if 70 in sites(a))
print('site70',q[69],'component',i70)
def nearest(a,b):
 best=[1e10,None,None]
 for j in range(0,len(b),100):
  w=b[j:j+100]
  dist=np.sum(((a[:,None,:]-w[None,:,:])*np.array([1.5,1,1]))**2,axis=2)
  r,c=np.unravel_index(dist.argmin(),dist.shape)
  if dist[r,c]<best[0]:best=[dist[r,c],a[r],w[c]]
 return best
r=nearest(parts[0],parts[i70]);print(r)
for n in range(0,11):
 z,y,x=np.round(r[1]+(r[2]-r[1])*n/10.).astype(int)
 print((z//5,y,x),vol[z//5,y,x],vol[z//5,y-2:y+3,x-2:x+3].max(),occ[z//5,y,x])
