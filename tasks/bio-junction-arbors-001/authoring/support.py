"""Optional audit of survey visibility using source annotations, not a blind solver.
python authoring/support.py TASK_ROOT gt.npz
"""
import ast
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def main(root, data):
    line=next(s for s in (root/'instruction.md').read_text().splitlines() if s.startswith('('))
    sites=np.array(ast.literal_eval('['+line+']'))
    v=np.stack([np.asarray(Image.open(root/f'environment/assets/z{i:02d}.jpg')) for i in range(81)])
    shifts=[(0,-8),(0,8),(8,0),(-8,0),(-6,6),(-6,-6),(6,6),(6,-6)]
    print('first site, count, mean, median, highest shifted mean, fraction zero')
    for instance in np.load(data).values():
        q=instance.T.astype(int)
        q[:,0]//=5
        projected=set(map(tuple,q.tolist()))
        first=next(j for j,site in enumerate(sites.tolist(),1) if tuple(site) in projected)
        points=np.asarray(sorted(projected))
        z,y,x=points.T
        # Fixed interior for both the unshifted and translated windows.
        keep=(x>11)&(x<882)&(y>11)&(y<969)
        z,y,x=z[keep],y[keep],x[keep]
        values=v[z,y,x]
        offsets=[v[z,y+j,x+i].mean() for i,j in shifts]
        print(first, len(values), round(float(values.mean()),2),float(np.median(values)),
              round(float(max(offsets)),2),round(float(np.mean(values==0)),3))


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
