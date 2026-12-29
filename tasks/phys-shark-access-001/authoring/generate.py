"""Run from a directory containing res/model17533307.0 and the supplied helper files.
Build the orthographic rasterizer with g++ -O3 -shared -fPIC raster.cc -o raster.so.
"""
from fossils import shark
from pack import *
from ray import depth
names=['Endocast','Glossopharyngeal nerve','Hyoid','L-palatoquadrate','Lower endocast','Meckel cartilage','Neurocranium','Notochord','R-palatoquadrate','Saccular chamber','Semicircular canals']
order=[7,5,1,8,4,9,2,0,10,3,6]
m=shark();imgs={}; surface=[]
# Coordinate convention: x is depth, y along specimen, z transverse.
for i,j in enumerate(order,1):
 x=m[j][:,:,[2,1,0]].astype('d')-[255.25,128.25,0]
 l,h=depth(x,544,1152);surface.append((l,h))
 for k,B in [('L',l),('H',h)]:imgs['part%02d%s'%(i,k)]=np.where(np.isfinite(B),np.rint(B*32),0).astype(np.uint16)
if __name__=='__main__':
 for k,v in imgs.items():Image.fromarray(v).save(k+'.png')
