"""Audit signed orders, equality cases through dimension 13, and the layer bounds."""
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import json
from exact_slice import Slice, indices

if not __debug__:
    raise SystemExit("Enable assertions.")
out=Path(__file__).resolve().parents[1]/'evidence'


def full(r,b):
    return r*b*comb(r+b,b)//2


@lru_cache(maxsize=None)
def signed(r,b,m):
    if not r*b or not m:
        return 0
    if m==comb(r+b,b):
        return full(r,b)
    u=comb(r+b-1,r-1)
    v=comb(r+b-1,r)
    one=(signed(r-1,b,m) if m<=u else
         full(r-1,b)+r*(m-u)+signed(r,b-1,m-u))
    zero=(signed(r,b-1,m) if m<=v else
          full(r,b-1)+b*(m-v)+signed(r-1,b,m-v))
    return max(one,zero)


def audit_table(filename):
    gaps=[]
    count=0
    with (out/filename).open(encoding='utf-8',newline='') as f:
        for x in csv.DictReader(f):
            n,r,m,e=(int(x[k]) for k in ('n','r','m','edges'))
            v=signed(r,n-r,m)
            assert v<=e
            count+=1
            if v<e:
                gaps.append([n,r,m,v,e])
    assert count==8857 and gaps==[
        [12,4,227,2711,2712],[12,4,268,3367,3368],
        [13,4,349,4861,4863],[13,4,366,5167,5169],
        [13,5,227,2711,2712],[13,5,268,3367,3368],
        [13,5,1019,18387,18388],[13,5,1060,19371,19372]]
    return count,gaps


def exceptional(n,r,m,value):
    graph=Slice(r,n-r)
    solutions=[]
    row=graph.solve(m,collect=solutions)
    assert row['edges']==value and len(solutions)==1
    mask=solutions[0]
    graph.verify(mask,m,value)
    F={graph.words[i] for i in indices(mask)}
    if r==4:
        assert F=={x for x in graph.words if x[-1]<n-2 or x[:2]==(0,1)}
    else:
        assert (n,r)==(13,5)
        base={x for x in combinations(range(12),4) if x[-1]<10 or x[:2]==(0,1)}
        if m==268: # complement within the smaller slice, then reverse labels
            base={tuple(11-i for i in reversed(x)) for x in combinations(range(12),4) if x not in base}
        assert F=={(0,)+tuple(i+1 for i in x) for x in base}
    sizes={}
    for i,j in combinations(range(n),2):
        atoms={frozenset(x)-{i} for x in F if i in x and j not in x
               and tuple(sorted((set(x)-{i})|{j})) not in F}
        assert not any(j in x and i not in x and
                  tuple(sorted((set(x)-{j})|{i})) not in F for x in F)
        if atoms:
            sizes[len(atoms)]=sizes.get(len(atoms),0)+1
            seen={next(iter(atoms))}
            while seen!=atoms:
                more={u for u in atoms-seen if any(len(u^v)==2 for v in seen)}
                assert more
                seen.update(more)
    return dict(n=n,r=r,m=m,edges=value,search_nodes=graph.nodes,transfers=graph.transfers,
                shifted_solutions=len(solutions),nonempty=sum(sizes.values()),orbit_graph_sizes=sizes)


def graph_rows(B,limit):
    # Independent row count from degrees of a graph grown edge by edge.
    edges=combinations(range(B+1),2)
    degree=[0]*(B+1)
    L=[0]
    for i,j in edges:
        if len(L)>limit:break
        L.append(L[-1]+degree[i]+degree[j])
        degree[i]+=1
        degree[j]+=1
    return L


def short_signed():
    # Treat small b directly. For 13..122 reduce to the first split
    # whose smaller capacity is no larger than s, with both counts >=3.
    direct=boxes=degree=recursion=0
    for b in range(8,123):
        L=graph_rows(b,3*b-3)
        if b<=12:
            for s in ([2*b+1] if b<10 else range(1,3*b-2)):
                assert signed(b-1,b-1,s)==L[s]
                direct+=1
            continue
        assert 4*(3*b-3)<(b+1)*(b-2)
        for a in range(3,b):
            if comb(2*a-1,a-1)>3*b-3:break
            for c in range(a,b):
                smallest=comb(a+c-1,a-1)
                if smallest>3*b-3:break
                for s in range(max(b+1,smallest),min(3*b-3,comb(a+c,a))+1):
                    boxes+=1
                    if a*c*s<=2*L[s]:
                        degree+=1
                    else:
                        assert signed(a,c,s)<=L[s]
                        recursion+=1
    assert degree+recursion==boxes
    return dict(direct=direct,boxes=boxes,degree=degree,recursion=recursion)


def layer_test():
    zero=one=two=0
    for b in list(range(8,101))+[127,199,251,503,1009,1601]:
        upto=3*b-3
        f=graph_rows(b,upto)
        h=graph_rows(b+1,upto)
        for s in range(1,upto+1):
            gap=max(0,b-7-4*(s-2*b-1)) if s>=2*b+1 else 0
            optimum=f[s]+gap
            for y in range(s//2+1):
                x=s-y
                assert f[x]+f[y]+y<=f[s]
                zero+=1
            if s<=2*b:
                assert h[s]-(b-1)<f[s]
            else:
                q=s-2*b-1
                assert f[s]==b*b+8+q*(q-1)//2+6*q
                assert h[s]-2*(b-1)<f[s]
                two+=1
                for y in range((s-1)//2+1):
                    x=s-1-y
                    value=f[x]+f[y]+y+min(x,b)+min(y,b)-(b-1)
                    assert value<=optimum
                    assert (value==optimum)==((y==b or (q==2 and y==b+1)) and b-7>=4*q)
                    one+=1
                assert h[s]-2*(b-1)==f[s]-6-2*q
        if b<=12:
            assert signed(b,b,comb(2*b-2,b)+2*b+1)==full(b,b-2)+(b-1)*(2*b+1)+f[2*b+1]
    return dict(zero=zero,one=one,two=two)


if __name__=='__main__':
    nrows,gaps=audit_table('maxima_through_13.csv')
    cases=[exceptional(n,r,m,v) for n,r,m,_,v in gaps if 2*m<=comb(n,r)]
    result=dict(rows=nrows,gaps=gaps,exceptional=cases,short_signed=short_signed(),layers=layer_test())
    print(result)
    (out/'signed_audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
