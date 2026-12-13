from bewerten import *
from collections import Counter
def run():
 a=get();s=rouge_scorer.RougeScorer(['rougeL'],use_stemmer=True)
 questions={(i,j):(r['query'],r['answer']) for i,z in enumerate(a) for j,r in enumerate(z['specific_query_list'])}
 vec=embeds([x.strip() for pair in questions.values() for x in pair]);out=[]
 for (i,j),(q,g) in questions.items():
  out.append(dict(i=i,q=j,rougeL=100*s.score(g,q)['rougeL'].fmeasure,cosine=float(vec[g.strip()]@vec[q.strip()])))
 write(O/'frage_als_antwort.csv',out)
def report(m):
 rows=list(csv.DictReader(open(O/(m+'.csv'))))
 key=lambda r:(int(r['i']),int(r['q']))
 echoes={key(r):r for r in csv.DictReader(open(O/'frage_als_antwort.csv'))}
 p={key(r):{} for r in rows}
 for r in rows:p[key(r)][r['method']]=r
 x=responses(m)
 if m=='clean':x.update(responses('flan'))
 area=list(p)
 for method in ['bm','local']:
  for metric in ['rougeL','cosine']:
   copy=np.array([float(echoes[k][metric]) for k in area])
   result=np.array([float(p[k][method][metric]) for k in area])
   print(method,metric,'echo mean, higher count',round(copy.mean(),4),sum(copy>result))
  answers=[x[p[k][method]['digest']]['text'] for k in area]
  print(method,'no answer',sum(unknown(t) for t in answers),'contains marker',sum(bool(re.search(r'\b(?:vocalsound|nonvocalsound|disfmarker)\b|br>',t,re.I)) for t in answers))
 print('same outputs',sum(x[k['bm']['digest']]['text']==x[k['local']['digest']]['text'] for k in p.values()))
 if m=='clean':
  k=sorted(p)
  raw={(key(r),r['method']):r for r in csv.DictReader(open(O/'flan.csv'))}
  meeting,ind,cnt=np.unique([z[0] for z in k],return_inverse=True,return_counts=True)
  ids=np.random.default_rng(20261215).integers(len(cnt),size=(10000,len(cnt)))
  def stats(x):
   t=(np.eye(len(cnt))[ind].T@x)
   print(round(x.mean(),5),np.quantile(t[ids].sum(1)/cnt[ids].sum(1),[.025,.975]))
  for metric in ['rougeL','cosine']:
   d=[]
   for b in ['bm','local']:
    z=np.array([float(p[q][b][metric])-float(raw[q,b][metric]) for q in k]);d.append(z)
    print(metric,b,'effect of cleaning');stats(z)
   print('interaction');stats(d[1]-d[0])
if __name__=='__main__':
 if sys.argv[1]=='frage':run()
 else:report(sys.argv[1])
