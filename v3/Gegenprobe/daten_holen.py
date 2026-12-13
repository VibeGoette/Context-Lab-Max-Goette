"""Lädt öffentliche JSON-Dateien oder verarbeitet lokale Git-Checkouts. Nur Datensätze, kein Fremdcode."""
import hashlib, urllib.request, json, os, time, sys
from pathlib import Path
ROOT=Path(__file__).parent
TARGET=Path(os.environ.get('MWDIR',ROOT/'daten'))
def get(name,sha):
    is_sgd=name.startswith('sgd/')
    repo='google-research-datasets/dstc8-schema-guided-dialogue' if is_sgd else 'budzianowski/multiwoz'
    suffix='test/'+name.split('/')[-1] if is_sgd else 'data/MultiWOZ_2.2/'+name
    path=os.environ.get('SGD_ROOT' if is_sgd else 'MULTIWOZ_ROOT')
    if path:
        raw=(Path(path)/suffix).read_bytes()
    else:
        last=None
        for branch in ['master','main']:
            url=f'https://raw.githubusercontent.com/{repo}/{branch}/{suffix}'
            try:
                with urllib.request.urlopen(url,timeout=60) as response:raw=response.read()
                break
            except OSError as exc:last=exc
        else:raise OSError(f'Download fehlgeschlagen. Lokalen Checkout von {repo} angeben.') from last
    if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=sha:
        raise ValueError(f'Abweichende Datei {name}. Erwartete Git-Blob-ID {sha}')
    data=[]
    for d in json.loads(raw):
        rows=[]
        for j,t in enumerate(d['turns']):
            states={} if is_sgd else {k:v for frame in t['frames'] for k,v in frame.get('state',{}).get('slot_values',{}).items()}
            rows.append([j if is_sgd else int(t['turn_id']),t['speaker'],t['utterance'],states])
        data.append([d['dialogue_id'],rows])
    destination=TARGET/name
    destination.parent.mkdir(exist_ok=True,parents=True)
    destination.write_text(json.dumps({'blob':sha,'dialogs':data},ensure_ascii=True,separators=(',',':')),encoding='utf8')
    print(name,len(data))
if __name__=='__main__':
    for name,sha in json.loads((ROOT/'alle_quellen.json').read_text()).items():get(name,sha)
