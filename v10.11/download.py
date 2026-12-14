"""Optional download of the five public inputs only. No prompts, keys or uploads."""
from pathlib import Path
import sys,hashlib,urllib.request
P=Path(__file__).resolve().parent
root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
for line in (P/'input.sha256').read_text().splitlines():
    sha,name=line.split()
    if name.endswith('.jsonl'):
        url='https://raw.githubusercontent.com/Yale-LILY/QMSum/main/data/ALL/jsonl/'+name
    else:
        url='https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/'+('onnx/' if name.endswith('onnx')else '')+name
    f=root/name
    if not f.exists():
        with urllib.request.urlopen(url,timeout=240)as r:raw=r.read()
        if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Different version: '+name)
        f.write_bytes(raw)
    if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise ValueError('Verify local file: '+name)
    print(name,'OK')
