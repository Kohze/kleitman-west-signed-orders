"""Produce lossless branch/transfer streams for the four equality searches."""
from exact_slice import Slice
from pathlib import Path
import gzip
import json

dest=Path(__file__).resolve().parents[1]/'evidence'/'exceptional_trees.json.gz'
data=[]
for n,r,m in [(12,4,227),(13,4,349),(13,5,227),(13,5,268)]:
    g=Slice(r,n-r)
    solutions=[]
    proof=[]
    result=g.solve(m,collect=solutions,proof=proof)
    assert len(solutions)==1
    print(n,r,m,result['edges'],len(proof),flush=True)
    data.append(proof)
dest.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode('ascii'),mtime=0))
