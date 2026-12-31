from pathlib import Path as P
import runpy,json,os,copy,itertools,cv2 as cv,numpy as np
d=P(__file__).resolve().parents[1]
g=json.load(open(d/'tests/gt.json'))
grade=runpy.run_path(str(d/'tests/evaluate.py'))['grade']
def win(x):
 r=grade(x,g);return bool(r) and all(r.values())
assert win(g);count=0
for k,v in g['fields'].items():
 for i,letter in enumerate(v):
  for alt in 'ACFP':
   if letter==alt:continue
   f=copy.deepcopy(g);f['fields'][k]=v[:i]+alt+v[i+1:]
   assert not win(f)
   count+=1
 for invalid in [v+'A',v[:-1],True,v.lower(),None,[],3.1]:
  f=copy.deepcopy(g);f['fields'][k]=invalid;assert not win(f)
 f=copy.deepcopy(g);del f['fields'][k];assert not win(f)
 p=d/'environment/assets'/(k+'.png')
 b,h,r=cv.split(cv.imread(str(p)).astype(float))
 mask=(r-b>60)
 if len(v)>1:mask&=(h-b>20)
 a=cv.connectedComponentsWithStats(np.uint8(mask))[2][1:]
 print(k,len(v),list(map(int,sorted(a[a[:,4]>40,4]))))
print(count,'substitutions, 70 type/length/charset controls and 10 omissions rejected')
