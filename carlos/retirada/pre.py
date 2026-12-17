from pathlib import Path
import json,csv,hashlib
A=Path('results/analysis/top4_fixed_kth_completion_audit_20261115_v1')
rows=list(csv.DictReader((A/'e1_conditions.csv').open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(p):return json.loads(p.read_text())
parent=Path('results/exploratory/topk_cascade/top4_fixed_primary22_20261115_v1/protocol_frozen.json')
meta=obj(parent);src=meta['original_preparation']['sources']
conds={x['id']:x for x in meta['conditions']}
k=obj(parent.parent.parent/'top4_fixed_kth_completion_20261115_v1/protocol_frozen.json')
hashes={}
for row in rows:
 d=Path(row['source_folder']);c=conds[row['id']]
 if 'kth_completion' in str(d):
  alt=next(x for x in k['conditions'] if x['id']==row['id'])
  for key in ['train_indices','test_indices','top4_blocks','embedding_directory']:assert c[key]==alt[key]
 st=obj(d/'status.json');assert st['status']=='complete'
 for n in ['models.joblib','scores_predictions.json.gz']:
  path=d/n;assert st['sha256'][n]==sha(path);hashes[str(path)]=st['sha256'][n]
 for name in c['top4_blocks']:
  for suffix in ['.npy','_labels.npy']:
   path=Path(c['embedding_directory'])/(name+suffix)
   if str(path) in hashes:continue
   assert path.exists(),path
   value=sha(path);hashes[str(path)]=value
   if str(path) not in src or value!=src[str(path)]['sha256']:print('mismatch',path)
 print(row['id'],','.join(c['top4_blocks']))
print(len(hashes))