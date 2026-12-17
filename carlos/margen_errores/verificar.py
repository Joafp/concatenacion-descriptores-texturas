from pathlib import Path
from collections import Counter
import csv,hashlib
D=Path(__file__).resolve().parent
def read(p):
 with Path(p).open() as f:return list(csv.DictReader(f))
s=Path('carlos/main.tex').read_text()
data=read(D/'cuartiles.csv')
for d,n in zip(['DTD','FMD','CUReT','Outex13Official1360','SoilOriginal','KTHTIPS2b'],['DTD','FMD','CUReT','Outex','Soil','KTH-TIPS2-b']):
 def rate(t,k):
  v=[x for x in data if x['dataset']==d and int(x['cuartil'])==t]
  return f"{100*sum(int(x[k]) for x in v)/sum(int(x['n']) for x in v):.2f}".replace('.',',')
 assert ' & '.join([n]+[rate(t,'errores_base') for t in range(1,5)]+[rate(1,'errores_top4')]) in s
for x in read('results/analysis/thesis_accuracy_primary_20261115_v3/curves.csv'):
 if x['classifier']=='svm' and int(x['k']) in [1,2,3,4,5,10,21]:assert ('%.2f'%(float(x['accuracy'])*100)).replace('.',',') in s
a=read(D/'dtd_predicciones.csv')
m=read('results/analysis/hytex_dtd_external_queue_20261102_v1/canonical_manifest.csv')
first={};changed=Counter()
for x in a:
 r=m[int(x['row'])];u=x['direct'];v=x['cascade']
 if u==v:continue
 changed[r['sha256']]+=1
 first.setdefault('gana' if r['label']==v else 'pierde' if r['label']==u else 'ambas_fallan',r)
assert (len(changed),sum(n>1 for n in changed.values()))==(221,82)
for r in first.values():
 f=Path('carlos/figures/dtd')/Path(r['source_path']).name
 assert f.name in s and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
print('Tabla 22, barrido de k y fotografías de la Figura 8 verificados.')