"""Make two independent, blinded local review packets. No network or API calls."""
import argparse
import csv
import json
from pathlib import Path
from secrets import SystemRandom
from oracle import ROOT, ANS, read, cached
from hashlib import sha256


def packets(args):
    rng=SystemRandom()
    data=read(args.data/'test.jsonl')
    rows=read(args.run/'design.jsonl')
    answers=cached(args.cache,args.run)
    assert len(rows)==len({(r['i'],r['q']) for r in rows})==243
    for r in rows:
        for m in ['bm','local']:
            if r[m] not in answers:
                raise ValueError('Generate all paired answers before preparing review packets')
    args.out.mkdir(parents=True,exist_ok=False)
    for reviewer in ('A','B'):
        folder=args.out/('reviewer-'+reviewer)
        folder.mkdir()
        (folder/'transcripts').mkdir()
        key=[]
        rng.shuffle(rows)
        with (folder/'ratings.csv').open('x',encoding='utf-8',newline='') as fp:
            writer=csv.writer(fp)
            writer.writerow(['item','side','grade_0_1_2','unsupported_claims','abstained','supporting_turn_ids','notes'])
            for pos,r in enumerate(rows,1):
                m=data[r['i']]
                q=m['specific_query_list'][r['q']]['query']
                item=f'{reviewer}-{pos:03d}'
                source=f"transcripts/{r['i']:03d}.txt"
                path=folder/source
                if not path.exists():
                    path.write_text('\n'.join(f"{n}  {s['speaker']}  {s['content']}" for n,s in enumerate(m['meeting_transcripts'])),encoding='utf-8')
                methods=['bm','local']
                rng.shuffle(methods)
                contents=[f'Item {item}',f'Source file {source}',q]
                for side,method in zip(('A','B'),methods,strict=True):
                    value=answers[r[method]]['text']
                    contents.append('Answer '+side+'\n'+value)
                    writer.writerow([item,side]+['']*5)
                    key.append(dict(item=item,side=side,meeting=r['i'],question=r['q'],method=method,
                                    same_prompt=r['bm']==r['local'],output_hash=sha256(value.encode()).hexdigest()))
                (folder/(item+'.txt')).write_text('\n\n'.join(contents),encoding='utf-8')
        (args.out/('coordinator-'+reviewer+'.json')).write_text(json.dumps(key),encoding='utf-8')
    print('Two separate local review folders prepared. Keep both coordinator files private.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,default=ROOT/'v5/paired-local')
    p.add_argument('--cache',type=Path,default=ANS/'resultate')
    p.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    p.add_argument('--out',type=Path,default=ROOT/'v5/review-local')
    packets(p.parse_args())
