"""Diagnóstico algebraico interno por pliegue. Sin imágenes ni predicciones de clase."""
from identificar import ROOT,Path,np,csv,json,hashlib,q,w
man=ROOT/'results/extensions/soil_original/sample_manifests/SoilOriginal.csv'
d=ROOT/'results/analysis/independiente_rgb_20261216_soil_v1'
receipt=json.loads((d/'receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=ROOT/'embeddings_extensions/SoilOriginal/vit_b16.npy'
assert sha(p)=='5a7e6560a4ad6eed6c5fe1c3d5aac883d8fd8232999530d4fc6eb0440c748a9a'
assert sha(man)==receipt['manifest_sha256'] and sha(d/'vit_b16.npy')==receipt['vit_sha256']
with man.open() as f:rows=list(csv.DictReader(f))
assert all(int(v['row_id'])==i for i,v in enumerate(rows))
report={}
for v in q:
 t=sorted(v['training_indices'])
 assert len(t)==912 and not set(t)&set(v['external_indices'])
 group=lambda i: rows[i]['group']
 groups=sorted(set(map(group,t)))
 rng=np.random.default_rng(42)
 rng.shuffle(groups)
 valid=set(groups[:len(groups)//12])
 idx=[i for i in t if group(i) not in valid]
 n=len(idx)
 idx.extend(i for i in t if group(i) in valid)
 assert n>768 and set(idx)==set(t)
 a=np.load(d/'vit_b16.npy')[idx].astype(float)
 y=np.load(p)[idx].astype(float)
 z=np.linalg.solve(w.numpy().astype(float),np.arctanh(a).T).T
 Z=np.column_stack((z,np.ones(len(z))))
 coef,_,rank,_=np.linalg.lstsq(Z[:n],np.arctanh(y[:n]),rcond=1e-6)
 pred=np.tanh(Z[n:]@coef)
 target=y[n:]
 err=np.abs(pred-target)
 cos=np.sum(pred*target,axis=1)/(np.linalg.norm(pred,axis=1)*np.linalg.norm(target,axis=1))

 with (ROOT/'results/analysis/consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv').open() as f:
  key=next(r['outer_fold'] for r in csv.DictReader(f) if r['dataset']=='SoilOriginal' and r['classifier']=='svm' and r['seed']=='42' and r['outer_fold'] in ('1','4') and json.loads(((ROOT/r['calls_csv']).parent.parent/'quality/status.json').read_text())==v)
 report[key]=dict(fit=n,holdout=len(cos),rank=int(rank),min_cos=float(cos.min()),median_cos=float(np.median(cos)),max_abs=float(err.max()),exact_vectors=int(np.all(pred.astype('f')==target,axis=1).sum()),groups_held_out=sorted(valid))
 print(key,{k:v for k,v in report[key].items() if k!='groups_held_out'})
assert set(report)=={'1','4'}
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
