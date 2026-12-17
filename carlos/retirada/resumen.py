"""Desde la raíz del repo. Python 3.10 o posterior, sin dependencias externas."""
from pathlib import Path
import json,gzip,csv,statistics as st, hashlib
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def save(p,v):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=v[0],lineterminator='\n');w.writeheader();w.writerows(v)
def score(y,z):
 a=Counter(y);b=Counter(z);c=Counter(t for t,p in zip(y,z,strict=True) if t==p)
 return 100*sum(c.values())/len(y),100*st.mean(2*c[k]/(a[k]+b[k]) for k in a)
p=D/'predicciones.json.gz'
if not p.exists():p=Path('results/analysis/e1_bloques_20261217_v1/predicciones.json.gz')
assert hashlib.sha256(p.read_bytes()).hexdigest()==json.loads(p.with_name('estado.json').read_text())['predicciones_sha256']
ref=defaultdict(dict)
for r in read(Path('carlos/analisis_paper/e1_por_imagen.csv')):
 ref[r['id']][int(r['test_index'])]=(int(r['y']),int(r['top4']))
v=json.load(gzip.open(p))
assert len(v)==len(ref)==27 and sum(map(len,ref.values()))==31984
rows=[]
for x in v:
 y=x['truth'];z=x['direct'];base,bf=score(y,z)
 assert len(y)==len(ref[x['id']]) and dict(zip(x['indices'],zip(y,z,strict=True),strict=True))==ref[x['id']]
 for mode in ['masked','refit']:
  for j,h in enumerate(x[mode]):
   acc,f=score(y,h)
   gains=sum(t==b and t!=a for t,a,b in zip(y,z,h))
   losses=sum(t==a and t!=b for t,a,b in zip(y,z,h))
   assert abs(acc-base-100*(gains-losses)/len(y))<1e-10
   rows.append(dict(dataset=x['dataset'],id=x['id'],mode=mode,rank=j+1,removed=x['blocks'][j],n=len(y),direct_pct=base,accuracy_pct=acc,delta_pp=acc-base,macro_f1_pct=f,delta_f1_pp=f-bf,gains=gains,losses=losses))
   if mode=='refit':print(x['blocks'][j],acc,acc-base,gains,losses)
assert len(rows)==112 and sum(r['mode']=='masked' for r in rows)==108
save(D/'condiciones.csv',rows)
means=[]
for d in ['DTD','FMD','CUReT','Outex13Official1360','SoilOriginal','KTHTIPS2b']:
 r=[x for x in rows if x['dataset']==d and x['mode']=='masked']
 data={f'pos{j}':st.mean(x['delta_pp'] for x in r if x['rank']==j) for j in range(1,5)}
 means.append(dict(dataset=d,**data))
means.append(dict(dataset='Media',**{k:st.mean(x[k] for x in means) for k in data}))
save(D/'posiciones.csv',means)
for row in means:print(row['dataset'],*(round(row[k],3) for k in data))
for r in rows:
 if r['dataset']=='Outex13Official1360' and r['mode']=='masked':print(r['removed'],r['accuracy_pct'],r['gains'],r['losses'])
print('Signos',Counter((x['delta_pp']>0)-(x['delta_pp']<0) for x in rows if x['mode']=='masked'))
