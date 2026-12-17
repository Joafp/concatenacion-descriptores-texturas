import argparse, csv, fcntl, hashlib, importlib.metadata, json, os, sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'scripts'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def write(p,x):
 with p.open('x') as f: json.dump(x,f,indent=2,allow_nan=False); f.write('\n')
def main():
 a=argparse.ArgumentParser(); a.add_argument('--prepare',action='store_true'); a.add_argument('--execute',action='store_true'); args=a.parse_args()
 if args.prepare==args.execute: raise ValueError('choose one mode')
 proposal=R/'results/analysis/kth_reference_validation_proposal_20261115_v1/proposal.json'
 config=R/'results/analysis/kth_preprocessing_forensics_20261115_v1/pipeline_configuration.json'
 frozen=R/'results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json'
 manifest=R/'results/confirmatory/sample_manifests/DTD.csv'
 cache=R/'embeddings/DTD/siglip_base.npy'
 pp=json.loads(proposal.read_text()); record=pp['weights_and_configs']['siglip_base']
 if args.prepare:
  cond=next(c for c in json.loads(frozen.read_text())['conditions'] if c['id']=='DTD_svm_s42_f0')
  with manifest.open() as f: rows=list(csv.DictReader(f))
  indices=cond['train_indices'][:32]
  assert len(indices)==32 and not set(indices)&set(cond['test_indices'])
  images=[]
  for i in indices:
   row=rows[i]; p=R/row['source_path']; assert sha(p)==row['source_sha256']
   images.append(dict(row_id=i,path=str(p.relative_to(R)),sha256=sha(p)))
  files=[proposal,config,frozen,manifest,cache,Path(__file__).resolve(),R/'scripts/validate_kth_reference_recipe.py',R/'src/reference_preprocessing.py']
  files+=list(map(Path,record['checks']))
  for p,checks in record['checks'].items(): assert sha(p)==checks['expected_sha256']
  write(O/'protocol.json',dict(scope='DTD 32 train only, f0, SigLIP reference transform, two repetitions at batch size 32',condition=cond['id'],batch_sizes=[32],repetitions=2,images=images,files={str(p):sha(p) for p in files},criteria='exact float32 equality per vector; max absolute difference and cosine descriptive',versions={n:importlib.metadata.version(n) for n in ['torch','torchvision','transformers','numpy','Pillow']},device='cuda',cpu_threads=2))
  return
 protocol=json.loads((O/'protocol.json').read_text())
 for p,h in protocol['files'].items(): assert sha(p)==h,p
 for im in protocol['images']: assert sha(R/im['path'])==im['sha256']
 if (O/'started.json').exists(): raise FileExistsError('already started; no retry')
 with (R/'results/analysis/gpu.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  write(O/'started.json',dict(protocol_sha256=sha(O/'protocol.json')))
  import torch, numpy as np
  from PIL import Image
  import validate_kth_reference_recipe as ref
  torch.set_num_threads(2)
  model,transform,info=ref.build_model('siglip_base',record,json.loads(config.read_text()))
  model=model.to('cuda').eval()
  expected=np.load(cache,mmap_mode='r')
  ims=protocol['images']; outputs={}; stats=[]
  with torch.inference_mode():
   for size in protocol['batch_sizes']:
    for rep in range(2):
     vectors=[]
     for start in range(0,len(ims),size):
      tensors=[]
      for im in ims[start:start+size]:
       with Image.open(R/im['path']) as image: tensors.append(transform(image.convert('RGB')))
      pixels=torch.stack(tensors).to('cuda')
      vectors.append(model(pixel_values=pixels).pooler_output.cpu().numpy())
     arr=np.concatenate(vectors); outputs[f'b{size}_r{rep}']=arr
     for i,im in enumerate(ims):
      v=arr[i]; e=expected[im['row_id']]
      assert v.shape==e.shape and np.isfinite(v).all() and np.isfinite(e).all()
      a=v.astype('float64'); b=e.astype('float64')
      stats.append(dict(batch=size,rep=rep,row_id=im['row_id'],exact=bool(np.array_equal(v,e)),max_abs=float(np.max(np.abs(a-b))),cosine=float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))))
  np.savez_compressed(O/'vectors.npz',**outputs)
  pairs=[]
  for k,v in outputs.items():
   pairs.append(dict(key=k,exact_vs_b32_r0=bool(np.array_equal(v,outputs['b32_r0'])),max_abs_vs_b32_r0=float(np.max(np.abs(v-outputs['b32_r0'])))))
  write(O/'result.json',dict(protocol_sha256=sha(O/'protocol.json'),vectors_sha256=sha(O/'vectors.npz'),comparisons=stats,first16_comparisons=[x for x in stats if x['row_id'] in {im['row_id'] for im in ims[:16]}],repeat_comparisons=pairs))
if __name__=='__main__': main()
