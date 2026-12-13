"""Recompute the V5 challenges from upstream files. Only aggregate outputs."""
from collections import Counter
import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'v4'))
from belege import joined, evidence, local, words, top, z
from auswertung import ci

OFFSETS = (0, 32, 64, 96)


def filtered(tokens):
    return Counter(t for t in tokens if len(t) > 1 and t not in ENGLISH_STOP_WORDS)


class Index:
    """Same BM25 weights as V4, with one query contribution per distinct term."""
    def __init__(self, blocks):
        self.blocks = blocks
        self.df = Counter(t for block in blocks for t in block)
        length = np.array([sum(b.values()) for b in blocks])
        self.den = 1.2 * (.25 + .75 * length / max(length.mean(), 1e-9))

    def scores(self, tokens):
        n = len(self.blocks)
        scores = np.zeros(n)
        for t in filtered(tokens):
            if self.df[t]:
                tf = np.array([b[t] for b in self.blocks])
                scores += np.log((n+1)/(self.df[t]+.5))*(tf*2.2)/(tf+self.den)
        return scores


def two_pairs(scores):
    """Max total of two disjoint adjacent pairs; ties favor earlier starts."""
    best = None
    left = 0
    for right in range(2, len(scores)):
        if scores[right-2] > scores[left]:
            left = right-2
        candidate = (scores[left]+scores[right], -left, -right)
        if best is None or candidate > best:
            best = candidate
    _, i, j = best
    return [-i, 1-i, -j, 1-j]


def adjacent(s):
    return (np.r_[0, s[:-1]] + np.r_[s[1:], 0])/2


def grid(tokens, speakers, queries, offset, meeting):
    # Shift the index, keeping the initial fragment instead of dropping words.
    pad = (-offset) % 128
    start = [0] + list(range(offset or 128, len(tokens), 128))
    blocks = [filtered(tokens[k:min(len(tokens), k+128 if k else offset or 128)]) for k in start]
    base = Index(blocks)
    n = len(blocks)
    labels = set(speakers)
    if not offset:
        pairs = Index([a+b for a, b in zip(blocks, blocks[1:])])
        expanded = []
        for k, block in zip(start, blocks):
            extra = filtered(word for name in sorted(set(speakers[k:k+128])) for word in name.split())
            expanded.append(block + extra)
        tagged = Index(expanded)
        rng = np.random.default_rng(41013 + meeting)
        orders = np.stack([rng.permutation(n) for _ in range(50)])
    for question in queries:
        query = words(question['query'])
        q = ' ' + ' '.join(query) + ' '
        match = {name for name in labels if name.strip() and name in q}
        count = np.zeros(n*128)
        if match:
            count[pad:pad+len(tokens)] = [s in match for s in speakers]
        bm = z(base.scores(query))
        speaker = bm + 2*z(count.reshape(n, 128).mean(1))
        neighbor = adjacent(bm)
        pick = {'bm': top(bm)[:4], 'local': top(speaker+neighbor)[:4]}
        if not offset:
            pick.update(speaker=top(speaker)[:4], near=top(bm+neighbor)[:4],
                        pairs=two_pairs(pairs.scores(query)), tagged=top(tagged.scores(query))[:4])
            pick['shuffled'] = [top(speaker + adjacent(bm[o])[np.argsort(o)])[:4] for o in orders]
        yield bool(match), pick


def fraction(intervals, selected):
    chosen = set(selected)
    assert len(chosen) == 4
    return sum(all(i in chosen for i in unit) for unit in intervals)/len(intervals)


