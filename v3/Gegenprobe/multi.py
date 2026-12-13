"""Turn selection in a 160-byte stream. Evaluation is separate from the reader."""
from pathlib import Path
import zlib, struct, re, hashlib, csv, json, os, sys
for x in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[x]='1'
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack,csr_matrix
from collections import Counter
ROOT=Path(__file__).parent
OUT=ROOT/'ergebnisse'
DATA=Path(os.environ.get('MWDIR',ROOT/'daten'))
DAYS='monday tuesday wednesday thursday friday saturday sunday'.split()
SLOTS=('restaurant-bookday','hotel-bookday','train-day')
B=160
def dialogues(split):
    records=[]
    for f in sorted((DATA/split).glob('dialogues_*.json')):
        obj=json.loads(f.read_text(encoding='utf-8'))
        assert obj['blob']==json.loads((ROOT/'quellen.json').read_text())[split+'/'+f.name]
        for name,turns in obj['dialogs']:
            prev=''; rec=[]
            for j,who,text,state in turns:
                if who=='USER':rec.append((j,text,prev,state))
                prev=text
            records.append((name,rec))
    assert len(records)==len(set(name for name,ts in records))==1000
    return records
def split_dev(ds):
    order=sorted(ds,key=lambda r:hashlib.sha256(r[0].encode()).digest())
    return order[:800],order[800:]
def norm(v):return {str(x).casefold().strip() for x in v if x}
def targets(ts):
    # First turn of the final contiguous run of a value. Reference only.
    gold=[]
    for k,v in sorted(ts[-1][3].items()):
        v=norm(v)
        if not v:continue
        pos=len(ts)-1
        while pos>0 and norm(ts[pos-1][3].get(k,[]))&v:pos-=1
        changed=any(norm(t[3].get(k,[])) and not (v&norm(t[3][k])) for t in ts[:pos])
        literal=any(re.search(r'(?<!\w)'+re.escape(word)+r'(?!\w)',ts[pos][1].casefold()) for word in v)
        gold.append((k,v,pos,changed,literal))
    return gold
def inputs(ts):
    return [(i,t[0],t[1],t[2]) for i,t in enumerate(ts)]
def fit_data(ds):
    samples=[];ys=[]
    for _,ts in ds:
        y=np.zeros((len(ts),2))
        for _,_,i,change,_ in targets(ts):
            y[i,0]+=1;y[i,1]+=int(change)
        samples.extend(inputs(ts));ys.extend(y)
    return samples,np.array(ys)
def vectorize(s,vs,fit):
    earlier=[row[3] for row in s];current=[row[2] for row in s]
    dense=csr_matrix([[float(i==0),min(i,10)*.1,len(t.encode())*.01,float('?' in t),
                       float(any(c.isdigit() for c in t)),float(bool(re.search(r'\b(instead|rather|another|change|actually|different|how about|try)\b',t.lower())))] for i,j,t,p in s])
    blocks=[(v.fit_transform(a) if fit else v.transform(a)) for a,v in zip([current,earlier],vs)]
    return hstack(blocks+[dense]).tocsr()
def train(ds):
    samples,y=fit_data(ds)
    vs=[TfidfVectorizer(ngram_range=(1,2),min_df=3,sublinear_tf=True) for _ in range(2)]
    model=Ridge(alpha=1.2,solver='lsqr',tol=1e-6).fit(vectorize(samples,vs,True),y)
    dictionary='\n'.join(x[2] for x in samples).encode()[-32768:]
    return model,vs,dictionary
def packet(tid,text,dictionary):
    raw=text.encode()
    if dictionary:
        obj=zlib.compressobj(6,zlib.DEFLATED,-15,zdict=dictionary)
        comp=obj.compress(raw)+obj.flush()
    else:comp=raw
    use=len(comp)<len(raw); body=comp if use else raw
    assert 0<=tid<=255 and len(body)<32768
    return struct.pack('>BH',tid,len(body)+(int(use)<<15))+body
def unpack(buf,dictionary):
    out=[]
    while buf:
        tid,header=struct.unpack('>BH',buf[:3]);size=header & 32767
        data=buf[3:3+size];buf=buf[3+size:]
        if header>>15:
            r=zlib.decompressobj(-15,zdict=dictionary)
            data=r.decompress(data)+r.flush()
            assert r.eof
        out.append((tid,data.decode()))
    return out
def choose(records,weights,how,cap):
    # Incremental candidates, previously evicted turns cannot return.
    # No persistent score array is assumed within the archive. Marks are accounted
    # for by one byte per entry for weighted strategies (see encode_stream).
    retained=[]
    for i,rec in enumerate(records):
        if len(rec)>cap:continue
        if how=='first':
            if sum(len(records[k]) for k in retained)+len(rec)<=cap:retained.append(i)
            continue
        options=retained+[i]
        if how=='last':
            while sum(len(records[k]) for k in options)>cap:options.pop(0)
            retained=options
            continue
        if sum(len(records[k]) for k in options)<=cap:retained=options;continue
        # Exact knapsack for the current buffer, at most 160 distinct costs.
        states={0:(0,())}
        for j in options:
            for n,(s,p) in list(states.items()):
                cost=n+len(records[j])
                if cost>cap:continue
                cand=(s+int(weights[j]),p+(j,))
                if cand>states.get(cost,(-1,())):states[cost]=cand
        retained=list(max(states.values())[1])
    return retained
