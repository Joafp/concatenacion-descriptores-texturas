from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import torch,numpy as np,hashlib,json,csv
ROOT=Path(__file__).resolve().parents[2]
torch.set_num_threads(1)
torch.manual_seed(42)
w=torch.empty(768,768).normal_(0,.02)
assert hashlib.sha256(w.numpy().tobytes()).hexdigest()=='aaa18f1cff2ed7d352282aac3635dc49b101d10fe2f3e4a42b95eb3be1f00fde'
m=ROOT/'results/analysis/consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv'
with m.open() as f:
 q=[json.loads(((ROOT/r['calls_csv']).parent.parent/'quality/status.json').read_text()) for r in csv.DictReader(f) if r['dataset']=='SoilOriginal' and r['classifier']=='svm' and r['seed']=='42' and r['outer_fold'] in ('1','4')]
ix=sorted(set.intersection(*(set(v['training_indices']) for v in q)))
assert len(q)==2 and len(ix)==684 and all(not set(ix)&set(v['external_indices']) for v in q)
y,x=[np.load(ROOT/d/'vit_b16.npy')[ix].astype(float) for d in ('embeddings_extensions/SoilOriginal','results/analysis/independiente_rgb_20261216_soil_v1')]
z=np.linalg.solve(w.numpy().astype(float),np.arctanh(x).T).T
def probe(a):
 A=np.linalg.lstsq(z,np.arctanh(a),rcond=1e-4)[0].T
 print('std',A.std(),'kurtosis',np.mean((A/A.std())**4))
 return A
if __name__=='__main__':
 A=probe(y)
 B=probe(x)
 v=np.stack([A.ravel()[:768],B.ravel()[:768]]).astype('f')
 v/=np.linalg.norm(v,axis=1)[:,None]
 g=torch.Generator()
 best=np.full(2,-1.)
 seeds=np.zeros(2,int)
 for i in range(100001):
  a=torch.randn(768,generator=g.manual_seed(i)).numpy()
  score=v@a/np.linalg.norm(a)
  seeds[score>best]=i
  best=np.maximum(score,best)
 print(best,seeds)
 report=dict(train=len(ix),normal_cpu_seeds=[0,100000],peak=best.tolist(),seed=seeds.tolist(),order=['historical','control'],std=float(A.std()),kurtosis=float(np.mean((A/A.std())**4)))
 assert seeds[1]==42 and best[1]>.8
 Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
