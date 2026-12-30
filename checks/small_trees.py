"""Compact evidence that no smaller dimension fails. Default verification needs only Python."""
from math import comb
from pathlib import Path
import gzip
import json
import sys
from check_trees import replay,segment

root=Path(__file__).resolve().parents[1]/'evidence'
def tasks():
    for n in range(2,12):
        for r in range(1,n//2+1):
            yield n,r,range(1,comb(n,r)//2+1)


def generate(path):
    from exact_slice import Slice
    with gzip.open(path,'wt',encoding='ascii',compresslevel=6) as f:
        for n,r,sizes in tasks():
            g=Slice(r,n-r)
            for m in sizes:
                tree=[]
                entry=g.solve(m,proof=tree)
                assert entry["edges"]==segment(n,r,m)
                f.write(json.dumps(tree,separators=(',',':'))+'\n')
            print(n,r,g.nodes,flush=True)


def check(path):
    cases=nodes=cuts=transfers=0
    with gzip.open(path,'rt',encoding='ascii') as f:
        for n,r,sizes in tasks():
            for m in sizes:
                target=segment(n,r,m)
                a,b,c=replay(n,r,m,target,target,json.loads(next(f)),ties=False)
                cases+=1
                nodes+=a
                cuts+=b
                transfers+=c
            print(n,r,cases,nodes,cuts,transfers,flush=True)
        assert f.read()==''
    return dict(cases=cases,nodes=nodes,cuts=cuts,transfers=transfers)


if __name__=='__main__':
    dest=root/'through_11.jsonl.gz'
    if sys.argv[1:]==['--generate']:
        generate(dest)
    else:
        assert len(sys.argv)==1
    print(json.dumps(check(dest)))
