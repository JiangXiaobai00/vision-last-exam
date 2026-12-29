"""Use res/mil06.jpg, res/mil07.jpg and res/mil08.jpg from NOTICE.
Run this file with numpy and Pillow to recreate the two RGB plates.
The logged centres are in an inspection grid 1430 pixels wide with a 76 row trim.
"""
from pathlib import Path as P
from PIL import Image,ImageOps
import json,numpy as np
def photo(i):return ImageOps.exif_transpose(Image.open('res/mil0%d.jpg'%i)).convert('RGB')
def box(im,x,y,w,h):
 a,b=im.width/1430,im.height/1073
 return im.crop(tuple(round(z)for z in ((x-w/2)*a,(y+76-h/2)*b,(x+w/2)*a,(y+76+h/2)*b)))
records=json.loads(P(__file__).with_name('record.json').read_text())
board=box(photo(7),715,296,1430,580).resize((2860,1160),Image.Resampling.LANCZOS)
atlas=Image.new('RGB',(1120,8*286),(35,38,41));images={6:photo(6),8:photo(8)}
for i,(src,x,y,rot) in enumerate(records):
 im=box(images[src],x,y,18,86).resize((56,258),Image.Resampling.LANCZOS)
 if rot:im=im.transpose(Image.Transpose.ROTATE_180)
 atlas.paste(im,(140*(i%8)+42,286*(i//8)+14))
atlas=atlas.crop((0,0,1120,286*((len(records)+7)//8)))
board.save('register.png');atlas.save('details.png')
