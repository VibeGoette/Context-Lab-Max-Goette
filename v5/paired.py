"""Reconstruct the BM25 vs enhanced prompts directly, without training the V3 encoder."""
import argparse
import json
from pathlib import Path
import sys
from oracle import ROOT, ANS, save
sys.path.insert(0,str(ANS))
from quelle import blocks, digest
from belege import joined, local, evidence, top


def prepare(data, out):
    out.mkdir(parents=True,exist_ok=True)
    records, prompts = [], {}
    for i,_,m,_,qs,ends,_ in joined(data/'test.jsonl',data/'ems.zip'):
        seg,_=blocks(m)
        for j,(q,f) in enumerate(zip(qs,local(m['meeting_transcripts'],m['specific_query_list']),strict=True)):
            ids,_=evidence(q,ends)
            if not ids:
                continue
            r=dict(i=i,q=j,n=len(ids))
            for method in ('bm','local'):
                win=sorted(map(int,top(f[method])[:4]))
                passage='\n[...]\n'.join('\n'.join(name+': '+t for _,_,name,t in seg[k]) for k in win)
                v=dict(q=q['query'],passage=passage)
                h=digest(v)
                prompts[h]=v
                r[method]=h
                r[method+'_words']=sum(c for k in win for _,c,_,_ in seg[k])
                r[method+'_full']=sum(all(k in win for k in range(a//128,(b-1)//128+1)) for a,b in ids.values())
            records.append(r)
    assert len(records)==243
    save(out/'design.jsonl',records)
    save(out/'prompts.jsonl',[dict(sha=h,**v) for h,v in prompts.items()])
    print(len(records),'questions',len(prompts),'distinct prompts')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    p.add_argument('--out',type=Path,default=ROOT/'v5/paired-local')
    args=p.parse_args()
    prepare(args.data,args.out)
