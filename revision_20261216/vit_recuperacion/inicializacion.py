"""Prueba del generador normal truncado de PyTorch y constructor de ViT base, CPU."""
from identificar import torch,probe,y,x,np,Path,json
from scipy.signal import oaconvolve
v=probe(y).ravel()[:4096].astype('f')
v/=np.linalg.norm(v)
g=torch.Generator()
def truncated(n):
 return torch.nn.init.trunc_normal_(torch.empty(n),std=.02,generator=g).numpy()/.02
def peak(data,v):
 c=oaconvolve(data,v[::-1],mode='valid')/np.sqrt(len(v))
 return {'offset':int(c.argmax()),'score':float(c.max())}
g.manual_seed(42)
c=truncated(4096)
g.manual_seed(42)
control=peak(truncated(65536),c/np.linalg.norm(c))
assert control['score']>.85 and control['offset']==0
results={'control':control,'seeds':{}}
for seed in [42,0,1,123,2026,1234,3407]:
 g.manual_seed(seed)
 results['seeds'][seed]=peak(truncated(4194304),v)
# ViT B/16. Conv2d projection, 12 x (Q,K,V,out,intermediate,output), optional pooler.
linear=lambda a,b:(a+1)*b
prefix=linear(768,768)+12*(4*linear(768,768)+linear(768,3072)+linear(3072,768))
for at in [prefix,prefix+linear(768,768)]:
 g.manual_seed(42)
 for _ in range(at//1048576):torch.rand(1048576,generator=g)
 torch.rand(at%1048576,generator=g)
 state=g.get_state()
 result={'truncated':peak(truncated(1048576),v)}
 g.set_state(state)
 result['normal']=peak(torch.randn(1048576,generator=g).numpy(),v)
 results[str(at)]=result
print(results)
Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2))
