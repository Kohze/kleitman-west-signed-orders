"""Independent order-ideal recursion, dyadic checks, and permutation tests."""
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial
from pathlib import Path
import csv
import json
import random

if not __debug__:
    raise SystemExit("Enable assertions.")
out = Path(__file__).resolve().parents[1] / 'evidence'


def direct(n,r):
    # Split on the first remaining word. This uses all coordinatewise
    # comparisons directly, with no transfer inequality or LP bound.
    X = list(combinations(range(n),r))
    N = len(X)
    U = [sum(1<<j for j,y in enumerate(X) if all(u<=v for u,v in zip(x,y)))
         for x in X]
    rank = [sum(t-i for i,t in enumerate(x)) for x in X]

    @lru_cache(maxsize=60000)
    def visit(M):
        if not M:
            return (0,)
        i = (M&-M).bit_length()-1
        skip = visit(M & ~U[i])
        take = visit(M ^ (1<<i))
        w = rank[i]
        res = [0] + [e+w for e in take]
        for j,value in enumerate(skip):
            if value>res[j]:
                res[j]=value
        return tuple(res)

    result=visit((1<<N)-1)
    visit.cache_clear()
    return result


def compare():
    with (out / 'maxima_through_13.csv').open(newline='',encoding='utf-8') as f:
        csvin=csv.DictReader(f)
        table={(int(x['n']),int(x['r']),int(x['m'])):int(x['edges']) for x in csvin}
    count=0
    for n in range(2,11):
        for r in range(1,n//2+1):
            values=direct(n,r)
            assert len(values)==1+comb(n,r)
            for m,val in enumerate(values):
                assert val==table[n,r,m]
                count+=1
    return count


def integer_tent(x,N):
    total=0
    while N>1:
        x%=N
        total+=min(x,N-x)
        N//=2
    return total


def left_tents():
    N=1<<10
    T=[integer_tent(x,N) for x in range(N+1)]
    count=0
    for x in range(1,N+1):
        for d in range(1,11):
            width=N>>d
            K=((x-1)//width).bit_count()
            for z in range(1,(x-1)%width+2):
                assert T[x-z]+T[z]>=T[x]+2*K*z
                count+=1
    return count


def trim():
    rng=random.Random(30122026)
    stages=trials=terms=0
    for n in range(3,7):
        for r in range(1,n//2+1):
            X=list(combinations(range(n),r))
            N=len(X)
            P=r*(n-r)
            ix={x:i for i,x in enumerate(X)}
            adj=[sum(1<<j for j,y in enumerate(X) if len(set(x)&set(y))==r-1)
                 for x in X]
            assert all(row.bit_count()==P for row in adj)
            E=[0] + [None]*N

            @lru_cache(maxsize=40000)
            def edges(mask):
                return sum((row&mask).bit_count() for i,row in enumerate(adj)
                           if mask>>i & 1)//2

            columns=[[] for i in range(N+1)]
            for p in permutations(range(n)):
                mask=0
                for q,x in enumerate(X,1):
                    mask|=1<<ix[tuple(sorted(p[j] for j in x))]
                    columns[q].append(mask)
            for q in range(1,N+1):
                E[q]=edges((1<<q)-1)
            for _ in range(72):
                F=rng.randrange(1,1<<N)
                t=rng.randint(1,F.bit_count())
                q=t
                A=F
                lost=0
                while q:
                    stepsize=cost=0
                    ok=None
                    a=A.bit_count()
                    e=edges(A)
                    for S in columns[q]:
                        hit=S&A
                        size=hit.bit_count()
                        loss=e-edges(A^hit)
                        stepsize+=size
                        cost+=loss
                        if size and loss*a*q*P<=size*(2*q*P-2*E[q])*e:
                            ok=hit
                    assert stepsize*N==factorial(n)*a*q
                    assert cost*N*P==factorial(n)*(2*q*P-2*E[q])*e
                    assert ok and 1<=ok.bit_count()<=q
                    A^=ok
                    lost+=e-edges(A)
                    q-=ok.bit_count()
                    stages+=1
                    terms+=factorial(n)
                assert lost==edges(F)-edges(A)
                assert A.bit_count()==F.bit_count()-t
                trials+=1
            edges.cache_clear()
    return dict(trials=trials,stages=stages,permutation_terms=terms)


if __name__=='__main__':
    results=dict(left_tents=left_tents(),trim=trim(),independent_maxima=compare())
    print(results)
    (out/'between_audit.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
