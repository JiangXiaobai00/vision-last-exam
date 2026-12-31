from PIL import Image,ImageDraw
from pathlib import Path as P
import json,hashlib,random,sys
CODES={'BUE':'A','BUL':'A','Built up edge':'A','Adhered material':'A','Flank wear':'F','Micro-chipping':'C','Micro chipping':'C','Peeling of coating':'P','Peeling off':'P'}
def make(src,out):
 spec=json.loads(P('regions.json').read_text())
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 files=out/'environment/assets'
 for p in [files,out/'tests',out/'authoring']:p.mkdir(exist_ok=True,parents=True)
 rr=random.Random(80363)
 order=list(spec);rr.shuffle(order)
 manifest={};key={};labels=[]
 for j,k in enumerate(order,1):
  q=spec[k]
  path=src/(q['fig']+'.png')
  a=Image.open(path).convert('RGB')
  draw=ImageDraw.Draw(a)
  for rect in q['blank']:draw.rectangle(rect,fill=(23,42,56))
  im=a.crop(q['area'])
  name=f'field_{j:02d}'
  Image.frombytes('RGB',im.size,im.tobytes()).save(files/(name+'.png'))
  probes=[[x-q['area'][0],y-q['area'][1],CODES[label]]for x,y,label in q['tips']]
  rr.shuffle(probes)
  manifest[name]={'source':k,'probes':probes,'sha256':sha(files/(name+'.png')),'source_sha256':sha(path)}
  key[name]=''.join(x[2]for x in probes)
  labels.append(name+'   '+('orange' if q['fig']=='p0_8' else 'red   ')+'   '+'  '.join(f'({x},{y})'for x,y,_ in probes))
 (out/'authoring/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 (out/'tests/gt.json').write_text(json.dumps({'fields':key})+'\n')
 (out/'authoring/probes.txt').write_text('\n'.join(labels)+'\n')
 print(key,sum(p.stat().st_size for p in files.glob('*.png')))
if __name__=='__main__':make(P(sys.argv[1]),P(sys.argv[2]))
