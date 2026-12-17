"""Ejecutar desde la raíz del repositorio. No entrena modelos."""
from pathlib import Path
import csv, statistics as st, re,sys
R=Path.cwd()
A=R/'results/analysis'
def read(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
P=A/'thesis_accuracy_primary_20261115_v3'
E=read(A/'top4_fixed_kth_completion_audit_20261115_v1/e1_conditions.csv')
L=[r for r in read(R/'docs/revision_20261216/campana27/contraste.csv') if r['id']]
S=read(R/'docs/revision_20261217/pares.csv')
assert len(E)==len(L)==27 and {x['id'] for x in E}=={x['id'] for x in L}
for r in L:
 q=next(x for x in S if x['condition']==r['id'])
 assert r['n']==q['n'] and abs(float(r['accuracy_delta_pp'])-float(q['delta_pp']))<1e-8
 for k in ['direct','margin']:assert abs(float(r[k+'_mean_ms'])-float(q[k]))<1e-8
ds=['DTD','FMD','CUReT','Outex13Official1360','SoilOriginal','KTHTIPS2b']
def vals(v,d,k):return [float(x[k]) for x in v if x['dataset']==d]
def avg(v,d,k):return st.mean(vals(v,d,k)) if d else st.mean(avg(v,x,k) for x in ds)
def fmt(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def acc(d,k):
 v=vals(E,d,k);m=fmt(avg(E,d,k)*100)
 if len(v)<2:return m
 return ('$'+m+r'\pm'+fmt(st.stdev(v)*100)+'$').replace(',','{,}')
def row(*x):return ' & '.join(map(str,x))+r' \\'
e=[];l=[];macro=[];stat=[];online=[]
static=[read(P/('static_accuracy_'+k+'.csv')) for k in ['svm','resmlp']]
o=read(P/'online_means.csv')
for d,n in zip(ds+[None],['DTD','FMD','CUReT','Outex','Soil','KTH-TIPS2-b','Media']):
 if not d:
  for v in (e,l,macro,stat,online):v.append(r'\midrule')
 delta=100*(avg(E,d,'cascade_accuracy')-avg(E,d,'direct_accuracy'))
 e.append(row(n,len(vals(E,d,'direct_accuracy')) if d else 27,acc(d,'direct_accuracy'),acc(d,'cascade_accuracy'),('$'+f'{delta:+.2f}'+'$').replace('.','{,}'),fmt(100*avg(E,d,'request_fraction'),1),*[fmt(avg(E,d,k+'_projected_ms'),1) for k in ['direct','cascade']]))
 count=sum(int(x['n']) for x in L if not d or x['dataset']==d)
 times=[avg(L,d,k+'_mean_ms') for k in ['direct','margin']]
 l.append(row(n,f'{count:,}'.replace(',','.'),*[fmt(100*avg(L,d,k+'_'+metric)) for metric in ['accuracy','macro_f1'] for k in ['direct','margin']],*map(fmt,times),fmt(100*(1-times[1]/times[0]))))
 macro.append(row(n,*[fmt(100*avg(E,d,k+'_'+metric)) for k in ['direct','cascade'] for metric in ['precision_macro','recall_macro','macro_f1']]))
 stat.append(row(n,*[fmt(100*avg(v,d,k)) for v in static for k in ['Individual','Completa-22','Top-4']]))
 for cl in ['svm','resmlp']:
  online.append(row(n if cl=='svm' else '',cl,*[fmt((100 if k=='accuracy' else 1)*avg([x for x in o if x['classifier']==cl and x['policy']==policy],d,k),j) for policy in ['Top-4','Adaptive-selection-margin','Completa-22','Ens-diversidad','Ens-tombola'] for k,j in [('accuracy',2),('mean_ms',2)]]))
def numbers(line):return [float(x.replace('.','').replace(',','.')) for x in re.findall(r'[-+]?\d+(?:\.\d{3})*,\d+',line.replace('{,}',','))]
def check(s,lab,v):
 a=[x for x in s.split(r'\label{tab:'+lab+'}',1)[1].split(r'\bottomrule')[0].split(r'\midrule',1)[1].splitlines() if '&' in x]
 b=[x for x in v if '&' in x]
 a=[x for x in a if not x.startswith('Dimensión')]
 assert len(a)==len(b),(lab,len(a),len(b))
 for x,y in zip(a,b):
  assert numbers(x)==numbers(y),(lab,x,y)
  if lab in ('cascada','rgb-independiente'):assert x==y,(lab,x,y)
 print(lab,sum(len(numbers(x)) for x in b))
def ranking(s):
 folders=[R/'results'/p/'ngram22_beitv2' for p in ['confirmatory','extensions/outex13_official1360','extensions/soil_original','extensions/kth_tips2b']]
 control=folders[-1].with_name('ngram22_beitv2_innergrp_sample_v1')
 def records(paths,cl):
  def extract(sub,m):
   v=[x for p in paths for x in read(p/sub/'nested_fold_results.csv') if x['classifier']==cl and x['method']==m]
   a={(x['dataset'],x['seed'],x['outer_fold']):x for x in v}
   assert len(a)==len(v)
   return a
  t=extract('topk_individual_control','topk_individual');g=extract('','gfs')
  assert t.keys()==g.keys() and all(t[i]['k']==g[i]['k'] for i in t)
  return list(t.values()),list(g.values())
 def calc(t,g,d):return [avg(t,d,'k'),100*avg(t,d,'accuracy'),100*avg(g,d,'accuracy')]
 pairs=[records(folders,c) for c in ('svm','resmlp')]
 assert all(len(t)==47 for t,g in pairs)
 rows=[[*calc(*pairs[0],d),*calc(*pairs[1],d)] for d in ds+[None]]
 controlpair=records([control],'svm')
 assert len(controlpair[0])==4
 rows.append(calc(*controlpair,ds[-1]))
 a=[x for x in s.split(r'\label{tab:topk22variable}')[1].split(r'\bottomrule')[0].split(r'\midrule',1)[1].splitlines() if '&' in x]
 assert len(a)==len(rows)
 for x,y in zip(a,rows):
  assert numbers(x)==[round(v,2) for v in y],(x,y)
 print('topk22variable',sum(map(len,rows)))
 print('SVM pp',rows[6][1]-rows[6][2],st.mean(v[1]-v[2] for v in rows[:5]+rows[-1:]))

if __name__=='__main__':
 s=Path('carlos/main.tex').read_text()
 for k,v in [('top4',stat),('e1-macro',macro),('panel',online),('cascada',e),('rgb-independiente',l)]:check(s,k,v)
 ranking(s)
 r=read(A/'neshov_paperlike_fmd_10x10_consolidated_20261103_v1/repetition_metrics.csv')
 assert len(r)==10 and sum(int(x['calls']) for x in r)==10000
 v=[float(x['accuracy'])*100 for x in r]
 assert (fmt(st.mean(v)),fmt(st.stdev(v)))==('94,22','0,40')
 print('Adaptación FMD',st.mean(v),st.stdev(v))

# Sensibilidad a la unidad de ponderación en la campaña desde RGB
def comparar_pesos():
 n=sum(int(r['n']) for r in S)
 assert n==31984 and len(S)==27 and len(ds)==6
 for r in S:
  assert abs(float(r['delta_pp'])-100*(int(r['gains'])-int(r['losses']))/int(r['n']))<1e-8
 for unidad in ('conjunto','observación'):
  def media(k):
   if unidad=='conjunto':return avg(S,None,k)
   return sum(int(r['n'])*float(r[k]) for r in S)/n
  a,b=media('direct'),media('margin')
  delta=media('delta_pp')
  print(unidad,fmt(a),fmt(b),fmt(100*(1-b/a)),fmt(delta,4))
  if unidad=='observación':
   assert abs(delta-100*15/n)<1e-8
  seccion=s.split(r'\label{tab:rgb-independiente}')[1].split(r'\label{fig:latencia-rgb}')[0].replace('{,}',',').replace('$','')
  if unidad=='observación':
   assert f'ganó {fmt(delta,4)} puntos' in seccion
   assert f'de {fmt(a)} a {fmt(b)} ms ({fmt(100*(1-b/a))}' in seccion
  else:
   assert f'media de los seis cambios fue de {fmt(delta,4)}' in seccion
if __name__=='__main__':
 comparar_pesos()
