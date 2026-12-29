"""Regenerate from the uint8 PHerc. 172 crop described in NOTICE. Supply its path as argv[1]."""
import numpy as np, json, sys
from pathlib import Path
from PIL import Image

def make(volume, dest):
    assert volume.shape == (256,256,256)
    a = np.rint(volume.reshape(128,2,128,2,128,2).mean((1,3,5))).astype('uint8')
    for i in range(0,128,16):
        plate = a[i:i+16].reshape(4,4,128,128).transpose(0,2,1,3).reshape(512,512)
        Image.fromarray(plate).save(dest/f'atlas{i:03}.png')
    rng = np.random.default_rng(5371901)
    y,x = np.mgrid[-20:21,-20:21]
    xy = np.array([x,y,np.zeros_like(x)]).reshape(3,-1)
    keys, initial, angles = {}, [], {}
    for i in range(16):
        rough = rng.integers(42,86,3)
        origin = rough + rng.uniform(-6,6,3)
        rx,ry,rz = rng.uniform(-18,18,3)
        M = np.roll(np.eye(3), i%3, axis=0)
        for axis,degree in ((2,rz),(1,ry),(0,rx)):
            c,s = np.cos(np.deg2rad(degree)), np.sin(np.deg2rad(degree))
            M = M @ np.roll(np.array([[c,-s,0],[s,c,0],[0,0,1]]),axis-2,axis=(0,1))
        pos = origin[:,None] + M @ xy
        native = 2*pos+.5
        lo = np.floor(native).astype(int)
        u = native-lo
        assert lo.min()>=0 and lo.max()<255
        values = 0.
        for idx in np.ndindex(2,2,2):
            delta=np.array(idx)[:,None]
            values=values+volume[tuple((lo+delta)[::-1])]*np.prod(np.where(delta,u,1-u),axis=0)
        name=f'S{i+1:02}'
        initial.append(name+' '+' '.join(map(str,rough))+' '+str(i%3))
        angles[name]=[origin.tolist(),[rx,ry,rz]]
        Image.fromarray(np.rint(values.reshape(41,41)).astype('uint8')).save(dest/f'section{i+1:02}.png')
        keys[name]=np.rint(pos[:,[4*41+4,4*41+36,36*41+20]].T).astype(int).tolist()
    return keys, initial, angles

if __name__=='__main__':
    print(json.dumps(make(np.load(sys.argv[1]),Path('.'))))
