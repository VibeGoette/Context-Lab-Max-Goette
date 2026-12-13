"""Half-sized blocks, same word budget. A separate local experiment."""
from collections import Counter
import json
from pathlib import Path
import argparse
import re
import sys
import numpy as np
from audit import Index, adjacent, filtered, contrast
from belege import words, z, joined, evidence, local, top
from oracle import ROOT, ANS, save
sys.path.insert(0,str(ANS))
from quelle import blocks, digest


def make(m, width):
    seg, terms, speakers = [], [], []
    for idx, turn in enumerate(m['meeting_transcripts']):
        s=turn['content']
        marks=list(re.finditer(r'\w+',s.lower()))
        assert len(s)==len(s.lower())
        name=turn['speaker']
        label=' '+' '.join(words(name))+' '
        j=0
        while j<len(marks):
            if len(terms)%width==0:
                seg.append([])
            k=min(len(marks),j+width-len(terms)%width)
            text=s[marks[j].start() if j else 0:marks[k].start() if k<len(marks) else len(s)]
            seg[-1].append((idx,k-j,name,text.strip()))
            terms.extend(t.group() for t in marks[j:k])
            speakers.extend([label]*(k-j))
            j=k
    return seg,terms,speakers


def rank(m,width):
    seg,terms,speakers=make(m,width)
    idx=Index([filtered(terms[i:i+width]) for i in range(0,len(terms),width)])
    for question in m['specific_query_list']:
        tokens=words(question['query'])
        q=' '+' '.join(tokens)+' '
        selected={s for s in set(speakers) if s.strip() and s in q}
        count=np.zeros(len(seg)*width)
        if selected:
            count[:len(terms)]=[s in selected for s in speakers]
        bm=z(idx.scores(tokens))
        signal=2*z(count.reshape(-1,width).mean(1))
        yield sorted(map(int,top(bm+signal+adjacent(bm))[:512//width])),seg


def run(data,folder,split):
    result,records,prompts=[],[],{}
    for i,_,m,_,qs,ends,_ in joined(data/(split+'.jsonl'),data/'ems.zip',split):
        ref=local(m['meeting_transcripts'],m['specific_query_list'])
        orig,_=blocks(m)
        for j,(q,f,a,b) in enumerate(zip(qs,ref,rank(m,128),rank(m,64),strict=True)):
            assert orig==a[1] and a[0]==sorted(top(f['local'])[:4])
            ids,_=evidence(q,ends)
            if not ids:
                continue
            rec=dict(i=i,q=j,n=len(ids))
            row=dict(i=i)
            for name,(win,seg),width in [('local',a,128),('short',b,64)]:
                units=[set(range(l//width,(r-1)//width+1)) for l,r in ids.values()]
                full=sum(u.issubset(win) for u in units)
                cap=len(set().union(*units))<=512//width
                row[name]=full/len(ids)
                row[name+'_all']=int(full==len(ids))
                row[name+'_any']=int(full>0)
                row[name+'_cap']=int(cap)
                if split=='test':
                    passage='\n[...]\n'.join('\n'.join(who+': '+t for _,_,who,t in seg[k]) for k in win)
                    v=dict(q=q['query'],passage=passage)
                    h=digest(v)
                    prompts[h]=v
                    rec[name]=h
                    rec[name+'_full']=full
                    rec[name+'_words']=sum(c for k in win for _,c,_,_ in seg[k])
                    assert rec[name+'_words']<=512
            records.append(rec)
            result.append(row)
    if split=='test':
        folder.mkdir(exist_ok=True,parents=True)
        save(folder/'design.jsonl',records)
        save(folder/'prompts.jsonl',[dict(sha=h,**v) for h,v in prompts.items()])
    stats={}
    for key in ('','_all','_any','_cap'):
        info=contrast(result,lambda r:r['short'+key]-r['local'+key])
        for method in ('local','short'):
            info[method]=sum(r[method+key] for r in result)
        stats[key or 'fraction']=info
    return stats


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    p.add_argument('--out',type=Path,default=ROOT/'v5/short-local')
    args=p.parse_args()
    print(json.dumps({s:run(args.data,args.out,s) for s in ('test','train')},indent=2))
