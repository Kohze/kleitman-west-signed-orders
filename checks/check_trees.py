"""Independent replay for all four exceptional sizes. Python standard library only."""
import gzip
import json
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
if not __debug__:
    raise SystemExit("Run with assertions enabled.")


@cache
def segment(n,r,m):
    if not m or r==0 or r==n:
        return 0
    # Prefer bit a. If its branch is full, a later vertex has one
    # neighbor in that branch per occurrence of a in its other bits.
    best=0
    for a in (0,1):
        cap=comb(n-1,r-a)
        if m<=cap:
            value=segment(n-1,r-a,m)
        else:
            d=(r-a)*(n-1-r+a)
            value=cap*d//2+(m-cap)*(r if a else n-r)+segment(n-1,r-1+a,m-cap)
        best=max(best,value)
    return best


@cache
def order(n,r):
    # Independent order by comparisons of all pairs of one-based tuples.
    words=list(combinations(range(1,n+1),r))
    ids=set(range(len(words)))
    lower=[set() for _ in words]
    upper=[set() for _ in words]
    for i,x in enumerate(words):
        for j in range(i+1):
            if all(a<=b for a,b in zip(words[j],x)):
                lower[i].add(j)
                upper[j].add(i)
    w=[sum(x)-r*(r+1)//2 for x in words]
    return words,ids,lower,upper,w


def replay(n,r,m,signed,goal,events,*,ties=True):
    assert segment(n,r,m)==signed
    words,ids,lower,upper,w=order(n,r)
    stream=iter(events)
    winners=[]
    nodes=cuts=transfers=0

    def visit(free,selected):
        nonlocal nodes,cuts,transfers
        nodes+=1
        need=m-len(selected)
        omit=len(free)-need
        assert min(need,omit)>=0
        if min(need,omit)==0:
            take=selected|free if need else selected
            assert len(take)==m and all(lower[i]<=take for i in take)
            value=sum(w[i] for i in take)
            assert value<=goal
            if value==goal:
                winners.append({words[i] for i in take})
            return
        banned={i for i in free if len(lower[i]&free)>need}
        forced={i for i in free if len(upper[i]&free)>omit}
        if forced&banned or len(forced)>need or len(banned)>omit:
            return
        if forced or banned:
            visit(free-forced-banned,selected|forced)
            return
        e=next(stream)
        if type(e) is int:
            assert e in free
            visit(free-lower[e],selected|(lower[e]&free))
            visit(free-upper[e],selected)
            return
        d,c,moves=e
        assert type(d) is int and d>0 and type(c) is int
        coeff={i:d*w[i]-c for i in free}
        for i,j,t in moves:
            assert all(type(a) is int for a in (i,j,t))
            assert t>=0 and i in free and j in free and j in lower[i]
            coeff[i]-=t
            coeff[j]+=t
        total=d*sum(w[i] for i in selected)+c*need+sum(max(0,v) for v in coeff.values())
        assert total<d*(goal if ties else goal+1)
        cuts+=1
        transfers+=len(moves)

    visit(ids,set())
    assert list(stream)==[]
    if not ties:
        assert goal>=signed
        return nodes,cuts,transfers
    assert len(winners)==1
    family=winners[0]
    # Check the winner, its score by adjacency, and reversal of shifts.
    def template(x):
        return max(x)<=n-2 or x[:2]==(1,2)
    if r==4:
        assert family=={x for x in words if template(x)}
    else:
        def old(x):
            return max(x)<=10 or x[:2]==(1,2)
        def original(x):
            if m==227:
                return old(tuple(t-1 for t in x[1:]))
            return not old(tuple(14-t for t in reversed(x[1:])))
        assert family=={x for x in words if x[0]==1 and original(x)}
    F=set(map(frozenset,family))
    assert sum(len(x^y)==2 for x,y in combinations(F,2))==goal
    connected=0
    for i,j in combinations(range(1,n+1),2):
        left={x-{i} for x in F if i in x and j not in x}
        right={x-{j} for x in F if j in x and i not in x}
        assert right<=left
        atoms=left-right
        if atoms:
            connected+=1
            todo=[atoms.pop()]
            while todo:
                u=todo.pop()
                new={v for v in atoms if len(u-v)==1}
                todo.extend(new)
                atoms-=new
            assert not atoms
    return dict(n=n,r=r,m=m,signed=signed,maximum=goal,connected=connected,
                nodes=nodes,cuts=cuts,transfers=transfers)


if __name__=='__main__':
    d=Path(__file__).resolve().parents[1]/'evidence'
    cases=[(12,4,227,2711,2712),(13,4,349,4861,4863),
           (13,5,227,2711,2712),(13,5,268,3367,3368)]
    trees=json.loads(gzip.decompress((d/'exceptional_trees.json.gz').read_bytes()))
    assert len(trees)==len(cases)
    report=[replay(*case,tree) for case,tree in zip(cases,trees)]
    print(json.dumps(report,indent=2))
