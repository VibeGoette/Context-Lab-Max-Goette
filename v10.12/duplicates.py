"""Optional check of within-dialogue duplication in the source questions."""
from pathlib import Path
import json,re,hashlib,sys
from core import P
f=Path(sys.argv[1])/'locomo10.json'
assert hashlib.sha256(f.read_bytes()).hexdigest()==(P/'input.sha256').read_text().split()[0]
meta=json.loads((P/'meta.json').read_text())
excluded=[]
for d,info in zip(json.loads(f.read_text()),meta):
    seen=set()
    for j,k,_ in info['items']:
        s=' '.join(re.findall(r'\w+',d['qa'][j]['question'].lower()))
        if s in seen:excluded.append([d['sample_id'],j])
        seen.add(s)
print(excluded)
(P/'duplicates.json').write_text(json.dumps(excluded)+'\n')
