"""Two registered detector pairs for two local crossings. No mask or answer is read."""
from pathlib import Path
from PIL import Image
import numpy as np

# y, x, height, width, starting survey slab, count, detector indices
BANDS = [
    (256, 656, 96, 64, 31, 16, (0, 1)),
    (336, 464, 80, 112, 51, 4, (0, 2)),
    (416, 392, 80, 112, 54, 3, (0, 2)),
    (496, 320, 80, 112, 55, 3, (0, 2)),
]

def write(read_max, dest):
    tiles = [[], []]
    for i,(y,x,h,w,first,count,channels) in enumerate(BANDS):
        for k in range(first, first + count):
            a = [read_max(c, k, y, x, h, w) for c in channels]
            tiles[int(i>0)].append(np.concatenate(a, axis=1))
    for name, records, ncols in zip(('field_a.png','field_b.png'),tiles,(4,2)):
        rows = [np.hstack(records[i:i+ncols]) for i in range(0,len(records),ncols)]
        Image.fromarray(np.vstack(rows)).save(Path(dest)/name)

def from_volume(raw, dest):
    assert raw.shape == (3,401,982,895)
    def extract(c, k, y, x, h, w):
        m = np.asarray(raw[c,5*k:5*k+5,y:y+h,x:x+w]).astype(np.float64).max(0)
        return np.clip(np.rint(40*np.log1p(np.maximum(0,m-24)/8)),0,255).astype('uint8')
    write(extract, dest)
