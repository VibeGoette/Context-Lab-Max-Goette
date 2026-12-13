"""Fixed parent and half-block fusion. No fitted hyperparameters."""
import argparse
from pathlib import Path
import json
import numpy as np
from audit import Index, adjacent, filtered, contrast
from belege import words, z, joined, evidence, local, top
from short import make
from oracle import ROOT


def evaluate(data,split):
    rows=[]
    for i,_,m,_,qs,ends,_ in joined(data/(split+'.jsonl'),data/'ems.zip',split):
        seg,terms,speakers=make(m,64)
        n=len(seg)
        idx=Index([filtered(terms[k:k+64]) for k in range(0,len(terms),64)])
        labels=set(speakers)
        orig=local(m['meeting_transcripts'],m['specific_query_list'])
        for q,old,query in zip(qs,orig,m['specific_query_list'],strict=True):
            text=words(query['query'])
            whole=' '+' '.join(text)+' '
            match={s for s in labels if s.strip() and s in whole}
            count=np.zeros(n*64)
            if match:
                count[:len(terms)]=[s in match for s in speakers]
            base=z(idx.scores(text))
            short=base+2*z(count.reshape(n,64).mean(1))+adjacent(base)
            fused=z(short)+np.repeat(z(old['local']),2)[:n]
            parent={2*b+u for b in top(old['local'])[:4] for u in (0,1)}
            picks={'local':parent,'short':set(top(short)[:8]),'both':set(top(fused)[:8])}
            ids,_=evidence(q,ends)
            if not ids:
                continue
            row={'i':i}
            for k,selected in picks.items():
                full=sum(set(range(a//64,(b-1)//64+1))<=selected for a,b in ids.values())
                row[k]=full/len(ids)
                row[k+'_any']=int(full>0)
                row[k+'_all']=int(full==len(ids))
            rows.append(row)
    result={}
    for suffix in ('','_any','_all'):
        key=suffix or 'fraction'
        result[key]={k:float(np.mean([r[k+suffix] for r in rows])) for k in ['local','short','both']}
        for other in ['local','short']:
            result[key]['vs_'+other]=contrast(rows,lambda r:r['both'+suffix]-r[other+suffix])
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    data=p.parse_args().data
    print(json.dumps({s:evaluate(data,s) for s in ('test','train')},indent=2))
