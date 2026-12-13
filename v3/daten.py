"""Reproduce the reduced public dataset without storing summaries."""
from pathlib import Path
import urllib.request, json, glob, hashlib, re, zlib
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from collections import Counter
P=Path(__file__).resolve().parent
B=128
D=1024
SEEDS=(17,31,53)
HASH={'train':'178a25826309a9cd3e699ecf5f5e8c8b3530a24695080dce5a797c4d380e712c','val':'015abeee3871446829a8bb9a34ec8ab295be7f6f4ff5221b75dad280226f5616','test':'cb02121eac1d5bb252b67e8f0ae8d1666602ebaf61e72f30f7a914ac8de2aa32'}
def dumps(z):return json.dumps(z,ensure_ascii=False,separators=(',',':'))
def get(s):
 (P/'daten').mkdir(exist_ok=True)
 files=sorted((P/'daten').glob(s+'_*.txt'))
 if not files:
  url='https://raw.githubusercontent.com/Yale-LILY/QMSum/main/data/ALL/jsonl/'+s+'.jsonl'
  try:raw=urllib.request.urlopen(url,timeout=80).read()
  except Exception:raw=urllib.request.urlopen(url.replace('/main/','/master/'),timeout=80).read()
  d=[]
  for l in raw.decode().split('\n'):
   if not l.strip():continue
   z=json.loads(l)
   d.append([[[t['speaker'],t['content']] for t in z['meeting_transcripts']],[[q['query'],q['relevant_text_span']] for q in z['specific_query_list']]])
 else:d=[json.loads(l) for f in files for l in f.read_text().split('\n') if l.strip()]
 raw=('\n'.join(map(dumps,d))+'\n').encode()
 if hashlib.sha256(raw).hexdigest()!=HASH[s]:raise ValueError('Different source data for '+s)
 if not files:(P/'daten'/(s+'_001.txt')).write_bytes(raw)
 return d
def words(t):return re.findall(r'\w+',t.lower())
def content(t):return [z for z in t if z not in ENGLISH_STOP_WORDS and len(z)>1]
def split(m):
 w=[words(text) for _,text in m];pos=np.cumsum([0]+[len(z) for z in w])
 txt=sum(w,[]);blocks=[Counter(content(txt[j:j+B])) for j in range(0,len(txt),B)]
 return pos,blocks
def corpus():
 d=[x for m,q in get('train') for x in split(m)[1]]
 df=Counter(k for row in d for k in row);idf={k:float(1+np.log((len(d)+1)/(v+1))) for k,v in df.items()}
 return idf,d
def features(rows,idf):
 x=np.zeros((len(rows),D),np.float32)
 for j,row in enumerate(rows):
  for key,count in row.items():
   if key not in idf:continue
   h=zlib.crc32(key.encode())
   x[j,h%D]+= (1 if h&D else -1)*idf[key]*(1+np.log(count))
 return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-8)
if __name__=='__main__':
 for s in HASH:print(s,len(get(s)),HASH[s])
