from verificar_pooler import ROOT,torch,np,digest,json
import csv
torch.manual_seed(42)
w=torch.empty(768,768).normal_(0,.02)
print(digest(w))
m=ROOT/'results/analysis/consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv'
with m.open() as f:
 q=[json.loads(((ROOT/r['calls_csv']).parent.parent/'quality/status.json').read_text()) for r in csv.DictReader(f) if r['dataset']=='SoilOriginal' and r['classifier']=='svm' and r['seed']=='42' and r['outer_fold'] in ('1','4')]
ix=sorted(set.intersection(*(set(v['training_indices']) for v in q)))
assert len(q)==2 and all(not set(ix)&set(v['external_indices']) for v in q)
y,x=[np.load(ROOT/d/'vit_b16.npy')[ix].astype(float) for d in ('embeddings_extensions/SoilOriginal','results/analysis/independiente_rgb_20261216_soil_v1')]
print(len(ix),[(a.min(),a.max(),a.std(),np.linalg.norm(a,axis=1).mean()) for a in (y,x)])
print('sim',np.corrcoef(*[(a@a.T).ravel() for a in (y,x)])[0,1])
