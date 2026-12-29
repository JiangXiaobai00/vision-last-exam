"""From CT level zero, provide res/ct.npy (256 cubed, zyx as in NOTICE), run this file.
The imgs dictionary maps input names to PNG arrays, gold holds the acquisition log.
"""
from pack import *
V=np.load('res/ct.npy')
assert V.shape==(256,)*3
coarse=np.rint(V.reshape(128,2,128,2,128,2).mean((1,3,5))).astype('uint8')
imgs={'atlas%03d'%i:coarse[i:i+16].reshape(4,4,128,128).transpose(0,2,1,3).reshape(512,512)for i in range(0,128,16)}
rng=np.random.default_rng(6271)
pts=np.array([[x,y,z]for x in (36,64,92)for y in (36,64,92)for z in (36,64,92)])
sels=rng.choice(len(pts),16,replace=False);t,s=np.mgrid[-20:21,-20:21];gold={}
for j,index in enumerate(sels):
 axis,a,b=rng.integers(0,3),rng.integers(-2,3),rng.integers(-2,3)
 C=pts[index];xyz=np.roll(np.array([s,t,(s*a+t*b)/4]),int(axis),axis=0)
 q=xyz*2+C[:,None,None]*2+.5
 g=np.floor(q).astype(int);fraction=q-g
 im=0
 for mask in np.ndindex((2,2,2)):
  w=np.array(mask)[:,None,None]
  im=im+V[tuple((g+w)[::-1])]*np.where(w,fraction,1-fraction).prod(0)
 imgs['section%02d'%(j+1)]=np.rint(im).astype('uint8')
 gold['S%02d'%(j+1)]=[int(index+1),int(axis),int(a),int(b)]
if __name__=='__main__':
 for k,v in imgs.items():Image.fromarray(v).save(k+'.png')
 print(json.dumps(gold))
