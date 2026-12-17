"""Análisis posterior de las llamadas independientes. Python 3.12, biblioteca estándar."""
from pathlib import Path
import json, csv, hashlib, statistics as st, math
D=Path(__file__).resolve().parent
R=D.parents[1]/'results/analysis/independiente_rgb_20261216_v1'
def save(name,rows):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def data():
 rows=[]
 for p in sorted(R.glob('*/calls.jsonl')):
  s=json.loads(p.with_name('status.json').read_text());raw=p.read_bytes()
  assert hashlib.sha256(raw).hexdigest()==s['sha256_calls_jsonl'] and s['state']=='complete'
  a=list(map(json.loads,raw.splitlines()));n=len(a)
  assert n==s['n_expected']==s['n_completed']==len({x['row_id'] for x in a})
  assert [x['position'] for x in a]==list(range(n))
  r=dict(dataset=p.parent.name.split('_svm')[0],condition=p.parent.name,n=n)
  for b in ('direct','margin'):
   v=[x[b]['elapsed_ns']/1e6 for x in a];assert min(v)>0
   r[b]=st.mean(v);q=st.quantiles(v,n=100,method='inclusive')
   for i in (50,90,95,99):r[b+str(i)]=q[i-1]
  def correct(x,b):return x[b]['prediction']==x['y_true']
  r['gains']=sum(correct(x,'margin') and not correct(x,'direct') for x in a)
  r['losses']=sum(correct(x,'direct') and not correct(x,'margin') for x in a)
  r['delta_pp']=100*(r['gains']-r['losses'])/n
  for key,flag in [('base',True),('escalated',False)]:
   sub=[x for x in a if (x['margin']['route']=='base')==flag]
   r[key]=len(sub);r[key+'_slower']=sum(x['margin']['elapsed_ns']>x['direct']['elapsed_ns'] for x in sub)
  rows.append(r)
 assert len(rows)==27 and sum(x['n'] for x in rows)==31984
 save('pares.csv',rows)
if __name__=='__main__':
 if R.exists():data()
 with (D/'pares.csv').open() as f:rows=[{k:(v if k in ['dataset','condition'] else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]
 assert len({x['condition'] for x in rows})==len(rows)==27 and sum(x['n'] for x in rows)==31984
 def mean(a):return {k:st.mean(x[k] for x in a) for k in a[0] if k.startswith(('direct','margin','delta'))}
 ds={k:mean([x for x in rows if x['dataset']==k]) for k in sorted({x['dataset'] for x in rows})}
 assert len(ds)==6
 def summarize(skip):
  v=mean([x for k,x in ds.items() if k!=skip])
  return dict(excluded=skip,**v,reduction=100*(1-v['margin']/v['direct']))
 out=[summarize(k) for k in ['None',*ds]]
 assert abs(out[0]['delta_pp']+.002285311347777108)<1e-9 and abs(out[0]['reduction']-73.28969410268445)<1e-9
 save('sensibilidad.csv',out)
 print(out[0]);print({k:round(x['delta_pp'],4) for k,x in ds.items()})
 for key in ['delta_pp','reduction']:print(key,min(x[key] for x in out[1:]),max(x[key] for x in out[1:]))
 for key in ['gains','losses','base','base_slower','escalated','escalated_slower']:print(key,sum(x[key] for x in rows))
 for k in ['mean','90','95','99']:
  m='' if k=='mean' else k
  print(k,sum(x['margin'+m]>x['direct'+m] for x in rows))