def observations(data, split):
    for i, _, meeting, obj, questions, ends, _ in joined(data/(split+'.jsonl'), data/'ems.zip', split):
        turns = meeting['meeting_transcripts']
        queries = meeting['specific_query_list']
        tokens, speakers = [], []
        for turn in turns:
            seq = words(turn['content'])
            tokens.extend(seq)
            speakers.extend([' '+' '.join(words(turn['speaker']))+' ']*len(seq))
        grids = [grid(tokens, speakers, queries, offset, i) for offset in OFFSETS]
        for j, (question, old, *choices) in enumerate(zip(questions, local(turns, queries), *grids, strict=True)):
            ids, _ = evidence(question, ends)
            if not ids:
                continue
            row = dict(i=i, q=j, domain=obj['domain'], match=choices[0][0])
            deltas = []
            for offset, (match, picked) in zip(OFFSETS, choices, strict=True):
                assert match == row['match']
                pad = (-offset) % 128
                spans = [range((a+pad)//128, (b-1+pad)//128+1) for a,b in ids.values()]
                if offset == 0:
                    for m, ranking in old.items():
                        assert np.array_equal(picked[m], top(ranking)[:4]), (i,j,m)
                vals = {}
                for k, pick in picked.items():
                    if k == 'shuffled':
                        vals[k] = np.mean([fraction(spans, p) for p in pick])
                    else:
                        vals[k] = fraction(spans, pick)
                if offset == 0:
                    row.update(vals)
                    if not match:
                        assert vals['near'] == vals['local']
                row['grid'+str(offset)] = vals['local']-vals['bm']
                deltas.append(vals['local']-vals['bm'])
            row['average_grid'] = np.mean(deltas)
            row['any'] = int(row['local'] > 0) - int(row['bm'] > 0)
            row['all'] = int(row['local'] == 1) - int(row['bm'] == 1)
            yield row


def contrast(rows, value, scale=100):
    ids = [r['i'] for r in rows]
    x = np.asarray([value(r) for r in rows], dtype=float)
    r = ci(x, ids)
    out = {k:round(float(r[k]*scale), 6) for k in ['delta','lo','hi','min_drop','max_drop','equal_group']}
    out.update({k:int(r[k]) for k in ['n','groups','win','loss','group_win','group_loss']})
    return out


def describe(rows):
    results = {}
    for method in ('bm','near','speaker','pairs','tagged','shuffled'):
        entry = contrast(rows, lambda r:r['local']-r[method])
        entry.update({k:round(float(np.mean([r[k] for r in rows]))*100,6) for k in ['local',method]})
        results[method] = entry
    for name in ['grid'+str(o) for o in OFFSETS]+['average_grid','any','all']:
        results[name] = contrast(rows, lambda r:r[name])
    subs = {'with speaker':[r for r in rows if r['match']],
            'no speaker':[r for r in rows if not r['match']]}
    for domain in sorted({r['domain'] for r in rows}):
        subs[domain] = [r for r in rows if r['domain']==domain]
        subs['omit '+domain] = [r for r in rows if r['domain']!=domain]
    for name, subset in subs.items():
        results[name] = contrast(subset, lambda r:r['local']-r['bm'])
    results['speaker within named'] = contrast(subs['with speaker'],lambda r:r['local']-r['near'])
    # Additional diagnostic proposed by the independent reconstruction.
    results['no speaker outside Committee'] = contrast(
        [r for r in subs['no speaker'] if r['domain']!='Committee'], lambda r:r['local']-r['bm'])
    return results


def answers(rows, pairs):
    with open(pairs,encoding='utf-8') as f:
        source = list(csv.DictReader(f))
    lookup = {(int(r['i']),int(r['q'])): r for r in source}
    assert len(lookup)==len(source)==244 and len(rows)==243
    for r in rows:
        rec = lookup[r['i'],r['q']]
        assert rec['domain'].startswith(r['domain']) or r['domain'].startswith(rec['domain'])
        r.update(rl=float(rec['d_RL']),cos=float(rec['d_cos']))
    return answer_summary(rows)


def answer_summary(rows):
    out = {}
    for name, subset in [('eligible', rows),('gain',[r for r in rows if r['local'] > r['bm']]),
                         ('loss',[r for r in rows if r['local'] < r['bm']])]:
        out[name] = dict(rl=contrast(subset,lambda r:r['rl'],1),
                         cos=contrast(subset,lambda r:r['cos'],1),
                         both_down=sum(r['rl']<0 and r['cos']<0 for r in subset),
                         both_up=sum(r['rl']>0 and r['cos']>0 for r in subset))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=ROOT/'v4/daten')
    parser.add_argument('--answers',type=Path,help='Local V3 flan_paired.csv (optional)')
    args = parser.parse_args()
    result = {}
    for split,n in [('test',243),('train',1088)]:
        rows = list(observations(args.data,split))
        assert len(rows)==n and len({(r['i'],r['q']) for r in rows})==n
        result[split]=describe(rows)
        if split=='test' and args.answers:
            result['answers'] = answers(rows,args.answers)
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__ == '__main__':
    main()
