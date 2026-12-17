"""Reconstrucción de puntuaciones en orden de test desde observaciones regeneradas."""
from extraccion import D,R,P,E,sha,read,save
from pathlib import Path
import sys,json,joblib,gzip,numpy as np
from bases import prev
ds='SoilOriginal';o=D/'SoilVit'
cases={c['id']:c for c in read(E)['conditions']}
def values(b,idx):
 rows={}
 sources=[(ids,f) for ids,f,_ in prev(ds,b)]
 if b=='siglip_base':
  k=D/'bases/SoilOriginal_siglip_base_rest'
  assert sha(k.with_suffix('.npy'))==read(k.with_suffix('.json'))['sha256']
  sources.append((read(k.with_suffix('.start'))['rows'],k.with_suffix('.npy')))
 if b in ('vit_b16','eva02_base'):
  stat=read(o/(b+'.json'));p=o/(b+'.npy')
  assert stat['protocol']==sha(o/'protocol.json') and stat['sha256']==sha(p) and stat['max_abs']==0
  sources.append((stat['ids'],p))
 for ids,f in sources:
  x=np.load(f);assert len(x)==len(ids)
  norm=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
  for i,row in zip(ids,norm):
   assert i not in rows
   rows[i]=row
 assert set(idx)<=set(rows)
 return np.stack([rows[i] for i in idx])
out={}
for p in read(P)['cases']:
 cid=p['id']
 if not cid.startswith(ds+'_') or 'vit_b16' not in cases[cid]['top4_blocks']:continue
 src={Path(n).name:R/n for n in p['sources'] if n.endswith(('/models.joblib','/scores_predictions.json.gz','/selection_pretest.json'))}
 for f in src.values():assert sha(f)==p['sources'][str(f.relative_to(R))]
 with gzip.open(src['scores_predictions.json.gz'],'rt') as f:a=json.load(f)
 m=joblib.load(src['models.joblib'])
 c=cases[cid];idx=c['test_indices'];assert idx==a['test_indices']
 choice=read(src['selection_pretest.json'])['selected']['selected']
 base=choice['cheap'];assert choice['route']=='cascade'
 x={b:values(b,idx) for b in set(c['top4_blocks']+[base])}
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
assert len(out)==2
print(out)
save(o/'verificacion.json',out)