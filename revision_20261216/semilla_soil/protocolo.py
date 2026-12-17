import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
from pathlib import Path
import json,hashlib,subprocess,time,csv
import torch,numpy as np
torch.set_num_threads(1)
d=Path(__file__).resolve().parent;rev=d.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate(seed):
 g=torch.Generator(device='cpu').manual_seed(seed)
 return torch.empty(768,768).normal_(0,.02,generator=g).numpy()
def save(name,obj):
 with (d/name).open('x') as f:json.dump(obj,f,indent=2)
if __name__=='__main__':
 w=generate(42)
 assert hashlib.sha256(w.tobytes()).hexdigest()=='aaa18f1cff2ed7d352282aac3635dc49b101d10fe2f3e4a42b95eb3be1f00fde'
 assert np.array_equal(w,generate(42+(1<<32)))
 paths=[rev/f/'aproximacion.npz' for f in ['cls_soil','cls_f4']]
 targets=[np.load(p)['weight'][0,:16] for p in paths]
 for p in paths:
  info=np.load(p)
  assert info['weight'].shape==(768,768) and len(info['fit_indices']) in (839,840)
 with (d/'ajuste.txt').open('x') as f:np.savetxt(f,targets)
 probes=[42,657531]
 with (d/'positivo.txt').open('x') as f:np.savetxt(f,[generate(i)[0,:16] for i in probes])
 start=time.monotonic()
 test=subprocess.run([str(d/'seleccion'),str(d/'positivo.txt'),str(1<<20)],capture_output=True,text=True,check=True)
 print(test.stdout,test.stderr)
 hits=np.loadtxt(test.stdout.splitlines(),ndmin=2)
 assert set(hits[:,0])==set(probes)
 assert all(min(row[1:])<1e-10 for row in hits)
 save('protocolo.json',dict(scope='Only first 16 entries of each internally fitted Soil projection. No evaluation or external control used for screening.',range_stop_exclusive=1<<32,offset=0,sigma=.02,filter_l2_standardized=.65,accept='Select independently per fold by closest complete weight matrix among the prefix candidates passing its own threshold. Require relative Frobenius distance below 0.10 and test exact vector identity on all internal controls before external replay. No tuning on held-out data.',torch=torch.__version__,inputs={str(p.relative_to(rev)):sha(p) for p in paths+[d/'ajuste.txt',d/'seleccion.cpp',d/'seleccion',Path(__file__).resolve()]},positive=test.stdout.splitlines(),elapsed_control=time.monotonic()-start))