from resumen import *
old=read(parent/'origen_e1/diagnostico.json')['cases']
assert set(cases)==set(old)
rows=[];heads=[]
for ds in sets:
 main=read(folder(ds)/'verificacion.json')
 if ds=='SoilOriginal':
  extra=read(D/'SoilVit/verificacion.json')
  assert not set(main)&set(extra)
  main.update(extra)
 aux=read(D/f'bases/{ds}_verificado.json')
 assert set(main)==set(aux)
 for cid,v in sorted(main.items()):
  a={k:x for k,x in v.items() if isinstance(x,dict)}
  assert len(a)==2
  base=next(k for k in a if k!='top4_direct')
  for k,x in aux[cid].items():
   if k in a:
    assert all(x[t]==z for t,z in a[k].items()) and x['route_changes']==v['route_changes']
   else:a[k]=x
  assert set(a)==set(old[cid])-{'cascade'}
  n=len(cases[cid]['test_indices'])
  rows.append(dict(dataset=ds,condition=cid,rows=n,base=base,heads=len(a),elements=sum(x['total'] for x in a.values()),route_changes=v['route_changes'],cascade_changes=v['cascade_changes']))
  for name,x in sorted(a.items()):
   assert x['total']==old[cid][name]['score_elements']
   heads.append(dict(condition=cid,head=name,**{k:x[k] for k in ('total','identical','max_abs','class_changes')}))
for name,data in [('condiciones',rows),('cabezas',heads)]:
 with (D/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data)
import verificar