from pack import *
import zipfile
def shark():
 z=zipfile.ZipFile('res/model17533307.0');obj=[]
 for x in z.namelist()[1:]:
  h,data=z.read(x).split(b'end_header\n',1);n=int(re.search(rb'element vertex (\d+)',h)[1]);m=int(re.search(rb'element face (\d+)',h)[1])
  v=np.frombuffer(data,dtype='<f',count=n*3).reshape(-1,3)
  f=np.frombuffer(data,dtype='<u4',offset=n*12,count=m*4).reshape(-1,4)
  assert (f[:,0]>>24==3).all()
  obj.append(v[f[:,1:]].copy())
 return obj
if __name__=='__main__':
 for i,a in enumerate(shark()+[stl('res/model3245500.'+str(i))for i in [0,2]]):
  x=a.reshape(-1,3)
  print(i,len(x),np.round(x.min(0),1),np.round(x.max(0),1))
