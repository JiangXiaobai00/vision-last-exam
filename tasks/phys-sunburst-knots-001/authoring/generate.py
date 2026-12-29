"""Usage: python skygen.py heic1920a.jpg figure2.jpg coordinates.json output_folder
coordinates.json maps the decimal-string Table 2 IDs to [RA,Dec] in degrees.
figure2.jpg is the original RGB image object on page 7 of the cited article.
"""
import math,json,hashlib,random,sys
from pathlib import Path as P
from PIL import Image
def project(ra,dec):
 a,d=map(math.radians,(ra-237.529182083,dec))
 d0=math.radians(-78.1919906294);t=math.radians(4.96)
 h=math.sin(d)*math.sin(d0)+math.cos(d)*math.cos(d0)*math.cos(a)
 e=math.cos(d)*math.sin(a)/h;n=(math.cos(d0)*math.sin(d)-math.sin(d0)*math.cos(d)*math.cos(a))/h
 step=math.radians(8.32854818962e-6)
 return (2645-(math.cos(t)*e+math.sin(t)*n)/step,2361+(math.sin(t)*e-math.cos(t)*n)/step)
def make(image,chart,data,dest):
 dest.mkdir(exist_ok=True,parents=True)
 for path,sha in [(image,'48137848365b92413ca39316d75f5e6f0d95c6ff7fa1116746e66ecd37ad3571'),(chart,'72b830ed9068fbdc8baa29f1926b05cb5facb7ab566d9c89af699dd454bf3a2e')]:
  assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
 im=Image.open(image).convert('RGB');plate=Image.open(chart).convert('RGB')
 def emit(p,box,name):
  b=p.crop(box);b.info.clear();b.save(dest/(name+'.png'),compress_level=8)
 for i,y in enumerate([2,442,883,1324]):emit(plate,(55,y+6,1180,y+211),'color_'+str(i+1))
 R={};rng=random.Random(566781)
 for s,j,cx,cy,dx,dy in [('A',3,2677,1282,-7,21),('B',4,2765,1298,-7,20),('C',7,3081,1486,-6,21),('D',8,3190,1581,-6,20),('E',11,3489,2234,-6,20),('F',12,1817,2929,-5,20)]:
  size=224;x0=cx-size//2;y0=cy-size//2
  emit(im,(x0,y0,x0+size,y0+size),s)
  pts=[]
  for k in sorted((k for k in data if k.replace(".","").isdigit()),key=lambda k:tuple(map(int,k.split('.')))):
   i,u=map(int,k.split('.'))
   if u!=j or i>19 or i in [11,12,16,17]:continue
   x,y=project(*data[k])
   pts.append([i,round(x+dx-x0,1),round(y+dy-y0,1)])
  rng.shuffle(pts)
  R[s]={'j':j,'origin':[x0,y0],'shift':[dx,dy],'points':pts}
 return R
if __name__=='__main__':
 a,b,c,d=map(P,sys.argv[1:]);print(json.dumps(make(a,b,json.loads(c.read_text()),d)))
