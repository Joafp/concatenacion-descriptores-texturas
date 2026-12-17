import json
from bases import *
import numpy as np,gzip,joblib
def from_rgb(ds,b,idx):
 if b in ('convnext_v2_t','resnet50'):
  o=D/'DtdCNN'
  parts=[]
  for phase in ('pilot','rest'):
   k=o/f'{b}_{phase}'
   a=read(k.with_suffix('.json'))
   assert a['max_abs']==0 and a['sha256']==sha(k.with_suffix('.npy'))
   parts.append(np.load(k.with_suffix('.npy')))
  k=root/f'DTD_{b}_pilot'
  assert sha(k.with_suffix('.npy'))==read(k.with_suffix('.json'))['sha256']
  x=np.concatenate(parts+[np.load(k.with_suffix('.npy'))[-8:]])
  assert len(x)==5640 and np.array_equal(x,np.load(R/f'embeddings/DTD/{b}.npy'))
  return (x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12))[idx]
 rows={}
 sources=[(ids,path) for ids,path,_ in prev(ds,b)]
 for stage in ['pilot','rest']:
  k=root/f'{ds}_{b}_{stage}'
  if not k.with_suffix('.json').exists():continue
  start=read(k.with_suffix('.start'));info=read(k.with_suffix('.json'));path=k.with_suffix('.npy')
  assert start['protocol']==sha(root/(ds+'.json')) and info['sha256']==sha(path)
  sources.append((start['rows'],path))
 for ids,path in sources:
  a=np.load(path,allow_pickle=False)
  assert len(ids)==len(a)
  a=a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12)
  for row,x in zip(ids,a):
   assert row not in rows
   rows[row]=x
 if not set(idx)<=set(rows):return None
 return np.stack([rows[i] for i in idx])
def evaluate(ds):
 cases={c['id']:c for c in read(E)['conditions'] if c['id'].startswith(ds+'_svm_s42_')}
 checked=D/'DtdHist'/'verificacion.json'
 checked=read(checked) if checked.exists() else {}
 out={}
 for p in read(P)['cases']:
  cid=p['id']
  if cid not in cases:continue
  c=cases[cid];idx=c['test_indices']
  src={Path(n).name:R/n for n in p['sources'] if n.endswith(('/models.joblib','/scores_predictions.json.gz','/selection_pretest.json'))}
  for f in src.values():assert sha(f)==p['sources'][str(f.relative_to(R))]
  with gzip.open(src['scores_predictions.json.gz'],'rt') as f:a=json.load(f)
  assert idx==a['test_indices']
  models=joblib.load(src['models.joblib'])
  chosen=read(src['selection_pretest.json'])['selected']['selected']
  res={}
  for b,model in models.items():
   if b in checked.get(cid,{}):continue
   if b=='top4_direct':continue
   x=from_rgb(ds,b,idx)
   if x is None:continue
   assert list(model.classes_)==a['class_order']
   y=model.decision_function(x);orig=np.array(a['test_scores'][b])
   assert y.shape==orig.shape
   stat=dict(total=int(y.size),identical=int((y==orig).sum()),max_abs=float(abs(y-orig).max()),class_changes=int((model.classes_[y.argmax(1)]!=a['predictions'][b]).sum()))
   if chosen['cheap']==b:
    v=np.sort(y,axis=1);sel=v[:,-1]-v[:,-2]<=chosen['threshold']
    stat['route_changes']=int((sel!=a['request_masks']['selected_cascade']).sum())
    stat['activations']=int(sel.sum())
   res[b]=stat
  out[cid]=res
 save(root/f'{ds}_verificado.json',out)
 print(ds,[(k,len(v)) for k,v in out.items()],sum(s['total'] for v in out.values() for s in v.values()),sum(s['identical'] for v in out.values() for s in v.values()))
for ds in sys.argv[1:]:evaluate(ds)