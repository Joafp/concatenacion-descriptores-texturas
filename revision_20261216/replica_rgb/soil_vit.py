from bases import *
s=D.parent/'semilla_soil';o=D/'SoilVit';o.mkdir(exist_ok=True)
ds='SoilOriginal';b='eva02_base'
ref=R/'embeddings_extensions'/ds
m=R/'results'/mans[1]
with m.open() as f:rows=list(csv.DictReader(f))
files=[m,P,E,Path(__file__),s/'resultado.json',s/'protocolo.json',D/'soil_scores.py',ref/'vit_b16.npy',ref/(b+'.npy')]
for folder in ('cls_soil','cls_f4'):
 files.extend(D.parent/folder/f for f in ('cls.npy','rows.csv','aproximacion.npz'))
hits=read(s/'resultado.json')
assert len(hits)==2 and len({h['seed'] for h in hits.values()})==1
seed=hits['cls_soil']['seed']
ids=sorted(set(range(1140))-set(i for a,_,_ in prev(ds,b) for i in a))
assert len(ids)==8 and ids==list(range(ids[0],ids[0]+8)) and ids[0]%8==0
if sys.argv[1]=='prepare':
 save(o/'protocol.json',dict(seed=seed,extra_eva=ids,criterion='Check generated weights and zero bias, exact held-out training controls per fold, then all 1140 original rows at batch 16. Fill missing EVA batch only. Compare frozen E1 scores and masks exactly.',files={str(f.relative_to(R)):sha(f) for f in files}))
 sys.exit()
spec=read(o/'protocol.json')
assert seed==spec['seed'] and ids==spec['extra_eva']
for f,h in spec['files'].items():assert sha(R/f)==h
assert sha(ref/'vit_b16.npy')=='5a7e6560a4ad6eed6c5fe1c3d5aac883d8fd8232999530d4fc6eb0440c748a9a'
with (R/'results/analysis/gpu.lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 import reextract_confirmatory_embeddings as mod,numpy as np,torch,hashlib
 torch.set_num_threads(2)
 assert torch.version.cuda=='12.6'
 legacy=mod.load_legacy_extractors();legacy.set_seed(seed)
 model=legacy.get_extractor('vit_b16',device='cuda')
 pool=model.model.pooler
 w=pool.dense.weight.detach().cpu().numpy();bias=pool.dense.bias.detach().cpu().numpy()
 assert np.all(bias==0) and all(hashlib.sha256(w.tobytes()).hexdigest()==v['weight_sha256'] for v in hits.values())
 with (o/'pooler.npz').open('xb') as f:np.savez(f,weight=w,bias=bias)
 target=np.load(ref/'vit_b16.npy')
 checks={}
 for folder in hits:
  t=D.parent/folder
  with (t/'rows.csv').open() as f:ind=np.array([int(v['row_id']) for v in csv.DictReader(f)])
  keep=~np.isin(ind,np.load(t/'aproximacion.npz')['fit_indices'])
  assert keep.sum()==(72 if folder=='cls_soil' else 73)
  x=torch.from_numpy(np.load(t/'cls.npy')).cuda()
  with torch.no_grad():a=torch.cat([pool(z[:,None,:]) for z in x.split(16)]).cpu().numpy()
  delta=abs(a[keep]-target[ind[keep]])
  checks[folder]=dict(n=len(delta),exact=int((delta==0).all(1).sum()),max_abs=float(delta.max()))
 print(checks,flush=True);save(o/'internal.json',checks)
 assert all(v['max_abs']==0 for v in checks.values())
 paths=[Path(v['source_path']) for v in rows]
 for i,p in enumerate(paths):assert int(rows[i]['row_id'])==i and sha(p)==rows[i]['source_sha256']
 def audit(name,a,r,indices):
  assert a.shape==r.shape and a.dtype==r.dtype==np.float32
  f=o/(name+'.npy')
  with f.open('xb') as h:np.save(h,a)
  stat=dict(n=len(a),exact=int((a==r).all(1).sum()),max_abs=float(abs(a-r).max()),sha256=sha(f),ids=indices,protocol=sha(o/'protocol.json'))
  print(name,stat['exact'],stat['max_abs'],flush=True)
  save(o/(name+'.json'),stat);assert np.array_equal(a,r)
 audit('vit_b16',model.extract(paths,batch_size=16),target,list(range(1140)))
 del model,pool;gc.collect();torch.cuda.empty_cache()
 legacy.set_seed(42)
 sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=8
 model,transform,kind=sota.load_model_and_transform(b)
 audit(b,sota.extract_embeddings(model,transform,[paths[i] for i in ids],kind),np.load(ref/(b+'.npy'))[ids],ids)