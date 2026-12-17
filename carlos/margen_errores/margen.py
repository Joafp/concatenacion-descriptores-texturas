"""Python 3.10+. Ejecutar desde la raíz del repositorio."""
from pathlib import Path
import csv,statistics as st,gzip,json,collections
D=Path(__file__).resolve().parent
def read(p):
 with Path(p).open() as f:return list(csv.DictReader(f))
def save(name,v):
 with (D/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=v[0],lineterminator='\n');w.writeheader();w.writerows(v)
p=Path('results/analysis')
e=read(p/'top4_fixed_kth_completion_audit_20261115_v1/e1_conditions.csv')
a=read('carlos/analisis_paper/e1_por_imagen.csv')
assert len(a)==31984 and len(e)==27
rows=[];bins=[]
for c in e:
 d=c['dataset'];i=c['id'];cheap=c['cheap']
 z=sorted([r for r in a if r['id']==i],key=lambda r:int(r['pos']))
 n=len(z)
 def acc(k):return st.mean(x[k]==x['y'] for x in z)
 g=sum(int(x['escalated']) for x in z)
 exp=acc('cheap')+g/n*(acc('top4')-acc('cheap'))
 assert abs(g/n-float(c['request_fraction']))<1e-10
 assert all(x['cascade']==(x['top4'] if int(x['escalated']) else x['cheap']) for x in z)
 rows.append(dict(dataset=d,id=i,n=n,activaciones=g,base=acc('cheap'),directa=acc('top4'),azar=exp,sorteos=float(c['random_accuracy']),margen=acc('cascade'),delta_pp=100*(acc('cascade')-exp)))
 data=json.load(gzip.open(Path(c['source_folder'])/'scores_predictions.json.gz'))
 assert [int(x['test_index']) for x in z]==data['test_indices'],i
 assert [int(x['cheap']) for x in z]==data['predictions'][cheap],i
 def gap(scores):
  u,v=sorted(scores)[-2:];return v-u
 margins=[gap(s) for s in data['test_scores'][cheap]]
 assert len(margins)==n
 order=sorted(range(n),key=lambda j:(margins[j],j))
 assert {j for j,x in enumerate(z) if int(x['escalated'])}==set(order[:g]),i
 for t in range(4):
  v=[z[j] for j in order[t*n//4:(t+1)*n//4]]
  bins.append(dict(dataset=d,id=i,cuartil=t+1,n=len(v),errores_base=sum(x['y']!=x['cheap'] for x in v),errores_top4=sum(x['y']!=x['top4'] for x in v),activaciones=sum(int(x['escalated']) for x in v)))
ds=sorted({r['dataset'] for r in rows})
def avg(k):return st.mean(st.mean(x[k] for x in rows if x['dataset']==d) for d in ds)
print('E1',[(k,avg(k)) for k in ['azar','sorteos','margen','delta_pp']],min(x['delta_pp'] for x in rows))
for d in ds:
 print(d,[(sum(x['n'] for x in bins if x['dataset']==d and x['cuartil']==t),sum(x['errores_base'] for x in bins if x['dataset']==d and x['cuartil']==t),sum(x['errores_top4'] for x in bins if x['dataset']==d and x['cuartil']==t)) for t in range(1,5)])
save('azar.csv',rows);save('cuartiles.csv',bins)
