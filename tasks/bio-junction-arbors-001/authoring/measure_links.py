"""Measure the supplied pixels only. Python 3, NumPy, Pillow.
Example: python authoring/measure_links.py .
"""
import ast
import heapq
import sys
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image


def fields(assets):
    """Read the coordinate table in the instructions. Each half is one detector."""
    for name in ('a','b'):
        image = np.asarray(Image.open(assets/f'field_{name}.png'))
        if name == 'a':
            assert image.shape == (384,512)
            tiles = image.reshape(4,96,4,2,64).transpose(0,2,3,1,4).reshape(16,2,96,64)
            coords = [(z,256,656) for z in range(31,47)]
        else:
            assert image.shape == (400,448)
            tiles = image.reshape(5,80,2,2,112).transpose(0,2,3,1,4).reshape(10,2,80,112)
            coords = ([(z,336,464) for z in range(51,55)] +
                      [(z,416,392) for z in range(54,57)] +
                      [(z,496,320) for z in range(55,58)])
        yield name, list(zip(coords, tiles))


def key(z, y, x):
    return (z * 1024 + y) * 1024 + x


def graph(planes, channel, omit=None):
    weights = {}
    for n, ((z,y,x),pair) in enumerate(planes,1):
        if n == omit:
            continue
        tile = pair[channel]
        i, j = np.nonzero(tile)
        ids = key(z, i+y, j+x)
        weights.update(zip(ids.tolist(), tile[i,j].tolist()))
    return weights


def connections(weights, sites, start, connectivity=6, radius=0):
    steps = [key(*p) for p in product((-1,0,1), repeat=3)
             if any(p) and (connectivity==26 or sum(map(abs,p))==1)]
    def points(n):
        z, y, x = sites[n]
        return [key(z, y+i, x+j) for i,j in product(range(-radius, radius+1),repeat=2)]
    # Descending bottleneck traversal. The first visit fixes the highest
    # threshold at which this voxel remains connected to a start pixel.
    queue = [(-weights[k], k) for k in points(start) if k in weights]
    heapq.heapify(queue)
    seen = {}
    while queue:
        cost, k = heapq.heappop(queue)
        if k in seen:
            continue
        seen[k] = -cost
        for step in steps:
            n = k+step
            if n in weights and n not in seen:
                heapq.heappush(queue, (max(cost,-weights[n]), n))
    return {j:max(seen.get(k,0) for k in points(j)) for j in sites}


def contrasts(name, planes, sites, adj=6, radius=0, omit=None):
    first = graph(planes,0,omit)
    second = graph(planes,1,omit)
    def route(weights,i):
        return connections(weights,sites,i,adj,radius)
    if name=='a':
        v = route(first,7)
        response = [second.get(key(*sites[j]),0) for j in (37,65)]
        return [v[65],v[37],*response]
    a,b = route(first,51), route(second,2)
    return [a[66],a[74],b[45],b[51]]


def main(task):
    line = next(s for s in (task/'instruction.md').read_text().splitlines() if s.startswith('('))
    sites = dict(enumerate(ast.literal_eval('['+line+']'),1))
    for name,planes in fields(task/'environment/assets'):
        print('Field',name,'tile pairs',len(planes))
        print('7-65, 7-37, second detector at 37 and 65' if name=='a'
              else '51-66, 51-74, 2-45, 2-51')
        for adj,radius in product([6,26],[0,1]):
            print('neighbours',adj,'radius',radius,contrasts(name,planes,sites,adj,radius))
        for i in range(1,len(planes)+1):
            print('remove',i,contrasts(name,planes,sites,omit=i))
        for ch in (0,1):
            weights = graph(planes,ch)
            for j,p in sites.items():
                if key(*p) in weights:
                    values = connections(weights,sites,j,26)
                    others = sorted(((v,i)for i,v in values.items()if i!=j and v>0),reverse=True)
                    print('half',ch+1,'from',j,'all contacts (strength, site)',others)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
