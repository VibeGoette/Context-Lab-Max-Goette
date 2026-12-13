"""Exploratory V4 audit. Usage: python -B independent.py PATH_TO_DATEN
Reconstruct from the original JSON, then compare with V4.
"""
import json, re, sys, zipfile
from collections import Counter
from pathlib import Path
from statistics import mean
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

def tokens(text):
    return re.findall(r'\w+', text.lower())

def content(text):
    return Counter(t for t in text if len(t)>1 and t not in ENGLISH_STOP_WORDS)

def normalize(v):
    return (v-v.mean())/max(v.std(),1e-8)

def analyze(meeting, annot, name, idx):
    corpus=[]; speakers=[]; units={}
    domain=annot['domain'].split('(')[0]
    group={'Academic':name[:3],'Product':name[:-1],'Committee':name.split('_')[0]}[domain]
    for i,(turn,ref) in enumerate(zip(meeting['meeting_transcripts'],annot['meeting_transcripts'], strict=True)):
        assert all(turn[k]==ref[k] for k in ('speaker','content'))
        start=len(corpus)
        for j,s in enumerate(ref['sentence_level_content']):
            text=s['dialogue_sentence']; a=len(corpus); corpus.extend(tokens(text))
            units[i,j]=(text, set(range(a//128, (len(corpus)-1)//128+1)),len(corpus)-a)
        assert corpus[start:]==tokens(turn['content'])
        speakers.extend([tuple(tokens(turn['speaker']))]*(len(corpus)-start))
    blocks=[content(corpus[t:t+128]) for t in range(0,len(corpus),128)]
    m=len(blocks)
    length=np.array([b.total() for b in blocks])
    norm=1.2*(.25+.75*length/max(length.mean(),1e-9))
    names=set(speakers)-{()}
    for j,(q,auth) in enumerate(zip(meeting['specific_query_list'],annot['explainable_qmsum']['specific_query_list'],strict=True)):
        assert q['query']==auth['query']
        v=tokens(q['query'])
        found={p for p in names if any(tuple(v[k:k+len(p)])==p for k in range(len(v)))}
        counts=np.bincount([i//128 for i,s in enumerate(speakers) if s in found],minlength=m)
        score=np.zeros(m)
        for w in content(v):
            tf=np.array([b[w] for b in blocks])
            score+=np.log((m+1)/(np.count_nonzero(tf)+.5))*(tf*2.2)/(tf+norm)
        b=normalize(score)
        s=2*normalize(counts/128)
        h=np.convolve(b,[.5,0,.5],mode='same')
        labels={}
        for answer in auth['explainable_answer']:
            for e in answer['evidence']:
                if e['type']=='CES':
                    key=e['turn_index'],e['sent_index']
                    text,blocks_used,n=units[key]
                    assert text==e['content'] and n>0
                    labels[key]=blocks_used
        if not labels:continue
        row=dict(mid=idx,qid=j,domain=domain,group=group,active=bool(found),multiple=len(found)>1,units=len(labels))
        for key,d in dict(bm=b,speaker=b+s,near=b+h,local=b+s+h,wrong=b+np.roll(s,m//2)+h).items():
            chosen=sorted(range(m),key=lambda i:-d[i])[:4]
            row[key]=sum(x<=set(chosen) for x in labels.values())/len(labels)
            row[key+'_rank']=chosen
        yield row

def collect(folder,split):
    def queries(obj):
        return tuple(q['query'] for q in obj['specific_query_list'])
    meetings=[json.loads(line) for line in (folder/(split+'.jsonl')).read_text(encoding='utf-8').splitlines() if line.strip()]
    index={queries(obj):i for i,obj in enumerate(meetings)}
    assert len(index)==len(meetings)
    seen=set()
    with zipfile.ZipFile(folder/'ems.zip') as z:
        for path in sorted(z.namelist()):
            if path.endswith('.json') and '/ExplainMeetSum/'+split+'/' in path:
                ann=json.loads(z.read(path))
                idx=index[queries(ann['explainable_qmsum'])]
                assert idx not in seen
                seen.add(idx)
                yield from analyze(meetings[idx],ann,Path(path).stem,idx)
    assert set(index.values())-seen==({156} if split=='train' else set())

def verify(folder):
    # Compare block IDs only after the independent implementation has finished.
    result = {split:list(collect(folder,split)) for split in ('test','train')}
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v4'))
    from belege import local, top
    total=0
    for split,rows in result.items():
        meetings = [json.loads(line) for line in (folder/(split+'.jsonl')).read_text().splitlines() if line.strip()]
        index = {(r['mid'],r['qid']):r for r in rows}
        assert len(index)==len(rows)
        seen=0
        for i,m in enumerate(meetings):
            for j,scores in enumerate(local(m['meeting_transcripts'],m['specific_query_list'])):
                if (i,j) not in index:
                    continue
                row=index[i,j]
                for method in ('bm','speaker','near','local'):
                    assert row[method+'_rank']==list(top(scores[method])[:4])
                    seen+=1
                if not row['active']:
                    assert row['local_rank']==row['near_rank']
        assert seen==4*len(rows)
        total+=seen
        assert (len(rows),sum(x['units'] for x in rows))=={'test':(243,1615),'train':(1088,7624)}[split]
        print(split,seen,'rankings match')
        for label,subset in [('overall',rows), ('literal match',[r for r in rows if r['active']]),
                             ('no literal match',[r for r in rows if not r['active']])]:
            print(label,len(subset),'questions, delta in pp',100*mean(r['local']-r['bm'] for r in subset))
    print(total,'top-four rankings checked.')


if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'v4/daten'
    verify(folder)
