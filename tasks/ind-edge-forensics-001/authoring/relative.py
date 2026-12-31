"""How much does the rightmost rule recover after real texture matching?"""
from pathlib import Path
import json,collections,numpy as np
d=Path(__file__).resolve().parent
graph=json.loads((d/'overlap.json').read_text())
adj=collections.defaultdict(list)
for k,h,m,n in graph['edges']:
    t=np.eye(3,dtype=int);t[:2,:2]=np.reshape(m[:4],(2,2));t[:2,2]=m[4:]
    adj[k].append((h,t));adj[h].append((k,np.rint(np.linalg.inv(t)).astype(int)))
world={}
for keys in graph['components']:
    root=keys[0];world[root]=np.eye(3,dtype=int);todo=[root]
    while todo:
        k=todo.pop()
        for j,t in adj[k]:
            q=world[k]@t
            if j in world:assert np.array_equal(world[j],q)
            else:world[j]=q;todo.append(j)
pred={}
for axis,sign,name in [(0,1,'right'),(0,-1,'left'),(1,1,'bottom'),(1,-1,'top')]:
    z=dict.fromkeys(world,'A')
    for keys in graph['components']:
        if len(keys)>1:z[max(keys,key=lambda k:sign*world[k][axis,2])]='F'
    pred[name]=z
# Access key and provenance only after fixing the predictions.
ref=json.loads((d/'manifest.json').read_text())
for k,h,m,n in graph['edges']:
    delta=np.subtract(ref[h]['xy'],ref[k]['xy'])
    assert ref[k]['source']==ref[h]['source'] and sorted(np.abs(delta))==sorted(map(abs,m[-2:]))
truth=json.loads((d.parent/'tests/gt.json').read_text())['fields']
totals={name:sum(z[k]==v for k,v in truth.items())for name,z in pred.items()}
print(json.dumps(dict(matches=len(graph['edges']),groups=sum(len(k)>1 for k in graph['components']),predictions=totals),indent=2))
