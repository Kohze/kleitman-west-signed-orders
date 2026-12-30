"""Independent replay for the middle-slice table.
Reads local certificates for dimensions 12 and 13 as well as shipped streams.
No original solver or original verifier is imported. The order ideals are
constructed transitively from individual moves. Lower bounds exhaust signed
orders in a fixed priority (relabeling covers the others). Ties are retained
in a separate strict pass at every exception. Uses only Python's stdlib.
"""
from pathlib import Path
import csv,gzip,zipfile,sys,json,hashlib,io
A=Path(__file__).parent
def read(name):
    return archive.read('Through-13-Certificates/evidence/'+name)
from itertools import combinations
from math import comb
from collections import Counter
if not __debug__:raise SystemExit('Enable assertions')
folder=A/'baseline' 
table=list(csv.reader((folder/'maxima_through_13.csv').open()))[1:]
values={(int(n),int(r),int(m)):int(v) for n,r,m,v in table}
assert len(values)==len(table)==8857
def bits(b):
    while b:
        x=b&-b
        yield x.bit_length()-1
        b-=x

def structure(n,r):
    vertices=[sum(1<<j for j in c) for c in combinations(range(n),r)]
    index={x:i for i,x in enumerate(vertices)}
    N=len(vertices)
    lower=[1<<i for i in range(N)]
    upper=lower[:]
    neighbors=[0]*N
    weights=[]
    for i,x in enumerate(vertices):
        w=0
        for a in bits(x):
            for b in bits(((1<<a)-1)&~x):
                j=index[x^(1<<a)^(1<<b)]
                assert j<i
                w+=1
                lower[i]|=lower[j]
                neighbors[i]|=1<<j
                neighbors[j]|=1<<i
        weights.append(w)
    for i,mask in enumerate(lower):
        for j in bits(mask):upper[j]|=1<<i
    return vertices,neighbors,lower,upper,weights

def signed(vertices,nb,n):
    # XOR sets the preferred membership pattern. The highest bit has priority.
    best=[0]*(len(vertices)+1)
    for mask in range(1<<n):
        seen=score=0
        for m,i in enumerate(sorted(range(len(vertices)),key=lambda i: vertices[i]^mask),1):
            score+=(seen&nb[i]).bit_count()
            seen|=1<<i
            if score>best[m]:best[m]=score
    return best

def prove(st,m,bound,events,stats,strict=False):
    vs,nb,down,up,wt=st
    N=len(vs)
    stream=iter(events)
    ties=[]
    stack=[(0,(1<<N)-1,0)]
    while stack:
        chosen,free,value=stack.pop()
        stats['nodes']+=1
        assert not chosen&free
        k=m-chosen.bit_count()
        omit=free.bit_count()-k
        assert min(k,omit)>=0
        if not k or not omit:
            done=chosen|(free if k else 0)
            assert all(down[i]&done==down[i] for i in bits(done))
            e=sum((nb[i]&done).bit_count() for i in bits(done))//2
            assert e==sum(wt[i] for i in bits(done))<=bound
            if strict and e==bound:ties.append(done)
            continue
        put=drop=0
        for i in bits(free):
            if (down[i]&free).bit_count()>k: drop|=1<<i
            if (up[i]&free).bit_count()>omit: put|=1<<i
        if put&drop or put.bit_count()>k or drop.bit_count()>omit:continue
        if not (put|drop):
            rule=next(stream)
            if type(rule) is not int:
                d,c,moves=rule
                assert type(d) is int and d>0 and type(c) is int
                # Adjust price vector on the full vertex index range. Each
                # transfer has weakly positive change on every possible ideal.
                vec=[0]*N
                for i in bits(free):vec[i]=wt[i]*d-c
                for i,j,z in moves:
                    assert type(i) is type(j) is type(z) is int and z>=0
                    assert 0<=i<N and 0<=j<N and free>>i&1 and (free&down[i])>>j&1
                    vec[i]-=z
                    vec[j]+=z
                cap=value+(c*k+sum(v for v in vec if v>0))//d
                assert cap<bound if strict else cap<=bound
                stats['cuts']+=1
                stats['transfers']+=len(moves)
                continue
            assert 0<=rule<N and free>>rule&1
            stack.append((chosen,free&~up[rule],value))
            put=free&down[rule]
        stack.append((chosen|put,free&~(put|drop),value+sum(wt[i] for i in bits(put))))
    sentinel=object()
    assert next(stream,sentinel) is sentinel
    if strict:assert len(ties)==1

def main():
    global archive
    z=Path(sys.argv[1]) if len(sys.argv)>1 else A/'Through-13-Certificates.zip'
    assert hashlib.sha256(z.read_bytes()).hexdigest()=="09aa5ad7a8c7c3ead01a6e64f5f341a1a8cc2cc6494c0d08c652927edb11db1b"
    archive=zipfile.ZipFile(z)
    assert read('maxima_through_13.csv')==(folder/'maxima_through_13.csv').read_bytes()
    stats=Counter()
    strict=Counter()
    cases=[]
    extra=iter(json.loads(gzip.decompress(read('exceptional_trees.json.gz'))))
    with gzip.GzipFile(fileobj=io.BytesIO(read('through_11.jsonl.gz'))) as small:
        for n in range(2,14):
            for r in range(1,n//2+1):
                N=comb(n,r)
                st=structure(n,r)
                best=signed(st[0],st[1],n)
                f=small if n<=11 else gzip.GzipFile(fileobj=io.BytesIO(read(f'trees/n{n}-r{r}.jsonl.gz')))
                assert values[n,r,0]==0
                for m in range(N+1):
                    stats['rows']+=1
                    e=values[n,r,m]
                    assert 2*(e-values[n,r,N-m])==r*(n-r)*(2*m-N)
                    assert e>=best[m]
                    if 0<m<=N//2:
                        prove(st,m,e,json.loads(next(f)),stats)
                        stats['cases']+=1
                        if e>best[m]:
                            cases.append([n,r,m,best[m],e])
                            prove(st,m,e,next(extra),strict,True)
                if f is not small:
                    assert not f.read()
                    f.close()
                print(n,r,stats,flush=True)
        assert not small.read() and not list(extra)
    print(cases)
    assert cases==[[12,4,227,2711,2712],[13,4,349,4861,4863],[13,5,227,2711,2712],[13,5,268,3367,3368]]
    assert stats['rows']==len(table)
    (A/'profiles.json').write_text(json.dumps(dict(profile=stats,ties=strict,exceptions=cases),indent=2)+'\n')
if __name__=='__main__':main()
