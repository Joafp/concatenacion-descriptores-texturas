"""Python 3.10+. Con --archivo /ruta/a/independiente_rgb_20261216_v1 se regeneran los agregados."""
from pathlib import Path
import sys, csv, statistics as st, hashlib, json
D=Path(__file__).resolve().parent
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def mean(v,k):return st.mean(float(x[k]) for x in v)
def total(v,k):return sum(int(x[k]) for x in v)
def rebuild(root):
 rows=[]
 for p in sorted(root.glob('*/calls.jsonl')):
  data=p.read_bytes();status=json.loads(p.with_name('status.json').read_text())
  assert hashlib.sha256(data).hexdigest()==status['sha256_calls_jsonl'] and status['state']=='complete'
  case=p.parent.name
  split={'direct':[],'margin':[]}
  for pos,line in enumerate(data.splitlines()):
   x=json.loads(line);q=p.parent/'journal'/str(pos)/'input.json';b=q.read_bytes()
   receipt=json.loads((p.parent/'commits'/f'{pos}.json').read_text())
   assert hashlib.sha256(b).hexdigest()==receipt['sha256']['input.json']
   j=json.loads(b)
   assert j['condition_id']==case and x['position']==pos==j['position'] and x['row_id']==j['row_id'] and x['y_true']==j['true_label']
   assert sorted(j['order'])==['direct','margin']
   split[j['order'][0]].append(x)
  for first,v in split.items():
   def hit(x,k):return x[k]['prediction']==x['y_true']
   def gain(x):return hit(x,'margin') and not hit(x,'direct')
   def loss(x):return hit(x,'direct') and not hit(x,'margin')
   def late(x):return x['margin']['elapsed_ns']>x['direct']['elapsed_ns']
   def rescue(x):return x['margin']['route']=='rescue'
   rows.append(dict(dataset=case.split('_svm')[0],condition=case,first=first,n=len(v),
    direct_ns=sum(x['direct']['elapsed_ns'] for x in v),margin_ns=sum(x['margin']['elapsed_ns'] for x in v),
    gains=sum(map(gain,v)),losses=sum(map(loss,v)),slower=sum(map(late,v)),escalated=sum(map(rescue,v)),
    different=sum(x['direct']['prediction']!=x['margin']['prediction'] for x in v),
    different_escalated=sum(x['direct']['prediction']!=x['margin']['prediction'] and rescue(x) for x in v)))
 write(D/'orden.csv',rows)
if '--archivo' in sys.argv:rebuild(Path(sys.argv[sys.argv.index('--archivo')+1]))
r=read(D/'orden.csv')
ref=read(D/'pares.csv')
assert len(r)==54 and len(ref)==27 and total(r,'n')==31984
ds=sorted(set(x['dataset'] for x in r))
assert len(ds)==6
for x in ref:
 v=[y for y in r if x['condition']==y['condition']]
 assert sorted(y['first'] for y in v)==['direct','margin']
 for k in ['gains','losses','n','escalated']:assert total(v,k)==int(x[k])
 assert total(v,'slower')==int(x['base_slower'])+int(x['escalated_slower'])
 for k in ['direct','margin']:assert abs(total(v,k+'_ns')/1e6/int(x['n'])-float(x[k]))<1e-8
for d in ds+['Todos']:
 v=[x for x in r if x['dataset']==d or d=='Todos']
 print(d,*(total(v,k) for k in ['n','gains','losses','different','different_escalated','slower']))
for first in ['direct','margin']:
 v=[x for x in r if x['first']==first]
 def value(k):return st.mean(st.mean(int(x[k])/int(x['n']) for x in v if x['dataset']==d) for d in ds)
 a,b=value('direct_ns')/1e6,value('margin_ns')/1e6
 print(first,total(v,'n'),a,b,100*(1-b/a),100*value('escalated'),sum(int(x['margin_ns'])<int(x['direct_ns']) for x in v))
for k in ['50','95','99']:
 print(k,sum(float(x['margin'+k])>float(x['direct'+k]) for x in ref))
