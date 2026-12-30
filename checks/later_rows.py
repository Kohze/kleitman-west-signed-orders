"""Check the envelope on entire small diagrams and on all corners of larger ones."""
from math import comb
from pathlib import Path
import json
import numpy as np
from signed_audit import graph_rows
if not __debug__:
    raise SystemExit("Enable assertions.")


def case(b,K,dense):
    def H(i):
        return i*b-comb(i,2)
    lo,hi=H(3),H(K)
    zmax=b//10
    L=np.array(graph_rows(b,hi),dtype=np.int64)
    U=np.array(graph_rows(b+1,hi),dtype=np.int64)
    assert (U-L).max()<=2*b*K
    assert (zmax+1)*(b-1)>2*b*K
    for i in range(K):
        for j in range(b-i+1):
            assert L[H(i)+j]==L[H(i)]+comb(j,2)+2*i*j
        for j in range(K-i+1):
            assert 2*(L[H(i+j)]-L[H(i)]-L[H(j)])==i*j*(2*b+4-3*i-3*j)
    def check(x,y,z):
        s=x+y+z
        gap=(L[x]+L[y]+np.minimum(x,y)+np.minimum(x,H(z))+np.minimum(y,H(z))
             +3*comb(z,2)-(b-1)*z-L[s])
        assert (gap<=0).all(),(b,K,z,int(gap.max()))
        assert np.array_equal(gap==0,(np.minimum(x,y)==0)&(z==0))
        return gap.size
    count=0
    if dense:
        for z in range(zmax+1):
            for x in range(hi-z+1):
                y=np.arange(max(0,lo-x-z),min(x,hi-z-x)+1,dtype=np.int64)
                count+=check(x,y,z)
    else:
        points=np.array([H(i) for i in range(K+1)],dtype=np.int64)
        for z in range(zmax+1):
            x,y=np.meshgrid(points,points)
            active=(lo<=x+y+z)&(x+y+z<=hi)
            count+=check(x[active],y[active],z)
            x,s=np.meshgrid(points,points[3:])
            y=s-x-z
            active=y>=0
            count+=check(x[active],y[active],z)
    return dict(b=b,K=K,dense=dense,tests=count)


if __name__=="__main__":
    rows=[case(b,k,True) for b,k in [(100,4),(150,6),(200,8)]]
    rows.extend(case(b,b//25,False) for b in (300,601,1000,2000,4000,8001))
    output=dict(rows=rows,dense=sum(x['tests'] for x in rows if x['dense']),
                corners=sum(x['tests'] for x in rows if not x['dense']))
    print(output)
    dest=Path(__file__).resolve().parents[1]/'evidence'/'later_rows.json'
    dest.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
