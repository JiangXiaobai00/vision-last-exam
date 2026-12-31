from pathlib import Path as P
from PIL import Image,ImageDraw
import hashlib,json
a=Image.open('public/p0_8.png').convert('RGB')
b=Image.new('RGB',(800,3*520),'white')
for i,(k,box)in enumerate([('06',(2080,1320,2880,1820)),('09',(560,410,1360,910)),('10',(2120,240,2920,740))]):
 b.paste(a.crop(box),(0,520*i+20))
 ImageDraw.Draw(b).text((15,520*i+2),'field_'+k+'     Fig. 8    '+str(box),fill='black')
b.save('bul-comparison.jpg',quality=96,subsampling=0)
print('crops',P('bul-comparison.jpg').stat().st_size)
