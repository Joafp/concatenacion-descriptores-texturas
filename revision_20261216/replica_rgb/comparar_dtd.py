"""Reconstrucción de puntuaciones en orden de test desde observaciones regeneradas."""
from extraccion import D,R,P,E,sha,read,save
from pathlib import Path
import sys,json,joblib,gzip,numpy as np
target=sys.argv[1];ds='Outex13Official1360' if target=='OutexHist' else ('DTD' if target=='DtdHist' else target);o=D/target
protocol=read(o/'protocol.json')
cases={c['id']:c for c in read(E)['conditions']}
def values(b,idx):
 rows={};expected=sha(o/'protocol.json')
 for m in ['pilot','rest']:
  k=o/f'{b}_{m}'
  start=read(str(k)+'_start.json')
  assert start['protocol']==expected
  f=k.with_suffix('.npy')
  assert sha(f)==read(k.with_suffix('.json'))['sha256']
  x=np.load(f,allow_pickle=False)
  assert len(x)==len(start['ids'])
  norm=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
  for i,row in zip(start['ids'],norm):
   assert i not in rows
   rows[i]=row
 return np.stack([rows[i] for i in idx])
out={}
for p in read(P)['cases']:
 cid=p['id']
 if cid not in protocol['conditions']:continue
 if any(read(o/(b+'_pilot.json'))['max_abs']!=0 for b in protocol['conditions'][cid]):continue
 src={Path(n).name:R/n for n in p['sources'] if n.endswith(('/models.joblib','/scores_predictions.json.gz','/selection_pretest.json'))}
 for f in src.values():assert sha(f)==p['sources'][str(f.relative_to(R))]
 with gzip.open(src['scores_predictions.json.gz'],'rt') as f:a=json.load(f)
 m=joblib.load(src['models.joblib'])
 c=cases[cid];idx=c['test_indices'];assert idx==a['test_indices']
 choice=read(src['selection_pretest.json'])['selected']['selected']
 base=choice['cheap'];assert choice['route']=='cascade'
 x={b:values(b,idx) for b in protocol['conditions'][cid]}
 stat={};pred={};scores={}
 for k in ('top4_direct',base):
  assert list(m[k].classes_)==a['class_order']
  X=np.concatenate([x[b] for b in (c['top4_blocks'] if k=='top4_direct' else [base])],axis=1)
  y=m[k].decision_function(X);r=np.asarray(a['test_scores'][k]);assert y.shape==r.shape
  scores[k]=y;pred[k]=m[k].classes_[y.argmax(1)]
  stat[k]=dict(total=int(y.size),identical=int((y==r).sum()),max_abs=float(abs(y-r).max()),class_changes=int((pred[k]!=a['predictions'][k]).sum()))
 ordered=np.sort(scores[base],axis=1)
 mask=(ordered[:,-1]-ordered[:,-2])<=choice['threshold']
 cascade=np.where(mask,pred['top4_direct'],pred[base])
 stat['route_changes']=int((mask!=a['request_masks']['selected_cascade']).sum())
 stat['cascade_changes']=int((cascade!=a['predictions']['selected_cascade']).sum())
 out[cid]=stat
assert out
print(out)
save(o/'verificacion.json',out)