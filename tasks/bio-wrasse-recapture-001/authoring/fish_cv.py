from pathlib import Path as P
import numpy as np,cv2,sys
from collections import Counter
cv2.setNumThreads(2)
root=P(sys.argv[1])/'environment/assets'
def load(n):
 page=cv2.imread(str(n))
 return np.split(page,2,axis=1)
photos=[load(f)for f in sorted(root.glob('*.png'))]
for feature,metric in [('sift',cv2.NORM_L2),('orb',cv2.NORM_HAMMING)]:
 for mode in ('gray','contrast','opponent'):
  obj=cv2.SIFT_create(contrastThreshold=0.018) if feature=='sift' else cv2.ORB_create(nfeatures=500,fastThreshold=8)
  matcher=cv2.BFMatcher(metric)
  def process(im):
   gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
   if mode=='opponent':gray=cv2.normalize(im[:,:,0].astype('float32')-im[:,:,2],None,0,255,cv2.NORM_MINMAX).astype('uint8')
   if mode!='gray':gray=cv2.createCLAHE(clipLimit=2,tileGridSize=(8,8)).apply(gray)
   mask=((im.max(2)-im.min(2))>=10).astype('uint8')*255
   return obj.detectAndCompute(gray,cv2.erode(mask,np.ones((3,3),np.uint8)))
  features=[[process(im) for im in pair]for pair in photos]
  M=np.zeros((16,16,4))
  for i in range(16):
   for j in range(16):
    for (ka,a),(kb,b) in zip(features[i],features[16+j]):
     if a is None or b is None or len(b)<2:continue
     joints=matcher.knnMatch(a,b,k=2)
     for z,ratio in enumerate([0.65,0.75,0.85,0.95]):
      ids=[m for m,n in joints if m.distance<ratio*n.distance]
      if len(ids)<3: continue
      X,Y=[np.float32(pts)for pts in zip(*[(ka[m.queryIdx].pt,kb[m.trainIdx].pt) for m in ids])]
      T,B=cv2.estimateAffinePartial2D(X,Y,method=cv2.RANSAC,ransacReprojThreshold=5)
      if B is not None and T is not None and .6<np.linalg.norm(T[0,:2])<1.8 and T[0,0]>.55:
       M[i,j,z]+=int(B.sum())
  print(feature,mode,'rank intervals',[(1+int((a>a[10,3]).sum()),int((a>=a[10,3]).sum()))for a in M.transpose(2,0,1)],flush=True)
