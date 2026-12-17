"""Desde la raíz del repositorio, Python 3.10+. Verifica el texto de E1 y la tabla 6."""
from pathlib import Path
import csv
from itertools import product
from statistics import mean
from collections import Counter

def read(name):
    with (Path("carlos/analisis_paper")/name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

rows=read("e1_condiciones.csv")
assert len({r['id'] for r in rows})==len(rows)==27
outside=[r['id'] for r in rows if r['cheap'] not in r['blocks'].split('+')]
assert outside==['CUReT_svm_s42_f0']
counts=Counter(r['id'] for r in read("e1_por_imagen.csv") if r['escalated']=='1')
assert sum(counts.values())==6963 and counts[outside[0]]==630
assert all(float(r['q'])==.25 for r in rows)
print("Fuera del cuarteto",outside,counts[outside[0]])

def wilcoxon(delta):
    # Las cuatro comparaciones carecen de ceros y empates en rango absoluto.
    a=sorted(delta,key=abs)
    assert len(set(round(abs(x),9) for x in a))==len(a)==6 and min(map(abs,a))>1e-9
    w=sum(i for i,x in enumerate(a,1) if x>0)
    sums=[sum(i*b for i,b in enumerate(bits,1)) for bits in product((0,1),repeat=6)]
    return sum(abs(2*x-21)>=abs(2*w-21) for x in sums)/len(sums)

def holm(ps):
    result=[0]*len(ps)
    prev=0
    for i,j in enumerate(sorted(range(len(ps)),key=ps.__getitem__)):
        prev=min(1,max(prev,(len(ps)-i)*ps[j]))
        result[j]=prev
    return result

datasets=sorted({r['dataset'] for r in rows})
full={r['dataset']:float(r['Completa']) for r in read("e1_medias_por_dataset.csv")}
assert set(full)==set(datasets)
ps=[]
for key in ('dir_acc','rn_acc','Completa','rand_acc'):
    delta=[]
    for d in datasets:
        group=[r for r in rows if r['dataset']==d]
        baseline=full[d] if key=='Completa' else mean(float(r[key]) for r in group)
        delta.append(mean(float(r['sel_acc']) for r in group)-baseline)
    ps.append(wilcoxon(delta))
    print(key,100*mean(delta),ps[-1])
assert ps==[.5625,.15625,.84375,.03125]
assert holm(ps[:3])==[1,.46875,1]
assert holm(ps)==[1,.46875,1,.125]
print("Holm, tres y cuatro contrastes",holm(ps[:3]),holm(ps))
