"""Verificar la unidad de dispersión en FMD y el cambio pareado de DeepLumina."""
from pathlib import Path
import statistics as st,csv,json,sys,hashlib
from collections import Counter
D=Path(__file__).resolve().parent
A=Path('results/analysis')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def obj(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
n=A/'neshov_paperlike_fmd_10x10_consolidated_20261103_v1'
folds=read(n/'fold_metrics.csv')
means=[]
for r in read(n/'repetition_metrics.csv'):
 v=[x for x in folds if x['repetition']==r['repetition']]
 assert len(v)==10 and all(int(x['seed'])==42*int(r['repetition']) and int(x['calls'])==100 for x in v)
 mean=st.mean(100*float(x['accuracy_online']) for x in v)
 assert abs(mean-100*float(r['accuracy']))<1e-8
 means.append(mean)
assert len(means)==10 and len(folds)==100
print('Neshov FMD media, DE entre repeticiones, DE entre pliegues:',st.mean(means),st.stdev(means),st.stdev(100*float(x['accuracy_online']) for x in folds))
cases={x['case']:x for x in read(A/'deeplumina_carlos_online_audit_20261119_v1/conditions.csv') if x['dataset']=='fmd'}
assert len(cases)==15
p=D/'cambios_fmd.csv'
if '--local' in sys.argv:
 root=Path(sys.argv[sys.argv.index('--local')+1])/'results/analysis/deeplumina_carlos_20261118_v1/online/B'
 hashes=obj(A/'external_paper_metrics_20261116_v2/provenance.json')['source_sha256']
 with p.open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['caso','ambos_aciertan','solo_A','solo_B','ambos_fallan'])
  for k in sorted(cases):
   a=A/'deeplumina_fmd_external_queue_20261103_v1/jobs'/k/'online/calls.jsonl'
   b=root/k/'calls.jsonl'
   assert sha(a)==hashes['/home/joaquin/tesis_claude/'+str(a)] and sha(b)==obj(b.parent/'status.json')['calls_sha256']
   def hits(path):
    rows=[json.loads(x) for x in path.read_text().splitlines()]
    h={(x['row_index'],x['truth']):x['truth']==x['prediction'] for x in rows}
    assert len(h)==len(rows)==200
    return h
   x,y=hits(a),hits(b)
   assert x.keys()==y.keys()
   c=Counter((x[i],y[i]) for i in x)
   w.writerow([k,c[True,True],c[True,False],c[False,True],c[False,False]])
data=read(p)
assert len(data)==15 and {x['caso'] for x in data}==cases.keys()
for row in data:
 r=cases[row['caso']]
 a,b,c,d=[int(v) for v in list(row.values())[1:]]
 assert a+b+c+d==200 and (a+b)/200==float(r['original_accuracy']) and (a+c)/200==float(r['b_accuracy'])
print('DeepLumina A a B:',{k:sum(int(r[k]) for r in data) for k in list(data[0])[1:]})