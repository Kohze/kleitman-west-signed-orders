"""Run or recheck exact profiles and export a complete table for n<=13."""
from argparse import ArgumentParser
import csv
import json
from math import comb
from pathlib import Path
import gc
from exact_slice import Slice

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence"
jobs = [(r,n-r,[]) for n in range(2,14) for r in range(1,n//2+1)]
jobs += [(7,7,[252,462,924]),(8,8,[924,1716,3432]),(9,9,[1716,3432])]


def run(mode):
    rows = []
    counts = dict(slices=0,instances=0,nodes=0,certificates=0,transfers=0)
    for r,b,subset in jobs:
        path = OUT / f"exact_{r}{b}.json"
        sizes = subset or list(range(1,comb(r+b,r)//2+1))
        if mode=="solve" or (mode=="resume" and not path.exists()):
            graph = Slice(r,b)
            answers = [graph.solve(m) for m in sizes]
            data = dict(r=r,b=b,rows=answers,nodes=graph.nodes,certificates=graph.certs,
                        transfers=graph.transfers)
            path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
        data = json.loads(path.read_text(encoding="utf-8"))
        assert (r,b)==(data["r"],data["b"])
        assert sizes == [x["m"] for x in data["rows"]]
        assert data["nodes"]==sum(x["nodes"] for x in data["rows"])
        graph = Slice(r,b)
        N = graph.n
        values = {0:0,N:N*r*b//2}
        for entry in data["rows"]:
            m = entry["m"]
            val = graph.verify(int(entry["mask"],16),m,entry["edges"])
            values[m] = val
            if (N-m in values):
                assert values[N-m] == val+(N-2*m)*r*b//2
            values[N-m] = val+(N-2*m)*r*b//2
        if not subset:
            assert len(values)==N+1
            for k in range(r+1):
                m=comb(b+k,b)
                assert 2*values[m]==m*b*k
            for m in range(1,N+1):
                assert 0<=values[m]-values[m-1]<=min(m-1,r*b)
                assert values[m]*(m-2)<=m*values[m-1]
            for m in range(N+1):
                rows.append([r+b,r,m,values[m]])
        counts["slices"]+=1
        counts["instances"]+=len(sizes)
        for key in ("nodes","certificates","transfers"):
            counts[key]+=data[key]
        print(r,b,len(sizes),data["nodes"],flush=True)
        del graph
        gc.collect()
    table = OUT / "maxima_through_13.csv"
    if mode=="verify":
        with table.open(newline="",encoding="utf-8") as f:
            reader=csv.reader(f)
            assert next(reader)==["n","r","m","edges"]
            assert rows==[list(map(int,row)) for row in reader]
    else:
        with table.open("w",newline="",encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["n","r","m","edges"])
            w.writerows(rows)
    print("full table rows",len(rows),counts)


if __name__=="__main__":
    cli = ArgumentParser()
    cli.add_argument("mode",choices=["solve","resume","verify"],
                     help="solve recomputes upper bounds, verify rechecks witnesses and the table")
    run(cli.parse_args().mode)
