"""Check continuity near the reported gap without any detector sheets or source masks."""
from collections import deque
from itertools import product
from pathlib import Path
import ast
import sys

import numpy as np
from PIL import Image


def main(task):
    line = next(s for s in (task/'instruction.md').read_text().splitlines() if s.startswith('('))
    sites = dict(enumerate(ast.literal_eval('['+line+']'),1))
    a = task/'environment/assets'
    v = np.stack([np.asarray(Image.open(a/f'z{i:02d}.jpg')) for i in range(81)])
    p = np.percentile(v,99)
    print('99th percentile',p,'row 237',v[57,237,600:602].tolist())
    for count in [3,4,5,6]:
        estimates=[]
        for sign in (-1,1):
            offset=sign*np.arange(1,count+1)
            cols=np.arange(589,613)
            ink=np.maximum(v[57][np.ix_(237+offset,cols)].astype(float)-p,0)
            means=(ink@cols)/ink.sum(axis=1)
            estimates.append(float(np.polyfit(offset,means,1)[1]))
        print('hold out row 237, fit',count,'rows per side',np.round(estimates,3))
    start=sites[70]
    target=(57,238,601)
    for cut in [29,55,70,80,90]:
        bright=np.argwhere(v[56:63,154:245,583:612]>=cut)+[56,154,583]
        available=set(map(tuple,bright.tolist()))
        queue=deque([start] if start in available else [])
        links={start:None}
        while queue and target not in links:
            z,y,x=queue.popleft()
            for i,j,k in product((-1,0,1),repeat=3):
                point=z+i,y+j,x+k
                if point in available and point not in links:
                    links[point]=(z,y,x)
                    queue.append(point)
        path=[]
        if target in links:
            node=target
            while node is not None:
                path.append(node)
                node=links[node]
        print('minimum',cut,'continuous',bool(path),'steps',len(path)-1,
              'crossing',[p for p in path if p[1]==237])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
