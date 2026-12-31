from pathlib import Path
T=Path(__file__).resolve().parents[1]
A=T/'environment/assets'
from collections import Counter,defaultdict
import csv,zipfile,io,os,json
from PIL import Image
import random
from pathlib import Path as P
d=P(os.environ.get('MELOPS','data/17404087'))
arc=zipfile.ZipFile(d/'Melops_head.zip') if (d/'Melops_head.zip').exists() else None
files={P(f).stem for f in (arc.namelist() if arc else (d/'index.txt').read_text().splitlines())}
allfish=list(csv.DictReader(open(d/'Melops_metadata.txt'),delimiter='\t'))
def sample():
 rv=random.Random(76543);filelist=[];panels=[]
 for yr in ['2018','2024']:
  pool={}
  rows=[v for v in allfish if v['year']==yr and v['sex']=='s'and v['filename_year'] in files and v['suspected_tagloss']=='0' and v['validated_sex']=='1'and v['blurry']=='0'and v['tagged']=='1']
  for v in rows:pool.setdefault((v['ID'],v['date']),{})[v['side']]=v
  byid={}
  for (ident,dt),q in sorted(pool.items(),key=lambda x:x[0][1][::-1]):
   if len(q)==2 and set(q)=={'left','right'}:byid[ident]=[q[x]['filename_year'] for x in ('left','right')]
  panels.append(byid)
  print(yr,len(byid))
 a,b=panels
 common,=sorted(set(a)&set(b))
 for panel in (a,b):
  sel=rv.sample(sorted(set(panel)-{common}),15)+[common];rv.shuffle(sel)
  print(sel.index(common)+1,panel[common]);filelist+=[s for v in sel for s in panel[v]]
 return filelist
names=sample()
ref=[]
for n in range(32):
 photos=[]
 for name in names[2*n:2*n+2]:
  raw=io.BytesIO(arc.read('Melops_head/'+name+'.jpg')) if arc else d/(name+'.jpg')
  im=Image.open(raw).convert('RGB')
  im.thumbnail((380,320),Image.Resampling.LANCZOS)
  photos.append(im)
 page=Image.new('RGB',(760,320),(128,128,128))
 for j,im in enumerate(photos):page.paste(im,(380*j+(380-im.width)//2,(320-im.height)//2))
 fn=f"{'ab'[n//16]}{1+n%16:02d}"
 page.save(A/(fn+'.png'),compress_level=8)
 ids={r['ID'] for r in allfish if r['filename_year']in names[2*n:2*n+2]}
 assert len(ids)==1
 ref.append(ids.pop())
assert len(set(ref))==31
common,=set(ref[:16])&set(ref[16:])
(T/'tests/gt.json').write_text(json.dumps({'link':[ref.index(common)+1,ref[16:].index(common)+1]})+'\n')
