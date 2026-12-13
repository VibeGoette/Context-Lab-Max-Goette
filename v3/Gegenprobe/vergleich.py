from multi import *
def results():
    development=dialogues('dev')
    final=dialogues('test')
    assert set(d[0] for d in development).isdisjoint(d[0] for d in final)
    model=train(development)
    tests=['all','raw_last','raw_first','last','first','count','cues','pattern','days','learn0','learn4','predict_days']
    table=[];delta=[]
    for budget in (160,96,256):
        observations=list(evaluate(model,final,tests,budget))
        save('test_'+str(budget)+'.csv',observations)
        print(budget);show(observations)
        totals=group(observations)
        for k,r in totals.items():table.append(dict(cap=budget,method=k,**r))
        arr={m:np.array([[v['hit'],v['total'],v['changed_hit'],v['changed'],v['right'],v['dates'],v['complete'],1]
                       for v in observations if v['method']==m],dtype=np.int32) for m in tests}
        rng=np.random.default_rng(20261212)
        compare=[('predict_days','first'),('predict_days','pattern'),('predict_days','learn0'),('predict_days','learn4'),('predict_days','all'),('learn4','learn0'),('learn4','pattern'),('learn0','first'),('predict_days','days'),('first','raw_first')]
        # Paired resampling by complete dialogue. No independent-slot assumption.
        base=arr['first'][:,1::2]
        aligned=np.stack([arr[m][:,::2] for m in tests],axis=1)
        boot=[]
        for _ in range(100):
            idx=rng.integers(len(final),size=(100,len(final)))
            weights=np.stack([np.bincount(i,minlength=len(final)) for i in idx]).astype(float)
            boot.append((weights@aligned.reshape(len(final),-1)).reshape(100,len(tests),4)/(weights@base)[:,None,:])
        samples=np.concatenate(boot)
        for a,b in compare:
            for j,name in enumerate(['alle','geaendert','wochentag','ganzer_dialog']):
                diff=arr[a][:,2*j]-arr[b][:,2*j]
                rates=samples[:,tests.index(a),j]-samples[:,tests.index(b),j]
                l,h=np.quantile(rates,[.025,.975])
                delta.append(dict(budget=budget,a=a,b=b,target=name,point=round(float(diff.sum()/base[:,j].sum()),7),low=round(float(l),7),high=round(float(h),7),wins=int((diff>0).sum()),losses=int((diff<0).sum()),ties=int((diff==0).sum())))
    save('ergebnis.csv',table);save('differenzen.csv',delta)
    (OUT/'wortschatz.json').write_text(json.dumps({'vocabulary':[len(v.vocabulary_) for v in model[1]],'dict_bytes':len(model[2]),'coefficients':model[0].coef_.size,'model_fp64_coeff_bytes':model[0].coef_.nbytes,'zlib':zlib.ZLIB_RUNTIME_VERSION},indent=2))
if __name__=='__main__':results()
