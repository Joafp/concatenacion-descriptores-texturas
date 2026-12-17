"""Recalcula los controles de KTH en la raíz del repositorio. Python 3.10 o posterior."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,sys
A=Path('results/analysis')
D=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def trace(p):return [json.loads(x) for x in p.read_text().splitlines()]
q=A/'kth_paperlike_one_third_queue_20261102_v1'
m=A/'hytex_kth_external_queue_20261102_v1/canonical_manifest.csv'
pre=q/'HyTex_preflight.json'
meta=load(pre)['conditions'][0]
train=meta['training_indices'];test=meta['external_indices']
allrows=rows(m)
assert len(set(train))==1584 and len(set(test))==3168 and set(train).isdisjoint(test)
assert set(train+test)==set(range(len(allrows)))
def groups(idx):return {(allrows[i]['label'],allrows[i]['sample']) for i in idx}
assert len(groups(train)&groups(test))==44
frozen=q/'jobs/HyTex_KTH_paperlike_s42_f0/online/calls.jsonl'
prov=load(A/'hytex_kth_paperlike_summary_20261102_v1/provenance.json')
assert prov['/home/joaquin/tesis_claude/'+str(frozen)]==sha(frozen)
fine=load(A/'hytex_finetune_fixed_kth_20261116_audit_v1/summary.json')
if '--local' in sys.argv:
 root=Path(sys.argv[sys.argv.index('--local')+1])/'results/analysis'
 local=root/'hytex_finetune_fixed_kth_20261116_v1'
 details=local/'frozen_preflight.json'
 ref=load(details)
 assert sha(details)==load(local/'attempt_v1/frozen.json')['preflight_sha256']
 assert ref['source_preflight_sha256']==sha(pre) and ref['image_manifest_sha256']==sha(m)
 assert train==ref['training_indices'] and test==ref['test_indices']
 calls=local/'attempt_v1/calls.jsonl'
 assert sha(calls)==fine['calls_sha256']
 data=trace(calls)
 assert len(data)==len(test)
 for i,r in zip(test,data,strict=True):
  assert i==r['row_id'] and r['image_sha256']==allrows[i]['sha256'] and r['truth']==int(allrows[i]['label'])
 with (D/'ajuste_kth.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n'); w.writerow(['indice','clase','prediccion'])
  w.writerows((r['row_id'],r['truth'],r['prediction']) for r in data)
 top=root/'kth_paperlike_top4_svm_20261205_v1/summary.json'
 (D/'top4_kth.json').write_bytes(top.read_bytes())
top=load(D/'top4_kth.json')
for p,h in top['sources'].items():assert sha(A/p.split('results/analysis/')[1])==h
assert (top['library_blocks'],top['n_train'],top['n_test'],top['seed'])==(21,1584,3168,42)
assert top['blocks']==top['ranking'][:4]
assert round(top['accuracy']*3168)==3134 and abs(top['accuracy']-3134/3168)<1e-12
pairs=Counter()
for i,x,y in zip(test,trace(frozen),rows(D/'ajuste_kth.csv'),strict=True):
 assert i==x['row_index']==int(y['indice'])
 assert int(allrows[i]['label'])==x['truth']==int(y['clase'])
 pairs[x['prediction']==x['truth'],int(y['prediccion'])==x['truth']]+=1
a=pairs[True,True]+pairs[True,False]
b=pairs[True,True]+pairs[False,True]
assert a==2975 and b==2980 and b/3168==fine['accuracy']
print('Congelada',a,'ajuste parcial',b,'Top-4 (resumen)',3134,'de',len(test))
print('Ajuste parcial respecto a congelada',pairs[False,True],'correcciones',pairs[True,False],'pérdidas')
print('Aciertos compatibles con 99,79 % a dos decimales en este reparto:',[n for n in range(3169) if round(100*n/3168,2)==99.79])
