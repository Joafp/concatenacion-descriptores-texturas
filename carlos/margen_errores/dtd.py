"""Desde el repositorio. --archivo apunta a independiente_rgb_20261216_v1."""
from pathlib import Path
import csv,json,hashlib,sys,collections
D=Path(__file__).resolve().parent
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,data):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
manifest=read(Path('results/analysis/hytex_dtd_external_queue_20261102_v1/canonical_manifest.csv'))
labels={int(v['label']):v['class_name'] for v in manifest}
assert len(labels)==47
def checksum(b):return hashlib.sha256(b).hexdigest()
if '--archivo' in sys.argv:
 data=[]
 for p in sorted(Path(sys.argv[sys.argv.index('--archivo')+1]).glob('DTD_svm_s42_f*/calls.jsonl')):
  b=p.read_bytes();assert checksum(b)==json.loads(p.with_name('status.json').read_text())['sha256_calls_jsonl']
  for x in map(json.loads,b.splitlines()):
   k=x['row_id'];r=manifest[k];f=int(p.parent.name[-1])
   assert k==int(r['row_id']) and x['y_true']==int(r['label']) and r['split_'+str(f+1)]=='test'
   data.append(dict(fold=f,pos=x['position'],row=k,direct=x['direct']['prediction'],cascade=x['margin']['prediction'],route=x['margin']['route']))
 write(D/'dtd_predicciones.csv',data)
data=read(D/'dtd_predicciones.csv')
counts=collections.defaultdict(collections.Counter)
images=collections.defaultdict(set)
changed=collections.Counter();examples={}
assert len(data)==len({(x['fold'],x['row']) for x in data})==18800
for x in data:
 r=manifest[int(x['row'])];t=int(r['label']);a=int(x['direct']);b=int(x['cascade'])
 assert r['split_'+str(int(x['fold'])+1)]=='test'
 h=r['sha256'];images['all'].add(h);c=counts[labels[t]]
 c['n']+=1;c['direct']+=int(a==t);c['cascade']+=int(b==t)
 if a!=b:
  assert x['route']=='base'
  name='gana' if t==b else 'pierde' if t==a else 'ambas_fallan'
  c[name]+=1;images[name].add(h);changed[h]+=1
  examples.setdefault(name,[x['fold'],x['pos'],r['source_path'],h,labels[t],labels[a],labels[b]])
assert len(counts)==47 and all(c['n']==400 for c in counts.values())
rows=[dict(clase=l,n=c['n'],directa=c['direct'],cascada=c['cascade'],gana=c['gana'],pierde=c['pierde'],ambas_fallan=c['ambas_fallan'],saldo=c['cascade']-c['direct']) for l,c in sorted(counts.items())]
assert [sum(r[k] for r in rows) for k in ['gana','pierde','ambas_fallan']]==[157,142,47]
write(D/'dtd_clases.csv',rows)
print(len(changed),collections.Counter(changed.values()),{k:len(v) for k,v in images.items()})
print('Ganancias y pérdidas en la misma imagen:',len(images['gana']&images['pierde']))
print('Saldo por clase',collections.Counter(r['saldo'] for r in rows))
print('Extremos',[(r['clase'],r['saldo']) for r in rows if r['saldo'] in (max(x['saldo'] for x in rows),min(x['saldo'] for x in rows))])
print(examples)
