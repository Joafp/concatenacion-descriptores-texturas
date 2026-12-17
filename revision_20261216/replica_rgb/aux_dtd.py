"""Control de cabezas originales adicionales. Complementa sin repetir lotes de las rutas elegidas."""
from extraccion import os,D,R,read,sha,save,E,P,B,Path,sys,fcntl,csv,gc
from collections import defaultdict
root=D/'bases';root.mkdir(exist_ok=True)
dslist=['FMD','SoilOriginal','CUReT','KTHTIPS2b','Outex13Official1360','DTD']
mans=['confirmatory/sample_manifests/FMD_reextract.csv','extensions/soil_original/sample_manifests/SoilOriginal.csv','confirmatory/sample_manifests/CUReT.csv','extensions/kth_tips2b/sample_manifests/KTHTIPS2b.csv','extensions/outex13_official1360/sample_manifests/Outex13Official1360.csv','confirmatory/sample_manifests/DTD.csv']
def folder(ds):return D.parent/'fmd_rgb' if ds=='FMD' else D/ds
def prev(ds,b):
 d=folder(ds)
 for st in ('pilot','rest'):
  if ds=='FMD':
   a=read(d/f'{st}.json')
   if b not in a:continue
   ids=read(d/f'{st}_start.json')['rows'];f=d/f'{st}_{b}.npy';info=a[b]
  else:
   if not (d/f'{b}_{st}.json').exists():continue
   ids=read(d/f'{b}_{st}_start.json')['ids'];f=d/f'{b}_{st}.npy';info=read(d/f'{b}_{st}.json')
  assert sha(f)==info['sha256']
  yield ids,f,info
def protocol(ds):
 d=folder(ds)
 m=R/'results'/mans[dslist.index(ds)]
 with m.open() as f:rows=list(csv.DictReader(f))
 wanted=defaultdict(set);cases={c['id']:c for c in read(E)['conditions'] if c['id'].startswith(ds+'_svm_s42_')}
 for c in cases.values():
  for b in c['cheap_candidates']:wanted[b].update(c['test_indices'])
 ref=R/next(iter(cases.values()))['embedding_directory']
 plan={}
 for b,idx in sorted(wanted.items()):
  size=16
  if b!=B and ds=='SoilOriginal':size=8
  if b=='siglip_base' and ds in ('DTD','Outex13Official1360'):size=32
  existing=set();passed=True
  for ids,f,info in prev(ds,b):
   assert not existing.intersection(ids)
   existing.update(ids);passed=passed and info['max_abs']==0
  if not passed:continue
  missing=sorted({i//size for i in idx-existing})
  if not missing:continue
  ids=[i for j in missing for i in range(j*size,min(len(rows),(j+1)*size))]
  assert not existing.intersection(ids)
  pilot=sorted({missing[0],missing[-1]}) if not existing else []
  plan[b]=dict(size=size,pilot=pilot,rest=sorted(set(missing)-set(pilot)),sha=sha(ref/(b+'.npy')))
 return plan,rows,m,ref
def prepare(ds):
 plan,rows,m,ref=protocol(ds)
 files=[m,E,P,Path(__file__),R/'src/01_extract_features.py',R/'src/reextract_confirmatory_embeddings.py',R/'src/extract_sota_2024.py']
 save(root/(ds+'.json'),dict(plan=plan,manifest=str(m.relative_to(R)),files={str(f.relative_to(R)):sha(f) for f in files},seed=42,criterion='Exact raw equality for new pilots; no repeat for prior RGB blocks; complete only batches required for remaining SVM candidates; do not use cached features for classification.'))
 print(ds,[(k,len(v['rest']),len(v['pilot'])) for k,v in plan.items()])
def execute(ds):
 spec=read(root/(ds+'.json'));plan,rows,m,ref=protocol(ds)
 assert spec['plan']==plan
 for f,h in spec['files'].items():assert sha(R/f)==h
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  import reextract_confirmatory_embeddings as mod,numpy as np,torch
  torch.set_num_threads(2);assert torch.cuda.is_available()
  legacy=mod.load_legacy_extractors()
  for b,t in plan.items():
   assert torch.version.cuda in ('12.6','13.0')
   if (b==B)!=(torch.version.cuda=='12.6'):continue
   size=t['size'];legacy.set_seed(42)
   if b in mod.SOTA_EXTRACTORS:
    sota=mod.load_sota_extractors();sota.DEVICE='cuda';sota.BATCH_SIZE=size
    model,transform,kind=sota.load_model_and_transform(b)
   else:
    model=legacy.TimmExtractor(read(ref/'beitv2_extension_metadata.json')['model'],device='cuda') if b==B else legacy.get_extractor(b,device='cuda')
   for phase in ['pilot','rest']:
    ids=[i for j in t[phase] for i in range(j*size,min(len(rows),(j+1)*size))]
    if not ids:continue
    paths=[Path(rows[i].get('source_path') or rows[i]['path']) for i in ids]
    for i,p in zip(ids,paths):assert int(rows[i]['row_id'])==i and sha(p)==(rows[i].get('source_sha256') or rows[i]['sha256'])
    dest=root/f'{ds}_{b}_{phase}'
    save(dest.with_suffix('.start'),dict(rows=ids,protocol=sha(root/(ds+'.json')),gpu=torch.cuda.get_device_name(),torch=torch.__version__))
    a=sota.extract_embeddings(model,transform,paths,kind) if b in mod.SOTA_EXTRACTORS else model.extract(paths,batch_size=size)
    refx=np.load(ref/(b+'.npy'),mmap_mode='r')[ids]
    assert a.dtype==refx.dtype==np.float32 and a.shape==refx.shape and np.isfinite(a).all()
    path=dest.with_suffix('.npy')
    with path.open('xb') as f:np.save(f,a)
    rec=dict(rows=len(ids),exact=int(np.all(a==refx,1).sum()),max_abs=float(abs(a-refx).max()),sha256=sha(path))
    save(dest.with_suffix('.json'),rec);print(ds,b,phase,rec,flush=True)
    if rec['max_abs']!=0:break
   del model;gc.collect();torch.cuda.empty_cache()
if __name__=='__main__':
 for ds in sys.argv[2:]:
  assert ds in dslist
  {'prepare':prepare,'execute':execute}[sys.argv[1]](ds)