"""Contraste algebraico de vectores registrados. Sin ajuste, extracción ni uso de etiquetas."""
from diagnosticar import ROOT,HERE,read,sha,np,l2,json,joblib,gzip,threadpool_limits
out={}
base=ROOT/'results/analysis/independiente_rgb_20261216_v1'
cases={c['id']:c for c in read(ROOT/'results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json')['conditions']}
with threadpool_limits(limits=1):
 for p in read(ROOT/'results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json')['cases']:
  cid=p['id']; c=cases[cid]; d=base/cid
  files={PathName:ROOT/PathName for PathName in p['sources'] if PathName.endswith(('/models.joblib','/scores_predictions.json.gz'))}
  assert len(files)==2 and all(sha(f)==p['sources'][k] for k,f in files.items())
  model=joblib.load(next(f for f in files.values() if f.suffix=='.joblib'))['top4_direct']
  with gzip.open(next(f for f in files.values() if f.suffix=='.gz'),'rt') as f:archive=json.load(f)
  positions=np.linspace(0,len(c['test_indices'])-1,16,dtype=int)
  idx=np.asarray(c['test_indices'])[positions]
  blocks=c['top4_blocks']; actual={b:[] for b in blocks}; scores=[]
  for j,i in zip(positions,idx):
   commit=read(d/'commits'/f'{j}.json')
   assert commit['row_id']==i and commit['position']==j
   pair=d/'journal'/str(j)
   for file in ('direct_features.npz','direct.json'): assert sha(pair/file)==commit['sha256'][file]
   with np.load(pair/'direct_features.npz') as f:
    for b in blocks:actual[b].append(f[b].reshape(-1))
   scores.append(read(pair/'direct.json')['result']['top_scores'])
  stat={}; k=0; delta=0
  for b in blocks:
   original=np.load(ROOT/c['embedding_directory']/(b+'.npy'),mmap_mode='r')[idx]
   current=np.stack(actual[b]).astype('f')
   old=l2(original); new=l2(current)
   unit=np.stack([r/max(float(np.linalg.norm(r)),1e-12) for r in current])
   weight=model.coef_[:,k:k+old.shape[1]]; k+=old.shape[1]
   diff=(unit.astype(float)-old)@weight.T; delta=delta+diff
   stat[b]=dict(raw_exact=int(np.all(original==current,axis=1).sum()),l2_exact=int(np.all(old==new,axis=1).sum()),max_delta_score=float(abs(diff).max()),max_normalization_effect=float(abs((unit.astype(float)-new)@weight.T).max()))
  changed=cid in ('SoilOriginal_svm_s42_f1','SoilOriginal_svm_s42_f4')
  assert k==model.coef_.shape[1]
  observed=np.array(scores)-np.array(archive['test_scores']['top4_direct'])[positions]
  out[cid]=dict(blocks=stat,head_changed=changed,residual=None if changed else float(abs(observed-delta).max()),max_observed=float(abs(observed).max()))
assert len(out)==27
print(max(v['residual'] for v in out.values() if not v['head_changed']))
print(sum(b['raw_exact'] for v in out.values() for b in v['blocks'].values()))
(HERE/'bloques.json').write_text(json.dumps(out,indent=2))
