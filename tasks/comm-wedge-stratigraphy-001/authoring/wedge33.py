from pathlib import Path
import numpy as np,struct,cv2
def parse(p):
 d=Path(p).read_bytes();start=d.index(b'end_header\n')+11
 n=int(d.split(b'element vertex ')[1].split(b'\n')[0]);q=int(d.split(b'element face ')[1].split(b'\n')[0])
 stride=(len(d)-start-q*13)//n;assert n*stride+start+q*13==len(d) and stride==40+d[start+39]*4
 v=np.ndarray((n,3),'<f4',buffer=d,offset=start,strides=(stride,4)).copy()
 l=[]
 for kind in ['steps','instances']:
  f=next(Path('.').glob('33-014*_'+kind+'_labels.txt'));a=np.loadtxt(f,dtype=int)
  assert np.all(a[:,0]==np.arange(n));l.append(a[:,1])
 return v,*l
if __name__=='__main__':
 v,s,j=parse('thirtythree.ply');print(v.min(0),v.max(0),np.unique(s,return_counts=True),np.unique(j).shape)
 print([(int(k),int(sum(j==k)),np.unique(s[j==k]).tolist())for k in np.unique(j)[:18]])
 print(np.linalg.eigh(np.cov(v.T)))
