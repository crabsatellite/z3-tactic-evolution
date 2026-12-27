"""Repeat sensitivity of archived paired solver records. Python 3.10+, standard library.
Run python repeat_audit.py at the repository root, or give a path to the data folder.
The frozen manifest names data files relative to data/. No solver is invoked.
"""
import json, sys, statistics as st, itertools, hashlib
from collections import Counter
from pathlib import Path
from math import sqrt

def key(path):
    return path.replace("\\", "/").split("non-incremental/")[1]

def table(entries):
    out={}
    for row in entries["instances"]:
        filename=key(row["file"])
        assert filename not in out
        out[filename]=(row["status"], row["time_ms"])
    assert len(out)==entries["meta"]["total"]
    assert sum(v[0] in ("sat","unsat") for v in out.values())==entries["meta"]["solved"]
    return out

def interval(blocks,n):
    a=100*st.mean(blocks)/n
    b=100*st.stdev(blocks)/sqrt(len(blocks))/n*{3:4.302652729696142,5:2.7764451051977987}[len(blocks)]
    return [round(x,5) for x in (a,a-b,a+b)]

def stress(rows,base):
    """A switch replaces BOTH results of an instance by the same other block."""
    d=sum(a[base] for a in rows)
    losses=Counter(a[base]-min(a) for a in rows)
    k=None
    if d<=0:k=0
    elif d<=2*losses[2]:k=(d+1)//2
    elif d<=2*losses[2]+losses[1]:k=d-losses[2]
    return [d,losses[2],losses[1],k]

def contrast(a,b,keys,cap):
    n=len(keys)
    def ok(v):
        return int(v[0] in ("sat","unsat") and (not cap or v[1]<=cap))
    def outcomes(l):
        return [[ok(block[k]) for block in l] for k in sorted(keys)]
    A,B=map(outcomes,(a,b))
    rows=[tuple(x-y for x,y in zip(lp,rp)) for lp,rp in zip(A,B)]
    m=len(a)
    gains=[sum(row) for row in zip(*rows)]
    budgets=[stress(rows,r) for r in range(m)]
    same=[sum(min(x) for x in rows),sum(max(x) for x in rows)]
    unpaired=[sum(min(x)-max(y) for x,y in zip(A,B)),sum(max(x)-min(y) for x,y in zip(A,B))]
    assert unpaired[0]<=same[0]<=min(gains)<=max(gains)<=same[1]<=unpaired[1]
    for g,c2,c1,k in budgets:
        assert g-c1-2*c2==same[0]
        if k is None:assert same[0]>0
        else:
            def remaining(v):
                return g-2*min(v,c2)-min(max(v-c2,0),c1)
            assert remaining(k)<=0 and (not k or remaining(k-1)>0)
    win=sum(min(row)>0 for row in rows)
    loss=sum(max(row)<0 for row in rows)
    return dict(n=n,pairs=[list(map(sum,zip(*l))) for l in (A,B)],gains=gains,
        points=interval(gains,n),paired=same,unpaired=unpaired,win=win,loss=loss,
        neutral=sum(min(r)==max(r)==0 for r in rows),vary=sum(min(r)<max(r)for r in rows),
        budgets=budgets,blocks=m,positive=sum(sum(r)>0 for r in rows),negative=sum(sum(r)<0 for r in rows))

def check_budget():
    n=0
    for rows in itertools.product(list(itertools.product((-1,0,1),repeat=2)),repeat=4):
        for r in range(2):
            best=[min(sum(row[j] for row,j in zip(rows,choice))
                      for choice in itertools.product(range(2),repeat=4) if sum(j!=r for j in choice)<=k)
                  for k in range(5)]
            expected=next((k for k,v in enumerate(best) if v<=0),None)
            assert expected==stress(rows,r)[3]
            n+=1
    return n

def run(data):
    frozen=json.loads(Path(__file__).with_name("inputs.json").read_bytes())
    def load(rel):
        raw=(data/rel).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==frozen[rel],rel
        return json.loads(raw)
    first=load("benchmarks/QF_NIA/split.json")
    last=load("benchmarks/QF_NIA/split_three_tier.json")
    inner,val,test=[set(map(key,last[r+"_files"]))for r in ["train_inner","validation_locked","test"]]
    assert inner|val==set(map(key,first["train_files"]))and test==set(map(key,first["test_files"]))
    assert len(inner)+len(val)+len(test)==len(inner|val|test)==2000
    original=inner|val|test
    counts={"inner":len(inner),"validation":len(val),"test":len(test)}
    allsets={}; labels={}; results={}; indicators={}
    for name in ("Test","Validation","AProVE","Dartagnan","MathProblems"):
        m=5 if name in ("Test","Validation") else 3
        methods=["Z3","PP-base","PP-ext","Opt-NIA"]
        groups={}
        for method in methods:
            groups[method]=[]
            for j in range(1,m+1):
                x=load(f"results/QF_NIA/multirun/evidence/{name}_block{j:02d}_{method}.json")
                block=table(x)
                groups[method].append(block)
                for path,(v,t) in block.items():
                    if v in ("sat","unsat"):
                        assert labels.setdefault(path,v)==v
        K=set(groups["Z3"][0])
        assert all(K==set(block) for blocks in groups.values()for block in blocks)
        if name=="Test":assert K==test
        if name=="Validation":assert K==val
        allsets[name]=K
        dupe=[len(K&v) for v in (inner,val,test)]
        clean=K if name in ("Test","Validation") else K-original
        assert clean
        report=dict(original=len(K),intersection=dupe,n=len(clean))
        if len(K)>len(clean):
            report['unfiltered']=contrast(groups["Opt-NIA"],groups["Z3"],K,None)
        for base in methods[:3]:
            for cap in (None,10000):
                report[base+('' if cap is None else '_10s')]=contrast(groups["Opt-NIA"],groups[base],clean,cap)
        results[name]=report
    return dict(split=counts,rows=results,enumerations=check_budget(),input_files=len(frozen),
        intersections={u+" / "+v:len(allsets[u]&allsets[v])for u,v in itertools.combinations(allsets,2)})

if __name__=="__main__":
    results=run(Path(sys.argv[1]) if len(sys.argv)>1 else Path("data"))
    print(json.dumps(results,sort_keys=True,indent=2))
