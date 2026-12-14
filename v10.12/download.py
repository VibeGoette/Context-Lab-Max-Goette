"""Optional downloads of official public inputs, SHA-256 verified."""
from pathlib import Path
import sys,hashlib,urllib.request
from core import P
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
bge='https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/'
urls={'locomo10.json':'https://raw.githubusercontent.com/snap-research/locomo/main/data/locomo10.json',
      'model.onnx':bge+'onnx/model.onnx','tokenizer.json':bge+'tokenizer.json'}
for line in (P/'input.sha256').read_text().splitlines():
    sha,name=line.split()
    f=root/name
    if not f.exists():
        with urllib.request.urlopen(urls[name],timeout=240)as r:raw=r.read()
        if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Different version: '+name)
        f.write_bytes(raw)
    if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise ValueError('Verify local file: '+name)
    print(name,'OK')
