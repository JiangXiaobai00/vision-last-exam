"""Independent texture coverage on fixed disks and public registration checks."""
from pathlib import Path as P
import numpy as np,json,hashlib
from PIL import Image
from align import combine
d=P(__file__).resolve().parent.parent
a=d/'environment/assets'
buckets={};rows={}
manifest=json.loads((d/'authoring/manifest.json').read_text())
y,x=np.indices((321,321))-160
def score(z):return round(100*float(z.mean()),3)
for f in sorted(a.glob('site_*.png')):
    arr=np.asarray(Image.open(f).convert('RGB'))
    z,info=combine(arr)
    raw=np.ptp(arr,axis=2)>0
    assert np.array_equal(arr[raw],np.broadcast_to([26,44,65],(raw.sum(),3)))
    assert np.all(z[x*x+y*y<=9]==-1)
    regions=[x*x+y*y<=r*r for r in [25,50,100,160]]
    rows[f.stem]=dict(disk=[score((z>=0)[k]) for k in regions],global_pct=score(z>=0),min_diff=min(v['runner_up_mismatches']for v in info),min_overlap=min(v['overlap']for v in info))
v=json.loads((d/'authoring/visibility.json').read_text())
v3=json.loads((d/'authoring/v3visibility.json').read_text())
focus=[s for s in v3 if 'tracks' in v3[s]]
assert len(focus)==12
def track(s,j,r):
 old=v3[s]['tracks'][j][str(r)];n,c,more=v[s]['tracks'][j]['width'][str(r)]
 assert n==old['usable']
 return np.array([old['direct'],old['direct']+old['extra'],c,more])*100/n
stats={}
for r in [3,5,8]:
 ar=np.asarray([track(s,j,r) for s in focus for j in [0,1]])
 stats[r]=dict(means=ar.mean(0).round(3).tolist(),better=int((ar[:,2]>ar[:,0]).sum()),better_with_cross_site=int((ar[:,3]>ar[:,1]).sum()))
assert stats[5]['better']==24
agg=dict(registrations=3*len(rows),min_overlap=min(r['min_overlap'] for r in rows.values()),min_diff=min(r['min_diff'] for r in rows.values()),avg_frame=round(np.mean([r['global_pct']for r in rows.values()]),3),disk25=[round(float(np.mean([r['disk'][0] for r in rows.values()])),2),round(float(np.min([r['disk'][0] for r in rows.values()])),2)],tracks=stats)
print(json.dumps(dict(summary=agg,rows=rows),indent=2))
