from protocolo import *
spec=json.loads((d/'protocolo.json').read_text())
for f,h in spec['inputs'].items():assert sha(rev/f)==h
assert int((d/'tiempos.txt').read_text().splitlines()[-1].split()[0])==2**32
results={}
for j,folder in enumerate(['cls_soil','cls_f4']):
 target=np.load(rev/folder/'aproximacion.npz')['weight']
 candidates=[]
 for line in (d/'candidatos.txt').read_text().splitlines():
  seed=int(line.split()[0]);w=generate(seed)
  distance=float(np.linalg.norm((w[0,:16]-target[0,:16])/.02))
  if distance<=.65:candidates.append((float(np.linalg.norm(w-target)/np.linalg.norm(target)),seed,distance))
 print(folder,sorted(candidates)[:3])
 if not candidates:continue
 err,seed,dist=min(candidates)
 if err>=.1:continue
 results[folder]=dict(seed=seed,relative=err,prefix=dist,weight_sha256=hashlib.sha256(generate(seed).tobytes()).hexdigest())
save('resultado.json',results)
assert len(results)==2 and len({a['seed'] for a in results.values()})==1