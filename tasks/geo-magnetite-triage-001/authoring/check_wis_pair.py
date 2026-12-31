"""Cross-check every released proposal by alternate connected component enumeration.
Run with the task directory and the original WIS Dataset 4 ORS directory as arguments.
"""
import sys
import numpy as np
from pathlib import Path as P
from PIL import Image
import cv2,json
from collections import Counter,deque
from orsd import chunks
d=P(sys.argv[2])
t=P(sys.argv[1])
def unpack(key):
 _,b=chunks(next(d.glob('*'+key+'*.ORSObject')))
 vals,x,y=[np.frombuffer(s,'<i4')for s in b[8:11]]
 keep=(vals!=0)
 assert np.all(x[keep][1:]==y[keep][:-1]+1) and x[1]==0 and y[-1]==10485759
 return np.repeat(vals[keep].astype('uint8'),(y-x+1)[keep]).reshape(10,1024,1024)
g=unpack('Ground')
p=unpack('feature')
print('IoU (%)', [round(float(100*np.sum((g==j)&(p==j))/np.sum((g==j)|(p==j))),3) for j in range(1,8)])
A=np.frombuffer(chunks(next(d.glob('*Selected*.ORSObject')))[1][0],np.uint8).reshape(p.shape)
import itertools,json
root=t/'environment/assets'
truth=json.loads((t/'tests/gt.json').read_text())['fields']
order=[];features=[]
for i in range(1,11):
 obs=np.asarray(Image.open(root/f'field{i:02}.png'))
 maskfile=root/f'map{i:02}.png'
 mask=np.asarray(Image.open(maskfile))
 j,=[n for n in range(10) if np.array_equal(A[n],obs)]
 order.append(j)
 assert np.array_equal(mask,p[j]*30)
 v=obs[mask==210]
 features.append([len(v),int(np.sum(mask==30)),float(v.mean()),float(v.std()),maskfile.stat().st_size,(root/f'field{i:02}.png').stat().st_size]+[int(np.sum(v>=q))for q in range(120,251,10)])
assert len(set(order))==10
f=np.array(features)
print('features',sum(sorted(list(np.argsort(-col)[:2]+1))==truth for col in f.T),len(f.T))
for delta in [0,-1,1,-2,2]:
 miss=[]
 for j in order:
    M=(g[j]==1).astype(np.uint8)
    if delta:M=(cv2.erode if delta<0 else cv2.dilate)(M,np.ones((3,3),np.uint8),iterations=abs(delta))
    miss.append(int(cv2.countNonZero(M*(p[j]==7))))
 pairs=sorted([(miss[i]+miss[j],[i+1,j+1])for i,j in itertools.combinations(range(10),2)],reverse=True)
 assert pairs[0][1]==truth and pairs[0][0]>pairs[1][0]
 print(delta,miss,pairs[:2])
