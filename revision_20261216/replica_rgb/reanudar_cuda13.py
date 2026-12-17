"""Control específico para el efecto de cuDNN sobre los cuatro bloques DTD. Nunca selecciona por exactitud de clases."""
from extraccion import *
o=D/'cu130';o.mkdir(exist_ok=True)
prev=D/'DTD'
p=read(prev/'protocol.json')
m=R/'results/confirmatory/sample_manifests/DTD.csv'
def main(mode):
 if mode=='prepare':
  save(o/'protocol.json',dict(freeze=sha(o/'freeze.txt'),parent=sha(prev/'protocol.json'),code=sha(__file__),blocks=list(p['plan']),cases=['default_cu130','no_tf32_cu130'],criterion='Compare every raw component to archive on preselected first and final batches. Compare to earlier control without changing inputs, weights, dtype, preprocessing, batch sizes or seed. No quality measurement, refit, or timing.',threads=2))
  return
 assert mode=='execute'
 spec=read(o/'protocol.json')
 assert spec['freeze']==sha(o/'freeze.txt') and spec['parent']==sha(prev/'protocol.json') and spec['code']==sha(D/'precision_cuda13.py')
 for path,h in p['files'].items():assert sha(R/path)==h
 with m.open() as f:rows=list(csv.DictReader(f))
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import numpy as np,torch,reextract_confirmatory_embeddings as mod
  torch.set_num_threads(2);assert torch.cuda.is_available() and torch.version.cuda=='13.0'
  legacy=mod.load_legacy_extractors()
  save(o/'resume.json',dict(code=sha(__file__),reason='Python 3.14 forkserver could not pickle dynamic module. Read SOTA batches on main process. Keep DINOv2 large outputs.',protocol=sha(o/'protocol.json'),torch=torch.__version__,gpu=torch.cuda.get_device_name(),cudnn=torch.backends.cudnn.version(),matmul=torch.get_float32_matmul_precision(),default_tf32=torch.backends.cudnn.allow_tf32))
  results={}
  for b in spec['blocks']:
   legacy.set_seed(42)
   size=p['plan'][b]['size']
   ids=read(prev/(b+'_pilot_start.json'))['ids']
   paths=[Path(rows[i]['source_path']) for i in ids]
   for i,path in zip(ids,paths):assert sha(path)==rows[i]['source_sha256']
   original=np.load(R/'embeddings/DTD'/(b+'.npy'),mmap_mode='r')[ids]
   assert sha(prev/f'{b}_pilot.npy')==read(prev/f'{b}_pilot.json')['sha256']
   baseline=np.load(prev/f'{b}_pilot.npy')
   if b=='dinov2_large':
    results[b]={}
    for case in spec['cases']:
     file=o/f'{b}_{case}.npy'
     assert sha(file) in (o/'ejecucion.log').read_text()
     a=np.load(file)
     results[b][case]=dict(n=len(a),identical=int(np.all(a==original,1).sum()),max_abs=float(abs(a-original).max()),vs_previous=float(abs(a-baseline).max()),sha256=sha(file))
    continue
   if b in mod.SOTA_EXTRACTORS:
    sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=size; sota.DataLoader=lambda *args,**kw: torch.utils.data.DataLoader(*args,**dict(kw,num_workers=0))
    model,transform,kind=sota.load_model_and_transform(b)
   else:model=legacy.get_extractor(b,device='cuda')
   results[b]={}
   for case in spec['cases']:
    torch.backends.cudnn.allow_tf32=(case=='default_cu130')
    torch.backends.cudnn.enabled=True
    a=sota.extract_embeddings(model,transform,paths,kind) if b in mod.SOTA_EXTRACTORS else model.extract(paths,batch_size=size)
    assert a.dtype==original.dtype and a.shape==original.shape and np.isfinite(a).all()
    file=o/f'{b}_{case}.npy'
    with file.open('xb') as f:np.save(f,a)
    results[b][case]=dict(n=len(a),identical=int(np.all(a==original,1).sum()),max_abs=float(abs(a-original).max()),vs_previous=float(abs(a-baseline).max()),sha256=sha(file))
    print(b,case,results[b][case],flush=True)
   torch.backends.cudnn.enabled=True;torch.backends.cudnn.allow_tf32=True
   del model;gc.collect();torch.cuda.empty_cache()
  save(o/'result.json',results)
if __name__=='__main__':main(sys.argv[1])