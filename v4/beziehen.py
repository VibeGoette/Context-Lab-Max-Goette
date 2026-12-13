"""Local download only. Do not commit the working data or the model files."""
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlopen
import hashlib,shutil,sys
P=Path(__file__).resolve().parent
D=P/'daten'
V3=P.parent/'v3'/'resultate'/'test.csv'
D.mkdir(exist_ok=True)
sums={n:h for h,n in (ln.split('  ') for ln in (P/'quellen.sha256').read_text().splitlines())}
sums['train.jsonl']='55964a968e4b4c1c9da2434678f213f3b70c0c3d3cf609f5cd4ecd44cc8d2427'
commit='d8459311a6578cd438a785bf19dd2fa757ade1c5'
urls={s+'.jsonl':'https://raw.githubusercontent.com/Yale-LILY/QMSum/main/data/ALL/jsonl/'+s+'.jsonl' for s in ('train','test')}
urls['ems.zip']='https://codeload.github.com/hkim-etri/ExplainMeetSum/zip/'+commit
models={'minilm.onnx':'sentence-transformers/all-MiniLM-L6-v2/resolve/main/onnx/model.onnx','tokenizer.json':'sentence-transformers/all-MiniLM-L6-v2/resolve/main/tokenizer.json','qwen.gguf':'Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf'}
def digest(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(path,key):
 if key=='ems.zip':
  with ZipFile(path) as z:
   if z.comment.decode()!=commit:raise ValueError('Unexpected commit')
   expected=dict(line.strip().split('  ')[::-1] for line in (P/'ems.sha256').read_text().splitlines())
   got={n.split('/',1)[1]:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if '/ExplainMeetSum/' in n and n.endswith('.json') and ('/test/' in n or '/train/' in n)}
   if got!=expected:raise ValueError('Unexpected ExplainMeetSum files')
 elif digest(path)!=sums[key]:raise ValueError(key)
def run():
 if '--modelle' in sys.argv:
  urls.update({k:'https://huggingface.co/'+v for k,v in models.items()})
 if '--texte' not in sys.argv:
  if digest(V3)!='90c988c8c67d4224e9f346e06972223674cb8a0d9c4385370ffb90dacfc203f9':raise ValueError('V3 selection changed')
  shutil.copyfile(V3,D/'auswahl.csv')
 for name,url in urls.items():
  f=D/name
  if not f.exists():
   part=f.with_suffix(f.suffix+'.tmp')
   with urlopen(url,timeout=240) as r,open(part,'wb') as out:shutil.copyfileobj(r,out)
   verify(part,name);part.replace(f)
  verify(f,name);print(name,'OK')
if __name__=='__main__':run()
