"""Regression cases for the two upper-certificate verifiers.
Sample is the six events for (n,r,m)=(7,3,11) in through_11.jsonl.gz.
"""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import json
from check_profiles import structure,prove,values
from baseline.check_trees import replay
if not __debug__:raise SystemExit('Enable assertions')
events=[16,[4,19,[[8,4,1],[10,7,1],[17,7,1],[19,9,3],[25,19,2]]],8,[1,4,[]],4,12]
st=structure(7,3)
v=values[7,3,11]
def original(stream):
    replay(7,3,11,v,v,stream,ties=False)
def independent(stream):
    prove(st,11,v,stream,Counter())
mutations={'truncated':events[:-1],'appended':events+[9]}
for label,position,z in [('negative price scale',(1,0),-1),('zero price scale',(1,0),0),('fractional price',(1,1),18.5),('false split',(0,),False),('out of range split',(0,),35),('negative mass',(1,2,0,2),-1),('fractional mass',(1,2,0,2),1.0),('off-poset move',(1,2,0,1),10),('unavailable target',(1,2,0,1),35)]:
    obj=mutations[label]=deepcopy(events)
    for k in position[:-1]:obj=obj[k]
    obj[position[-1]]=z
report={}
for fn in [original,independent]:
    fn(events)
    rejected=[]
    for label,seq in mutations.items():
        try:fn(seq)
        except (AssertionError,StopIteration,TypeError):
            rejected.append(label)
        else:raise ValueError((fn.__name__,label))
    report[fn.__name__]=rejected
print(report)
Path(__file__).with_name('rejection.json').write_text(json.dumps(report,indent=2))
