from bases import *
ds='DTD'
o=D/'DtdCNN';o.mkdir(exist_ok=True)
spec=read(root/'DTD.json')
m=R/'results'/mans[-1]
with m.open() as f:rows=list(csv.DictReader(f))
files=[Path(__file__),root/'DTD.json',m]
names=['convnext_v2_t','resnet50']
for name in names:
 files.extend(root/f'DTD_{name}_pilot.{ext}' for ext in ['start','json','npy'])
if sys.argv[1]=='prepare':
 save(o/'protocol.json',dict(batch=32,reason='Both size 16 pilots failed, with 8 matching rows. Verify the final eight and retain them. Test the first 32 at size 32, extend only on complete equality.',files={str(f.relative_to(R)):sha(f) for f in files}))
 sys.exit()
for f,h in read(o/'protocol.json')['files'].items():assert sha(R/f)==h
with (R/'results/analysis/gpu.lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 import torch,numpy as np,reextract_confirmatory_embeddings as mod
 torch.set_num_threads(2);assert torch.version.cuda=='13.0'
 legacy=mod.load_legacy_extractors()
 for b in names:
  ref=R/f'embeddings/DTD/{b}.npy'
  assert sha(ref)==spec['plan'][b]['sha']
  r=np.load(ref);end=np.load(root/f'DTD_{b}_pilot.npy')[-8:]
  assert read(root/f'DTD_{b}_pilot.start')['rows'][-8:]==list(range(5632,5640)) and np.array_equal(end,r[-8:])
  legacy.set_seed(42);model=legacy.get_extractor(b,device='cuda')
  for phase,ids in [('pilot',list(range(32))),('rest',list(range(32,5632)))]:
   paths=[Path(rows[i].get('source_path') or rows[i]['path']) for i in ids]
   for i,p in zip(ids,paths):assert int(rows[i]['row_id'])==i and sha(p)==(rows[i].get('source_sha256') or rows[i]['sha256'])
   k=o/f'{b}_{phase}'
   save(k.with_suffix('.start'),dict(ids=ids,protocol=sha(o/'protocol.json')))
   a=model.extract(paths,batch_size=32)
   assert a.shape==r[ids].shape
   with k.with_suffix('.npy').open('xb') as f:np.save(f,a)
   stat=dict(max_abs=float(abs(a-r[ids]).max()),exact=int((a==r[ids]).all(1).sum()),sha256=sha(k.with_suffix('.npy')))
   save(k.with_suffix('.json'),stat);print(b,phase,stat,flush=True)
   if stat['max_abs']:break
  del model;gc.collect();torch.cuda.empty_cache()