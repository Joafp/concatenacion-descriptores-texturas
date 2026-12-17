"""Cuenta solo condiciones con puntuaciones y rutas comprobadas desde RGB."""
from pathlib import Path
import json,hashlib,csv
D=Path(__file__).resolve().parent
parent=D.parent;root=parent.parent
def read(path):return json.loads(path.read_text())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
sets=['FMD','SoilOriginal','CUReT','Outex13Official1360','KTHTIPS2b','DTD']
def folder(ds):return D/'DtdHist' if ds=='DTD' else D/'OutexHist' if ds=='Outex13Official1360' else parent/'fmd_rgb' if ds=='FMD' else D/ds
def audit(ds):
 o=folder(ds);result={}
 if not (o/'verificacion.json').exists():return result
 raw=read(o/'verificacion.json')
 prot=o/('protocolo.json' if ds=='FMD' else 'protocol.json')
 spec=read(prot)
 for f,h in spec['files'].items():assert sha(root/f)==h
 tested={}
 for cid,counts in raw.items():
  record=cases[cid]
  blocks=spec['blocks'] if ds=='FMD' else spec['conditions'][cid]
  assert set(record['top4_blocks'])<=set(blocks)
  for block in blocks:
   if block not in tested:
    seen=set()
    for stage in ('pilot','rest'):
     if ds=='FMD':
      info=read(o/(stage+'.json'))[block];start=read(o/(stage+'_start.json'))
      path=o/f'{stage}_{block}.npy'; ids=start['rows']
     else:
      info=read(o/f'{block}_{stage}.json');start=read(o/f'{block}_{stage}_start.json')
      path=o/f'{block}_{stage}.npy';ids=start['ids']
     assert sha(path)==info['sha256'] and start['protocol']==sha(prot)
     assert len(ids)==len(set(ids)) and not seen.intersection(ids)
     seen.update(ids)
    tested[block]=seen
   assert set(record['test_indices'])<=tested[block]
  heads={name:r for name,r in counts.items() if isinstance(r,dict)}
  assert len(heads)==2 and 'top4_direct' in heads
  total=sum(v['total'] for v in heads.values())
  exact=sum(v['identical'] for v in heads.values())
  worst=max(v['max_abs'] for v in heads.values())
  changes=sum(v['class_changes'] for v in heads.values())+counts['cascade_changes']
  matched=total==exact and worst==0 and not changes and not counts['route_changes']
  result[cid]=dict(dataset=ds,condition=cid,rows=len(record['test_indices']),base=next(k for k in heads if k!='top4_direct'),elements=total,equal=exact,max_abs=worst,class_changes=changes,route_changes=counts['route_changes'],exact=matched)
 return result
cases={c['id']:c for c in read(root/'results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json')['conditions']}
assert len(cases)==27
r={}
for ds in sets:r.update(audit(ds))
if __name__=='__main__':
 with (D/'condiciones_parciales.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(next(iter(r.values()))),lineterminator='\n');w.writeheader();w.writerows(r.values())
 print('Exactas',sum(v['exact'] for v in r.values()),'de 27, verificadas',len(r))
 for ds in sets:
  group=[v for v in r.values() if v['dataset']==ds]
  if group:print(ds,len(group),sum(v['rows'] for v in group),sum(v['elements'] for v in group),sum(v['equal'] for v in group))
 print('Faltan',sorted(set(cases)-set(r)))