def encode_stream(plain,cache,weights,how,dct,cap):
    weighted=how not in ('first','last')
    records=[(bytes([int(w)]) if weighted else b'')+p for p,w in zip(cache,weights)]
    idx=choose(records,weights,how,cap)
    buffer=b''.join(records[i] for i in idx)
    assert len(buffer)<=cap
    # Parse stored byte stream without consulting row contents.
    raw=bytearray();pos=0
    while pos<len(buffer):
        pos+=int(weighted)
        n=3+(struct.unpack('>H',buffer[pos+1:pos+3])[0]&32767)
        raw.extend(buffer[pos:pos+n]);pos+=n
    decoded=unpack(raw,dct)
    assert decoded==[(plain[i][1],plain[i][2]) for i in idx]
    return set(idx),decoded,len(buffer)
def reader(decoded,slot):
    # A deliberately simple downstream question. No state labels or system turns.
    cue={'hotel-bookday':'hotel|room|guest ?house|night|stay',
         'train-day':'train|depart|leav\\w*|station|rail|arriv\\w*',
         'restaurant-bookday':'restaurant|dinn\\w*|eat\\w*|table|lunch|food|dine'}[slot]
    options=[]
    for tid,t in decoded:
        for match in re.finditer(r'\b('+'|'.join(DAYS)+r')s?\b',t.lower()):
            options.append((int(bool(re.search(r'\b('+cue+r')\b',t.lower()))),tid,match.start(),match[1]))
    return max(options)[-1] if options else ''
def evaluate(trained,ds,strategies,budget=160):
    model,vs,dct=trained
    xx=[a for _,ts in ds for a in inputs(ts)]
    pred=model.predict(vectorize(xx,vs,False));offset=0
    for name,ts in ds:
        plain=inputs(ts)
        scores=pred[offset:offset+len(ts)];offset+=len(ts)
        compressed=[packet(j,text,dct) for i,j,text,p in plain]
        raw=[packet(j,text,None) for i,j,text,p in plain]
        refs=targets(ts)
        for label in strategies:
            how=label.removeprefix('raw_')
            entries=raw if label.startswith('raw_') else compressed
            if how=='all':
                kept=set(range(len(ts)));decoded=[(j,t) for i,j,t,p in plain];used=sum(map(len,entries))
            else:
                if how.startswith('learn'):
                    lam=float(how[5:])
                    weights=np.clip(np.rint(50*(scores[:,0]+lam*scores[:,1])),1,255).astype(int)
                elif how in ('predict_days','pattern','days'):
                    tokens=[t.lower() for _,_,t,p in plain]
                    day=np.array([int(bool(re.search(r'\b('+'|'.join(DAYS)+r')s?\b',t))) for t in tokens])
                    if how=='predict_days':
                        utility=scores[:,0]+4*scores[:,1]+2*day
                    else:
                        change=np.array([int(bool(re.search(r'\b(instead|rather|another|change|actually|different|how about|try|what about|other|then|alternativ\w*)\b',t))) for t in tokens])
                        repeat=np.array([int(bool(re.search(r'\b(another|instead|different|other|alternativ\w*)\b',p.lower()))) for i,j,t,p in plain])
                        utility=0.25+2*day+2.5*change+repeat+np.array([.5*int(bool(re.search(r'\d',t))) for t in tokens])
                        utility[0]+=2
                        if how=='days':utility=.2+day*4
                    weights=np.clip(np.rint(30*utility),1,255).astype(int)
                elif how=='cues':
                    weights=[min(255,1+(i==0)*3+3*int(any(c.isdigit() for c in t))+4*int(bool(re.search(r'\b('+'|'.join(DAYS)+r'|instead|different|change|actually|try|rather)\b',t.lower())))) for i,j,t,p in plain]
                else: weights=[1]*len(plain)
                kept,decoded,used=encode_stream(plain,entries,weights,how,dct,budget)
            def hits(f):return sum(i in kept for k,v,i,c,l in refs if f(c,l))
            date=[(k,v) for k,v,i,c,l in refs if k in SLOTS and v&set(DAYS)]
            qa=[(reader(decoded,k),v) for k,v in date]
            yield dict(id=name,method=label,budget=budget,bytes=used,turns=len(ts),kept=len(kept),positions=' '.join(str(ts[i][0]) for i in sorted(kept)),
                       total=len(refs),hit=hits(lambda c,l:True),changed=sum(int(c) for _,_,_,c,_ in refs),changed_hit=hits(lambda c,l:c),
                       literal=sum(int(l) for *_,l in refs),literal_hit=hits(lambda c,l:l),complete=int(bool(refs) and all(i in kept for k,v,i,c,l in refs)),
                       dates=len(qa),right=sum(y in s for y,s in qa),wrong=sum(bool(y) and y not in s for y,s in qa),silent=sum(not y for y,s in qa))
def group(rows):
    a={}
    for r in rows:
        counts=a.setdefault(r['method'],Counter())
        counts['dialogs']+=1
        counts.update({k:v for k,v in r.items() if isinstance(v,int) and k!='budget'})
    return a
def show(rows):
    for k,r in group(rows).items():
        print(k,'%.2f %.2f %.2f'%(100*r['hit']/r['total'],100*r['changed_hit']/r['changed'],100*r['literal_hit']/r['literal']), r['complete'],r['right'],r['wrong'],r['silent'],r['total'],r['changed'])
def save(name,rows):
    with open(OUT/name,'w',encoding='utf8',newline='') as h:
        f=csv.DictWriter(h,fieldnames=rows[0]);f.writeheader();f.writerows(rows)
if __name__=='__main__':
    a,b=split_dev(dialogues('dev'))
    tests=['all','raw_last','raw_first','last','first','count','cues','learn0','learn1','learn2','learn4','learn8','learn16','predict_days','pattern','days']
    vals=list(evaluate(train(a),b,tests));save('auswahl.csv',vals);show(vals)
