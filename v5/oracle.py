"""Fixed-budget oracle for evidence coverage. Local prompts and outputs only."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ANS = ROOT/'v3/antworttest'
sys.path[:0] = [str(ANS), str(ROOT/'v4')]


def best_four(n, spans, original):
    """State is blocks used and trailing run length. Score each CES at its end."""
    finish = defaultdict(list)
    for start, stop in spans:
        assert 0 <= start <= stop < n
        finish[stop].append(stop - start + 1)
    # Maximize (complete sentences, retained blocks, negated selected indices).
    states = {(0,0):(0,0,())}
    for b in range(n):
        new = {}
        for (used, run), (score, keep, path) in states.items():
            for take in (0,1):
                size = used+take
                if size > 4 or size+n-b-1 < 4:
                    continue
                streak = (run+1)*take
                reward = sum(length <= streak for length in finish[b])
                val = (score+reward, keep+int(take and b in original),
                       path+(-b,) if take else path)
                key = size, streak
                if key not in new or val > new[key]:
                    new[key] = val
        states = new
    score, _, path = max(states.values())
    return [-b for b in path], score


def save(path, records):
    with path.open('x',encoding='utf-8') as f:
        for record in records:
            print(json.dumps(record,ensure_ascii=False),file=f)


def read(path):
    with path.open(encoding='utf-8') as f:
        return [json.loads(s) for s in f]


def prepare(data, out):
    from belege import joined, evidence, local, top
    from quelle import blocks, digest
    out.mkdir(exist_ok=True,parents=True)
    records, prompts = [], {}
    for i,_,orig,_,qs,ends,nt in joined(data/'test.jsonl',data/'ems.zip'):
        seg,n = blocks(orig)
        assert n==nt
        for j,(q,f) in enumerate(zip(qs,local(orig['meeting_transcripts'],orig['specific_query_list']),strict=True)):
            ids,_ = evidence(q,ends)
            if not ids:
                continue
            spans=[(a//128,(b-1)//128) for a,b in ids.values()]
            base=sorted(map(int,top(f['local'])[:4]))
            optimum,count = best_four(len(seg),spans,base)
            rec=dict(i=i,q=j,n=len(ids))
            for name,win in [('local',base),('oracle',optimum)]:
                raw='\n[...]\n'.join('\n'.join(who+': '+t for _,_,who,t in seg[k]) for k in win)
                v=dict(q=q['query'],passage=raw)
                h=digest(v)
                prompts[h]=v
                rec[name]=h
                rec[name+'_full']=sum(all(k in win for k in range(a,b+1)) for a,b in spans)
                rec[name+'_words']=sum(c for k in win for _,c,_,_ in seg[k])
            assert rec['local_full']<=count==rec['oracle_full']
            assert (base==optimum)==(rec['local_full']==count)
            records.append(rec)
    assert len(records)==243
    save(out/'design.jsonl',records)
    save(out/'prompts.jsonl',[dict(sha=h,**v) for h,v in prompts.items()])
    print('Eligible',len(records),'unique prompts',len(prompts),'changed',sum(r['local']!=r['oracle'] for r in records))


def cached(cache, out):
    result={}
    for path in [*sorted(cache.glob('flan_*.jsonl')),*sorted(out.glob('generated_*.jsonl'))]:
        for rec in read(path):
            h=rec['sha']
            if h in result:
                assert result[h]['text']==rec['text']
            result[h]=rec
    return result


def generate(args):
    from flan import model, digest, D
    for line in (ANS/'quellen.sha256').read_text().splitlines():
        sha,name=line.split('  ')
        if name.startswith(('t5tok','encoder_model','decoder_model')):
            with open(D/name,'rb') as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    prompts=read(args.out/'prompts.jsonl')[args.shard::args.shards]
    # Read the completed V3 cache and this shard only, never partial writes of other workers.
    prior={r['sha'] for p in args.cache.glob('flan_*.jsonl') for r in read(p)}
    path=args.out/f'generated_{args.shard}.jsonl'
    if path.exists():
        prior.update(r['sha'] for r in read(path))
    run=model(args.threads)
    with path.open('a',encoding='utf-8') as file:
        for v in prompts:
            h=digest(v)
            assert v['sha']==h
            if h in prior:
                continue
            s,n,m=run(v)
            print(json.dumps(dict(sha=h,text=s,n=n,m=m)),file=file,flush=True)


def evaluate(args):
    from bewerten import embeds, unknown, rouge_scorer
    from audit import contrast
    from quelle import D
    for line in (ANS/'quellen.sha256').read_text().splitlines():
        sha,name=line.split('  ')
        if name in ('tokenizer.json','minilm.onnx'):
            with open(D/name,'rb') as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    records=read(args.out/'design.jsonl')
    source=read(args.data/'test.jsonl')
    generated=cached(args.cache,args.out)
    ref=lambda r:source[r['i']]['specific_query_list'][r['q']]['answer'].strip()
    first='bm' if 'bm' in records[0] else 'local'
    alt='local' if first=='bm' else ('short' if 'short' in records[0] else 'oracle')
    labels=[first,alt]
    texts={ref(r) for r in records} | {generated[r[k]]['text'] for r in records for k in labels}
    emb=embeds(texts)
    rouge=rouge_scorer.RougeScorer(['rougeL'],use_stemmer=True)
    for r in records:
        g=ref(r)
        for k in labels:
            s=generated[r[k]]['text']
            r[k+'_rl']=0 if unknown(s) else 100*rouge.score(g,s)['rougeL'].fmeasure
            r[k+'_cos']=0 if unknown(s) else float(emb[g]@emb[s])
            r[k+'_coverage']=r[k+'_full']/r['n']
            r[k+'_empty']=int(unknown(s))
            r[k+'_complete']=int(r[k+'_full']==r['n'])
    changed=[r for r in records if r[alt]!=r[first]]
    result={'changed':len(changed),'n':len(records)}
    for metric in ['rl','cos','coverage','empty','complete','words']:
        d=lambda r:r[alt+'_'+metric]-r[first+'_'+metric]
        result[metric]=contrast(records,d,1)
        for k in labels:
            result[metric][k]=sum(r[k+'_'+metric] for r in records)/len(records)
    for name,pred in [('down',lambda x:x<0),('up',lambda x:x>0)]:
        result[name]=sum(all(pred(r[alt+'_'+k]-r[first+'_'+k]) for k in ('rl','cos')) for r in changed)
    if first=='bm':
        from audit import answer_summary
        joined_rows=[dict(i=r['i'], bm=r['bm_coverage'], local=r['local_coverage'],
                          rl=r['local_rl']-r['bm_rl'], cos=r['local_cos']-r['bm_cos']) for r in records]
        result['by_change']=answer_summary(joined_rows)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['prepare','generate','score'])
    p.add_argument('--out',type=Path,default=ROOT/'v5/local')
    p.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    p.add_argument('--cache',type=Path,default=ANS/'resultate')
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--shard',type=int,default=0)
    args=p.parse_args()
    assert 0<=args.shard<args.shards
    if args.stage=='prepare':
        prepare(args.data,args.out)
    elif args.stage=='generate':
        generate(args)
    else:
        evaluate(args)
