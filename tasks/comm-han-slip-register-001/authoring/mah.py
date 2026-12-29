from pathlib import Path as P
import cv2,numpy as np
from PIL import Image,ImageOps
def photo(i):
 return np.asarray(ImageOps.exif_transpose(Image.open(f'res/mil0{i}.jpg')).convert("RGB"))
def crop(i):return cv2.resize(photo(i),(1430,1073),interpolation=cv2.INTER_AREA)[76:724]
def project(M,p):return cv2.perspectiveTransform(np.array([p],dtype=np.float64),M)[0]
def pair(k):
 def feat(i):return cv2.SIFT_create().detectAndCompute(cv2.cvtColor(crop(i),cv2.COLOR_RGB2GRAY),None)
 a,b=feat(7);c,d=feat(k);m=[(p.queryIdx,p.trainIdx)for p,q in cv2.BFMatcher().knnMatch(b,d,k=2)if p.distance<q.distance*.66]
 u=np.array([a[i].pt for i,j in m]);v=np.array([c[j].pt for i,j in m]);H,keep=cv2.findHomography(u,v,cv2.RANSAC,4)
 return H,u[keep.ravel()>0],v[keep.ravel()>0]
if __name__=='__main__':
 for k in [8,6]:
  M,u,v=pair(k);print(k,len(u),project(M,[[0,300],[500,300],[1000,300],[1400,300]]))
 a=crop(7)[185:415].copy()
 for x in range(0,1430,25):cv2.line(a,(x,0),(x,230),(255,40,140),1);cv2.putText(a,str(x),(x,18 if x%50==0 else 218),0,.41,(30,255,230),1)
 Image.fromarray(a).save('res/survey.jpg',quality=96)
