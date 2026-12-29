from pathlib import Path as P
import numpy as np,json,hashlib,re,sys,shutil
from PIL import Image
def stl(path):
 p=P(path);a=np.memmap(p,dtype=np.dtype([("n","<f",(3,)),("v","<f",(3,3)),("x","<u2")]),offset=84,mode="r")
 assert len(a)==int.from_bytes(p.open('rb').read(84)[-4:],'little')
 return a['v'].astype('d')
def source(n,files):
 d=json.load(open('res/z%d.json'%n));m=d["metadata"]
 auth=', '.join(k['name'] for k in m['creators']);r=m["license"]["id"]
 code={'cc-zero':'CC0-1.0','cc-by-4.0':'CC-BY-4.0'}[r]
 url='https://creativecommons.org/'+('publicdomain/zero/1.0/' if r=='cc-zero' else 'licenses/by/4.0/')
 lines=[]
 for i in files:
  x=d['files'][i];p=P('res/model%d.%d'%(n,i));b=p.read_bytes()
  assert len(b)==x['size'] and 'md5:'+hashlib.md5(b).hexdigest()==x['checksum']
  lines.append('%s  (res/%s) SHA256 %s'%(x['key'],p.name,hashlib.sha256(b).hexdigest()))
 return code,auth+'\n'+m['title']+'\nhttps://zenodo.org/records/'+str(n)+'\nhttps://doi.org/'+m['doi']+'\n'+code+' '+url+'\n'+'\n'.join(lines)
