"""Auditoría RGB FMD desde el orden de extracción original. Sin ajuste ni latencia."""
import os,sys,json,hashlib,fcntl,csv,gc
from pathlib import Path
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='2'
os.environ['HF_HUB_OFFLINE']='1'
O=Path(__file__).resolve().parent; R=O.parents[1]
sys.path.insert(0,str(R/'src'))
os.chdir(R)
M=R/'results/confirmatory/sample_manifests/FMD_reextract.csv'
F=R/'embeddings_confirmatory/FMD'
blocks=['siglip_base','eva02_base','dinov2','dinov2_large']
def read(p):return json.loads(p.read_text())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,obj):
 with p.open('x') as f:json.dump(obj,f,indent=2)
def main(mode):
 with M.open() as f:rows=list(csv.DictReader(f))
 assert len(rows)==1000 and all(int(v['row_id'])==i for i,v in enumerate(rows))
 paths=[v['path'] for v in rows]
 if mode=='prepare':
  files=[Path(__file__),M]+[R/'src'/n for n in ['reextract_confirmatory_embeddings.py','01_extract_features.py','extract_sota_2024.py']]
  for b in blocks:
   log=R/f'results/confirmatory/logs/reextract_FMD/{b}.json';meta=F/(b+'_metadata.json')
   r=read(log);s=read(meta)
   assert r['returncode']==0 and r['command'][-2:]==['--batch-size','16']
   assert s['manifest_sha256']==sha(M) and s['seed']==42 and s['embedding_sha256']==sha(F/(b+'.npy'))
   files+=[log,meta]
  hashes={str(p.resolve().relative_to(R)):sha(p) for p in files}
  write(O/'protocolo.json',dict(files=hashes,blocks=blocks,batch=16,seed=42,device='cuda',threads=2,pilot='rows 0-15 and 992-999, manifest order',extend='Only if every pilot vector equals its stored float32 vector. Then rows 16-991. No refit, no latency, no mixing with original cached features. Compare top4 and selected base scores and masks in original test order.'))
  return
 assert mode in ['pilot','rest']
 proto=read(O/'protocolo.json')
 for f,h in proto['files'].items():assert sha(R/f)==h
 ids=list(range(16))+list(range(992,1000))
 if mode=='rest':
  assert all(r['exact']==24 for r in read(O/'pilot.json').values())
  ids=list(range(16,992))
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import numpy as np,torch,reextract_confirmatory_embeddings as mod
  torch.set_num_threads(2)
  assert torch.cuda.is_available()
  for i in ids:assert sha(paths[i])==rows[i]['sha256']
  batch=[Path(paths[i]) for i in ids]
  legacy=mod.load_legacy_extractors()
  write(O/(mode+'_start.json'),dict(protocol=sha(O/'protocolo.json'),gpu=torch.cuda.get_device_name(),torch=torch.__version__,rows=ids))
  results={}
  for b in blocks:
   legacy.set_seed(42)
   if b in mod.SOTA_EXTRACTORS:
    sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=16
    model,transform,kind=sota.load_model_and_transform(b)
    a=sota.extract_embeddings(model,transform,batch,kind);del model
   else:
    model=legacy.get_extractor(b,device='cuda');a=model.extract(batch,batch_size=16);del model
   gc.collect();torch.cuda.empty_cache()
   orig=np.load(F/(b+'.npy'))[ids]
   assert a.shape==orig.shape and a.dtype==orig.dtype==np.float32 and np.isfinite(a).all()
   path=O/(mode+'_'+b+'.npy')
   with path.open('xb') as f:np.save(f,a)
   results[b]=dict(exact=int((orig==a).all(1).sum()),total=len(ids),max_abs=float(np.abs(orig-a).max()),sha256=sha(path))
   print(b,results[b],flush=True)
  write(O/(mode+'.json'),results)
if __name__=='__main__':main(sys.argv[1])