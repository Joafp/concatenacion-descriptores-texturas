"""Verificación post hoc de las rutas seleccionadas, sin ajuste ni medición de tiempos."""
import csv,fcntl,gc,hashlib,json,os,sys
from pathlib import Path
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='2'
os.environ['HF_HUB_OFFLINE']='1'
D=Path(__file__).resolve().parent; R=D.parents[1]
os.chdir(R);sys.path.insert(0,str(R/'src'))
def read(f):return Path(f).read_text() and json.loads(Path(f).read_text())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,obj):
 with p.open('x') as f:json.dump(obj,f,indent=2)
E=R/'results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json'
P=R/'results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json'
B='beitv2_base_final'
def run(ds,mode):
 cfg={'Outex13Official1360':('extensions/outex13_official1360/sample_manifests/Outex13Official1360.csv',1360,1),'KTHTIPS2b':('extensions/kth_tips2b/sample_manifests/KTHTIPS2b.csv',4752,4),'DTD':('confirmatory/sample_manifests/DTD.csv',5640,10)}
 name,nrows,ncases=cfg[ds];cu=False
 o=D/ds;o.mkdir(exist_ok=True)
 m=R/'results'/name
 def batch_size(b):return 32 if b in ['siglip_base','eva02_base'] else 16
 with m.open() as f: rows=list(csv.DictReader(f))
 n=len(rows);assert n==nrows
 files=[Path(__file__),m,E,P]+[R/'src'/p for p in ['reextract_confirmatory_embeddings.py','extract_sota_2024.py','01_extract_features.py','extract_beitv2_extension.py']]
 cases={c['id']:c for c in read(E)['conditions'] if c['id'].startswith(ds+'_svm_s42_') and (cu or 'vit_b16' not in c['top4_blocks'])}
 assert len(cases)==ncases
 ref=R/next(iter(cases.values()))['embedding_directory']
 need={}; blocks={}
 for case in read(P)['cases']:
  cid=case['id']
  if cid not in cases:continue
  s=next(k for k in case['sources'] if k.endswith('/selection_pretest.json'))
  assert sha(s)==case['sources'][s]
  base=read(s)['selected']['selected']['cheap']
  need[cid]=list(dict.fromkeys(cases[cid]['top4_blocks']+[base]))
  for b in need[cid]:
   size=batch_size(b)
   blocks.setdefault(b,set()).update(i//size for i in cases[cid]['test_indices'])
 if mode=='prepare':
  plan={}
  for b,batches in blocks.items():
   size=batch_size(b)
   files.append(ref/(b+'.npy'))
   plan[b]=dict(size=size,pilot=sorted({min(batches),max(batches)}),rest=sorted(batches-{min(batches),max(batches)}))
  save(o/'protocol.json',dict(dataset=ds,plan=plan,conditions=need,files={str(f.relative_to(R)):sha(f) for f in files},criterion='Exact float32 for all pilot rows of each required block before extending a condition. Only batches covering held-out rows. Compare selected SVM scores, classes and route, never refit.',threads=2))
  return
 assert mode in ('pilot','rest')
 spec=read(o/'protocol.json')
 assert spec['conditions']==need
 for f,h in spec['files'].items():assert sha(f)==h
 allowed=set(blocks)
 if mode=='rest':
  passed={b for b in blocks if read(o/(b+'_pilot.json'))['max_abs']==0}
  allowed=set().union(*(set(bs) for bs in need.values() if set(bs)<=passed))
  assert allowed,'No complete eligible condition'
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import numpy as np,torch,reextract_confirmatory_embeddings as mod
  torch.set_num_threads(2);assert torch.cuda.is_available()
  legacy=mod.load_legacy_extractors()
  for b in sorted(allowed,key=lambda k:(k=='dinov2_large',k)):
   plan=spec['plan'][b]; size=plan['size']
   if mode=='rest':
    required=set()
    for cid,bs in need.items():
     if b in bs and set(bs)<=passed:required.update(i//size for i in cases[cid]['test_indices'])
    plan[mode]=[j for j in plan[mode] if j in required]
   ids=[i for j in plan[mode] for i in range(j*size,min(n,(j+1)*size))]
   paths=[Path(rows[i]['path' if ds=='Outex13Official1360' else 'source_path']) for i in ids]
   assert all(int(rows[i]['row_id'])==i and sha(p)==rows[i]['sha256' if cu else 'source_sha256'] for i,p in zip(ids,paths))
   save(o/f'{b}_{mode}_start.json',dict(ids=ids,protocol=sha(o/'protocol.json'),torch=torch.__version__,gpu=torch.cuda.get_device_name()))
   legacy.set_seed(42)
   if b in mod.SOTA_EXTRACTORS:
    sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=size
    model,transform,kind=sota.load_model_and_transform(b)
    arr=sota.extract_embeddings(model,transform,paths,kind)
   else:
    model=legacy.TimmExtractor(read(ref/'beitv2_extension_metadata.json')['model'],device='cuda') if b==B else legacy.get_extractor(b,device='cuda')
    arr=model.extract(paths,batch_size=size)
   del model;gc.collect();torch.cuda.empty_cache()
   orig=np.load(ref/(b+'.npy'),mmap_mode='r')[ids]
   assert arr.dtype==orig.dtype==np.float32 and arr.shape==orig.shape and np.isfinite(arr).all()
   path=o/f'{b}_{mode}.npy'
   with path.open('xb') as f:np.save(f,arr)
   result=dict(n=len(ids),identical=int(np.all(arr==orig,1).sum()),max_abs=float(abs(arr-orig).max()),sha256=sha(path))
   save(o/f'{b}_{mode}.json',result);print(b,result,flush=True)
if __name__=='__main__':run(*sys.argv[1:])