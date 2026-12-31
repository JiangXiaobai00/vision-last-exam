"""Join archive metadata to all submitted pixels independently of the selection script.
Usage: python checkfish.py /path/to/Melops /path/to/task
"""
import csv,sys,zipfile,io,hashlib
from collections import Counter
from pathlib import Path as P
from PIL import Image
from datetime import datetime
data,task=map(P,sys.argv[1:])
arc=zipfile.ZipFile(data/'Melops_head.zip') if (data/'Melops_head.zip').exists() else None
rows={r['filename_year']:r for r in csv.DictReader((data/'Melops_metadata.txt').open(),delimiter='\t')}
def digest(tile):
 return hashlib.sha256(tile.tobytes()).digest()
tiles={}
for path in (task/'environment/assets').glob('*.png'):
 page=Image.open(path).convert('RGB')
 for x,side in [(0,'left'),(380,'right')]:
  tiles[digest(page.crop((x,0,x+380,320)))]=(path.stem,side)
assert len(tiles)==64
seen={}
for name,r in rows.items():
 if r['year']not in {'2018','2024'} or r['tagged']!='1' or r['blurry']!='0' or r['suspected_tagloss']!='0' or r['sex']!='s' or r['validated_sex']!='1':continue
 file=name+'.jpg'
 if not arc and not (data/file).is_file():continue
 if arc and 'Melops_head/'+file not in arc.namelist():continue
 original=io.BytesIO(arc.read('Melops_head/'+file)) if arc else data/file
 photo=Image.open(original).convert('RGB')
 photo.thumbnail((380,320),Image.Resampling.LANCZOS)
 tile=Image.new('RGB',(380,320),'gray')
 tile.paste(photo,((380-photo.width)//2,(320-photo.height)//2))
 if digest(tile) not in tiles:continue
 code,side=tiles[digest(tile)]
 assert side==r['side'] and r['year']=={'a':'2018','b':'2024'}[code[0]]
 assert (code,side) not in seen
 seen[code,side]=(r['ID'],r['date'],r['length'],r['sightingnumb'])
assert len(seen)==64
results=[]
for side in ['left','right']:
 def survey(s):return [seen[f'{s}{i:02d}',side] for i in range(1,17)]
 a,b=survey('a'),survey('b')
 assert len({q[0]for q in a})==len({q[0]for q in b})==16
 match,=[(i,j) for i,u in enumerate(a,1) for j,v in enumerate(b,1)if u[0]==v[0]]
 results.append(match)
 i,j=match
 fmt=lambda q:datetime.strptime(q[1],'%d.%m.%Y')
 print(side,match,a[i-1],b[j-1],(fmt(b[j-1])-fmt(a[i-1])).days)
 print('alternative',a[2],b[5])
assert results[0]==results[1]
assert all(seen[name,'left']==seen[name,'right'] for name,_ in seen)
