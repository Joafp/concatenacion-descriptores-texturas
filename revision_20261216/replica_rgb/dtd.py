"""Validación de los lotes restantes de DTD con el candidato cu130. No reextraer los lotes piloto."""
from extraccion import *
base=D/'cu130'
orig=D/'DTD'
o=D/'DtdHist';o.mkdir(exist_ok=True)
m=R/'results/confirmatory/sample_manifests/DTD.csv'
def main(mode):
 spec=read(orig/'protocol.json')
 info=read(base/'result.json')
 if mode=='prepare':
  assert all(v['default_cu130']['max_abs']==0 for v in info.values())
  files=[Path(__file__),base/'result.json',base/'resume.json',base/'protocol.json',base/'start.json',base/'freeze.txt',orig/'protocol.json',D/'reanudar_cuda13.py',D/'precision_cuda13.py']
  extra={str(f.relative_to(R)):sha(f) for f in files}
  spec['files'].update(extra)
  spec['criterion']='All 5640 rows. Keep verified first and last batches from cu130 default. Compare full top4 and chosen base with zero threshold using original SVM and order of held-out rows.'
  for b,plan in spec['plan'].items():
   n=(5640+plan['size']-1)//plan['size']
   plan['rest']=list(range(1,n-1))
   assert plan['pilot']==[0,n-1]
  save(o/'protocol.json',spec);return
 assert mode=='execute'
 p=read(o/'protocol.json')
 for f,h in p['files'].items():assert sha(R/f)==h
 with m.open() as f:rows=list(csv.DictReader(f))
 assert len(rows)==5640
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import numpy as np,torch,reextract_confirmatory_embeddings as mod
  torch.set_num_threads(2)
  start=read(base/'start.json')
  assert torch.cuda.is_available() and torch.__version__==start['torch'] and torch.backends.cudnn.version()==start['cudnn'] and torch.backends.cudnn.allow_tf32 and torch.get_float32_matmul_precision()==start['matmul']
  legacy=mod.load_legacy_extractors()
  for b in ['siglip_base','eva02_base','dinov2','dinov2_large']:
   size=p['plan'][b]['size']; legacy.set_seed(42)
   for stage in ['pilot','rest']:
    ids=[i for j in p['plan'][b][stage] for i in range(j*size,min(len(rows),(j+1)*size))]
    paths=[Path(rows[i]['source_path']) for i in ids]
    for i,path in zip(ids,paths):assert int(rows[i]['row_id'])==i and sha(path)==rows[i]['source_sha256']
    save(o/f'{b}_{stage}_start.json',dict(protocol=sha(o/'protocol.json'),ids=ids,from_pilot=stage=='pilot'))
    if stage=='pilot':
     file=base/f'{b}_default_cu130.npy'
     assert sha(file)==info[b]['default_cu130']['sha256'] and ids==read(orig/f'{b}_pilot_start.json')['ids']
     a=np.load(file)
    else:
     if b in mod.SOTA_EXTRACTORS:
      sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=size
      sota.DataLoader=lambda *args,**kw:torch.utils.data.DataLoader(*args,**dict(kw,num_workers=0))
      model,transform,kind=sota.load_model_and_transform(b)
      a=sota.extract_embeddings(model,transform,paths,kind)
     else:
      model=legacy.get_extractor(b,device='cuda')
      a=model.extract(paths,batch_size=size)
     del model;gc.collect();torch.cuda.empty_cache()
    ref=np.load(R/'embeddings/DTD'/f'{b}.npy',mmap_mode='r')[ids]
    assert a.shape==ref.shape and a.dtype==ref.dtype==np.float32 and np.isfinite(a).all()
    dest=o/f'{b}_{stage}.npy'
    with dest.open('xb') as f:np.save(f,a)
    result=dict(n=len(ids),identical=int(np.all(a==ref,axis=1).sum()),max_abs=float(abs(a-ref).max()),sha256=sha(dest))
    save(o/f'{b}_{stage}.json',result);print(b,stage,result,flush=True)
if __name__=='__main__':main(sys.argv[1])