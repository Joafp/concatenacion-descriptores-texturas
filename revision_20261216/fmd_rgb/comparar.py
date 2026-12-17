"""Verifica puntuaciones en la forma histórica, solo con rasgos regenerados desde RGB."""
from extraer import R,O,sha,read,write,blocks
import json, gzip, joblib, numpy as np
from pathlib import Path
def features(b):
 x=np.empty((1000,read(R/f'embeddings_confirmatory/FMD/{b}_metadata.json')['dimensions']),dtype='f')
 seen=[]
 for stage in ['pilot','rest']:
  ids=read(O/(stage+'_start.json'))['rows']
  f=O/(stage+'_'+b+'.npy')
  assert sha(f)==read(O/(stage+'.json'))[b]['sha256']
  x[ids]=np.load(f,allow_pickle=False)
  seen+=ids
 assert sorted(seen)==list(range(1000))
 return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
X={b:features(b) for b in blocks}
protocol=read(R/'results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json')
cases={c['id']:c for c in protocol['conditions']}
out={}
for p in read(R/'results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json')['cases']:
 cid=p['id']
 if not cid.startswith('FMD_'):continue
 src={Path(n).name:R/n for n in p['sources'] if n.endswith(('/models.joblib','/scores_predictions.json.gz','/selection_pretest.json'))}
 for f in src.values():assert sha(f)==p['sources'][str(f.relative_to(R))]
 with gzip.open(src['scores_predictions.json.gz'],'rt') as f:a=json.load(f)
 m=joblib.load(src['models.joblib'])
 c=cases[cid]; idx=c['test_indices']; assert idx==a['test_indices']
 choice=read(src['selection_pretest.json'])['selected']['selected']
 base=choice['cheap'];assert base in blocks and set(c['top4_blocks'])==set(blocks)
 stat={};pred={};scores={}
 for k in ('top4_direct',base):
  assert list(m[k].classes_)==a['class_order']
  x=np.concatenate([X[b][idx] for b in (c['top4_blocks'] if k=='top4_direct' else [base])],axis=1)
  y=m[k].decision_function(x);r=np.asarray(a['test_scores'][k]);assert y.shape==r.shape
  scores[k]=y;pred[k]=m[k].classes_[y.argmax(1)]
  stat[k]=dict(total=int(y.size),identical=int((y==r).sum()),max_abs=float(abs(y-r).max()),class_changes=int((pred[k]!=a['predictions'][k]).sum()))
 ordered=np.sort(scores[base],axis=1)
 mask=(ordered[:,-1]-ordered[:,-2])<=choice['threshold']
 cascade=np.where(mask,pred['top4_direct'],pred[base])
 stat['route_changes']=int((mask!=a['request_masks']['selected_cascade']).sum())
 stat['cascade_changes']=int((cascade!=a['predictions']['selected_cascade']).sum())
 out[cid]=stat
assert len(out)==5
print(out)
write(O/'verificacion.json',out)