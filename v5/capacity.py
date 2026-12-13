"""Post hoc check. The union of touched blocks gives an exact all-evidence bound."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'v4'))
from belege import evidence,joined,local,top


def limits(data,split):
    counts=Counter()
    for _,_,m,_,qs,ends,_ in joined(data/(split+'.jsonl'),data/'ems.zip',split):
        for question,r in zip(qs,local(m['meeting_transcripts'],m['specific_query_list']),strict=True):
            ids,_=evidence(question,ends)
            if not ids:
                continue
            needed={z for a,b in ids.values() for z in range(a//128,(b-1)//128+1)}
            counts['n']+=1
            if len(needed)>4:
                counts['impossible_at_4']+=1
                if sum(b-a for a,b in ids.values())<=512:
                    counts['impossible_at_4_but_at_most_512_evidence_words']+=1
            for k in (1,2,4,6,8,12,16):
                if len(needed)<=k:
                    counts[f'possible_{k}']+=1
                for method in ('bm','local'):
                    if needed.issubset(top(r[method])[:k]):
                        counts[f'{method}_{k}']+=1
    assert counts['n']==counts['impossible_at_4']+counts['possible_4']
    return dict(counts)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    data=parser.parse_args().data
    print(json.dumps({s:limits(data,s) for s in ('test','train')},indent=2))
