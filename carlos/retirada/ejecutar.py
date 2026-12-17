"""Usar desde la raíz del archivo local de experimentos, en el entorno confirmatorio."""
from pathlib import Path
import os,fcntl,json,hashlib,sys,traceback,gzip,csv,warnings
for name in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[name]='2'
D=Path(__file__).resolve().parent
OUT=Path('results/analysis/e1_bloques_20261217_v1')
lock=open('results/analysis/gpu.lock','a')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
import numpy as np, sklearn,joblib
from sklearn.svm import LinearSVC
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
assert (sklearn.__version__,np.__version__)==('1.9.0','2.4.4')
exec((D/'pre.py').read_text())
assert len(rows)==27 and len(hashes)==114
for p,h in hashes.items():
 if p.endswith('.npy'):assert src[p]['sha256']==h
def matrix(c):
 y=None;parts=[]
 for block in c['top4_blocks']:
  path=Path(c['embedding_directory'])
  raw=np.load(path/(block+'_labels.npy'),allow_pickle=False)
  mapping={}
  labels=np.array([mapping.setdefault(str(z),len(mapping)) for z in raw],dtype=np.int64)
  assert y is None or np.array_equal(y,labels)
  y=labels
  a=np.asarray(np.load(path/(block+'.npy'),allow_pickle=False),dtype=np.float32)
  assert np.isfinite(a).all()
  parts.append(a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12))
 return parts,y
def write(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
for p in [D/'plan.json',D/'ejecutar.py',D/'pre.py',parent,A/'e1_conditions.csv']:hashes[str(p)]=sha(p)
def inputs(c):
 p=Path(c['source_folder']);cfg=conds[c['id']]
 z=json.load(gzip.open(p/'scores_predictions.json.gz'))
 parts,y=matrix(cfg)
 tr,te=map(np.array,(cfg['train_indices'],cfg['test_indices']))
 assert len(set(tr)&set(te))==0 and np.array_equal(te,z['test_indices']) and np.array_equal(y[te],z['y_true'])
 model=joblib.load(p/'models.joblib')['top4_direct']
 assert isinstance(model,LinearSVC) and model.C==1 and model.class_weight=='balanced'
 x=np.concatenate([m[te] for m in parts],axis=1)
 scores=model.decision_function(x)
 assert np.array_equal(model.classes_[np.argmax(scores,axis=1)],z['predictions']['top4_direct'])
 return cfg,parts,y,tr,te,model,z
def run():
 output=[];fits=0
 for row in rows:
  cfg,parts,y,tr,te,model,z=inputs(row)
  blocks=cfg['top4_blocks'];base=z['predictions']['top4_direct']
  entry=dict(id=row['id'],dataset=row['dataset'],blocks=blocks,indices=te.tolist(),truth=y[te].tolist(),direct=base,masked=[],refit=[])
  for j in range(4):
   x=np.concatenate([v[te] if k!=j else np.zeros_like(v[te]) for k,v in enumerate(parts)],axis=1)
   entry['masked'].append(model.predict(x).tolist())
  if cfg['dataset']=='Outex13Official1360':
   for j in range(4):
    x=np.concatenate([v for k,v in enumerate(parts) if k!=j],axis=1)
    head=LinearSVC(C=1.0,class_weight='balanced',random_state=42,dual='auto',max_iter=10000)
    fits+=1
    with warnings.catch_warnings():
     warnings.simplefilter('error',ConvergenceWarning)
     head.fit(x[tr],y[tr])
    entry['refit'].append(head.predict(x[te]).tolist())
  output.append(entry)
  print('OK',row['id'],flush=True)
 assert fits==4 and len(output)==27 and sum(len(x['truth']) for x in output)==31984
 with gzip.GzipFile(filename=str(OUT/'predicciones.json.gz'),mode='wb',mtime=0) as f:f.write(json.dumps(output,separators=(',',':')).encode())
 write(OUT/'estado.json',dict(estado='completo',condiciones=len(output),ajustes=fits,intervenciones=108,predicciones_sha256=sha(OUT/'predicciones.json.gz')))
OUT.mkdir(exist_ok=False)
write(OUT/'fuentes.json',hashes)
try:
 with threadpool_limits(limits=2):run()
except Exception as ex:
 write(OUT/'estado.json',dict(estado='requires_review',error=repr(ex)))
 raise