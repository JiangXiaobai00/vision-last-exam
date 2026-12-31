"""Combine all real samples without any private information. Expects only the participant PNGs."""
from pathlib import Path
import sys,json,hashlib,numpy as np
from PIL import Image
def combine(arr):
    assert arr.shape==(642,642,3)
    gray=arr[:,:,0].astype('int16')
    direct=(arr.max(2)==arr.min(2))
    assert np.all(arr[~direct]==[26,44,65])
    z=np.where(direct,gray,-1)
    parts=[z[r:r+321,c:c+321] for r in [0,321] for c in [0,321]]
    ref=parts[0];merged=ref.copy();result=[]
    for part in parts[1:]:
        choices=[]
        for j in range(4):
            h=np.rot90(part,j)
            both=(ref>=0)&(h>=0)
            choices.append([int(((ref!=h)&both).sum()),int(both.sum())])
        good=[i for i,(err,n) in enumerate(choices) if err==0 and n>0]
        assert len(good)==1
        h=np.rot90(part,good[0])
        assert not np.any((merged>=0)&(h>=0)&(merged!=h))
        merged=np.maximum(merged,h)
        result.append(dict(turn=good[0],overlap=choices[good[0]][1],runner_up_mismatches=sorted(a for a,b in choices)[1]))
    return merged,result
if __name__=='__main__':
    src=Path(sys.argv[1]);out={}
    if len(sys.argv)>2:Path(sys.argv[2]).mkdir(exist_ok=False,parents=True)
    for f in sorted(src.glob('site_*.png')):
        merged,result=combine(np.asarray(Image.open(f).convert('RGB')))
        out[f.stem]=dict(pixels=int((merged>=0).sum()),alignment=result)
        if len(sys.argv)>2:
            a=np.repeat(merged[:,:,None],3,2);a[merged<0]=[26,44,65]
            Image.fromarray(a.astype(np.uint8)).save(Path(sys.argv[2])/f.name)
    assert len(out)==22
    print(json.dumps(out,indent=2))
