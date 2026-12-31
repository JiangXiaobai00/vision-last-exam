import json,itertools,collections
from pathlib import Path as P
p=P(__file__).resolve().parent
v=json.loads((p/'visibility.json').read_text())
truth=json.loads((p.parent/'tests/gt.json').read_text())['fields']
ans=json.loads((p/'astra-xhigh-1/answer.json').read_text())['fields']
assert set(v)==set(truth)==set(ans)
r={}
for s in sorted(v):
    if truth[s]==ans[s]:continue
    tracks=v[s]['tracks']
    r[s]=dict(ref=truth[s],prediction=ans[s],coverage=[round(t['width']['5'][1]/t['width']['5'][0]*100,1) for t in tracks],longest_gaps=[t['gap'][0] for t in tracks])
def possible(mapping):
    key=dict(zip('ACFP',mapping))
    return sum(key[x]==truth[s]for s,x in ans.items())
print(json.dumps(dict(confusions=collections.Counter(truth[k]+' -> '+ans[k] for k in r),best_hindsight_code_permutation=max(map(possible,itertools.permutations('ACFP'))),min_direct_pct=min(min(z['coverage']) for z in r.values()),errors=r),indent=2))
