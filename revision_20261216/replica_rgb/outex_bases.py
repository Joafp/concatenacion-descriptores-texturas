"""Prueba de procedencia Outex con dos grupos históricos. No se ajustan modelos."""
from extraccion import *
O=D/'OutexBases';O.mkdir(exist_ok=True)
ds='Outex13Official1360';prior=D/ds
m=R/'results/extensions/outex13_official1360/sample_manifests/Outex13Official1360.csv'
with m.open() as f:rows=list(csv.DictReader(f))
assert len(rows)==1360 and all(int(row['row_id'])==i for i,row in enumerate(rows))
ref=R/'embeddings_extensions'/ds
missing=[991,1034,1137,1302,1329]
old=[i for i in range(len(rows)) if i not in missing]
assert old[-3:]==[1357,1358,1359]
cid=ds+'_svm_s42_f0'
c=next(c for c in read(E)['conditions'] if c['id']==cid)
test=set(c['test_indices'])
def split(b):
 if b==B:
  done=read(prior/f'{b}_pilot_start.json')['ids']
  assert read(prior/f'{b}_pilot.json')['max_abs']==0
  remain=[i for i in range(1360) if i not in done and any(j in test for j in range(i//16*16,i//16*16+16))]
  return done,remain
 pilot=old[:8]+old[-3:]+missing
 batches=[old[i:i+8] for i in range(8,len(old)-3,8)]
 remain=[i for group in batches if test.intersection(group) for i in group]
 assert set(pilot).isdisjoint(remain) and test<=set(pilot+remain)
 return pilot,remain
def main(mode):
 blocks=['resnet50','convnext_v2_t','siglip_base']
 assert set(blocks)==set(c['cheap_candidates'])-{B}
 if mode=='prepare':
  paths=[Path(__file__),E,P,m,prior/'protocol.json',R/'src/01_extract_features.py',R/'src/extract_beitv2_extension.py']+[ref/f'{b}.npy' for b in blocks]
  save(O/'protocol.json',dict(dataset=ds,conditions={cid:blocks},files={str(f.relative_to(R)):sha(f) for f in paths},criterion='Auxiliary blocks 1355 in order excluding five, batch 8 and the last three separately. Five restored IDs in a single batch. Extend only if all exact.',missing=missing,plan={b:dict(pilot=split(b)[0],rest=split(b)[1]) for b in blocks}))
  return
 assert mode in ['pilot','rest']
 spec=read(O/'protocol.json')
 for p,h in spec['files'].items():assert sha(R/p)==h
 if mode=='rest':assert all(read(O/(b+'_pilot.json'))['max_abs']==0 for b in blocks)
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import numpy as np,torch,reextract_confirmatory_embeddings as mod
  torch.set_num_threads(2);assert torch.cuda.is_available()
  legacy=mod.load_legacy_extractors()
  for b in blocks:
   ids=spec['plan'][b][mode]; paths=[Path(rows[i]['path']) for i in ids]
   assert all(sha(path)==rows[i]['source_sha256'] for i,path in zip(ids,paths))
   inherited=b==B and mode=='pilot'
   save(O/f'{b}_{mode}_start.json',dict(ids=ids,protocol=sha(O/'protocol.json'),torch=torch.__version__,gpu=torch.cuda.get_device_name(),inherited=inherited))
   if inherited:
    f=prior/f'{b}_pilot.npy'
    assert sha(f)==read(prior/f'{b}_pilot.json')['sha256']
    a=np.load(f)
   else:
    legacy.set_seed(42)
    if b=='siglip_base':
     sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=8
     model,transform,kind=sota.load_model_and_transform(b)
     def extract(batch):return sota.extract_embeddings(model,transform,batch,kind)
    else:
     def extract(batch):return model.extract(batch,8)
     model=legacy.TimmExtractor(read(ref/'beitv2_extension_metadata.json')['model'],device='cuda') if b==B else legacy.get_extractor(b,device='cuda')
    if mode=='pilot':
     a=np.concatenate([extract(paths[:11]),extract(paths[11:])])
    else:a=extract(paths)
    del model;gc.collect();torch.cuda.empty_cache()
   orig=np.load(ref/f'{b}.npy',mmap_mode='r')[ids]
   assert a.shape==orig.shape and a.dtype==orig.dtype==np.float32 and np.isfinite(a).all()
   path=O/f'{b}_{mode}.npy'
   with path.open('xb') as f:np.save(f,a)
   result=dict(n=len(ids),identical=int(np.all(a==orig,axis=1).sum()),max_abs=float(abs(a-orig).max()),sha256=sha(path))
   save(O/f'{b}_{mode}.json',result);print(b,result,flush=True)
if __name__=='__main__':main(sys.argv[1])