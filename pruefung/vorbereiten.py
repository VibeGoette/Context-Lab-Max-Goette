"""Generate two independent, blinded review packets. No network calls."""
import csv, hashlib, json, os, random, sys
from pathlib import Path
P = Path(__file__).resolve().parent
A = P.parent / 'v3' / 'antworttest'
os.environ['DATEN'] = str(A/'cache')
if not (A/'cache'/'test.jsonl').is_file() or not (A/'resultate'/'qwen.jsonl').is_file():
    sys.exit('Generate QMSum and Qwen outputs locally first. See v3/README.md.')
sys.path.insert(0, str(A))
from quelle import get, load, chosen, digest
data = get()
tasks = load()
answers = {r['sha']: r['text'] for r in map(json.loads, (A/'resultate'/'qwen.jsonl').read_text().splitlines())}
expected = {(int(r['i']),int(r['q']),r['method']):r['digest'] for r in csv.DictReader(open(A/'resultate'/'qwen.csv'))}
ids = chosen(data)
if len(ids) != 35 or len(answers) != 70:
    sys.exit('Expected 35 complete pairs.')
for i,j in ids:
    for m in ['bm','local']:
        k=digest(tasks[i,j,m])
        if k not in answers or k != expected[i,j,m]:
            sys.exit('Prompt mismatch.')
target = P/'lokal'
target.mkdir(exist_ok=False)
rng = random.SystemRandom()
with (target/'coordinator-key.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['packet','item','meeting','question','A','B','sha256_A','sha256_B'])
    for reviewer in [1,2]:
        dest=target/str(reviewer)
        dest.mkdir()
        (dest/'claims.csv').write_text('item,answer,claim,turns,label,notes\n')
        rng.shuffle(ids)
        with (dest/'ratings.csv').open('w',newline='') as rf:
            rw=csv.writer(rf)
            rw.writerow(['item','answer','score_0_1_2','unsupported_commitment','notes'])
            for n,(i,j) in enumerate(ids,1):
                order=['bm','local']
                rng.shuffle(order)
                pair=[answers[digest(tasks[i,j,k])] for k in order]
                item=f'case-{n:02}'
                doc=[data[i]['specific_query_list'][j]['query'],'','A',pair[0],'','B',pair[1],'','Transcript']
                doc += [f"{t} | {u['speaker']} | {u['content']}" for t,u in enumerate(data[i]['meeting_transcripts'])]
                (dest/(item+'.txt')).write_text('\n'.join(doc)+'\n',encoding='utf-8')
                for side in ['A','B']:
                    rw.writerow([item,side,'','',''])
                w.writerow([reviewer,item,i,j,*order,*[hashlib.sha256(a.encode()).hexdigest() for a in pair]])
print('Two local packets generated. Keep the coordinator key private.')
