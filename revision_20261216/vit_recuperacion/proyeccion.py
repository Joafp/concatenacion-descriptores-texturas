from pathlib import Path
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='2'
os.environ['CUDA_VISIBLE_DEVICES']=''
import torch,numpy as np,hashlib,json
from scipy.signal import oaconvolve
ROOT=Path(__file__).resolve().parents[2]
def digest(t):return hashlib.sha256(t.numpy().tobytes()).hexdigest()
exec(Path(__file__).with_name('rastro.py').read_text().split('\n',1)[1])
assert digest(w)=='aaa18f1cff2ed7d352282aac3635dc49b101d10fe2f3e4a42b95eb3be1f00fde'
z=np.linalg.solve(w.numpy().astype(float),np.arctanh(x).T).T
def probe(a):
 W=np.linalg.lstsq(z,np.arctanh(a),rcond=1e-4)[0].T
 return W.ravel()[:16384].astype(np.float32)
control=probe(x)
signal=probe(y)
results={}
for seed in [42,0,1,123,2026,1234,3407]:
 torch.manual_seed(seed)
 data=torch.randn(4194304).numpy()
 def best(v):
  c=oaconvolve(data,v[::-1],mode='valid')/np.linalg.norm(v)/np.sqrt(len(v))
  return dict(index=int(c.argmax()),peak=float(c.max()))
 if seed==42:results['control']=best(control)
 results[str(seed)]=best(signal)
 print(seed,results[str(seed)],flush=True)
Path(__file__).with_name('proyeccion.json').write_text(json.dumps(dict(train_rows=len(ix),length=len(signal),stream=len(data),results=results),indent=2))
