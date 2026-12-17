"""Desde la raíz del repo con Python 3.10+. --b permite contrastar las trazas locales B."""
import csv,json,sys,hashlib,statistics as st,math
from pathlib import Path
from collections import defaultdict
sys.path.insert(0,'scripts')
from verify_topk_paper_evidence import metrics,read
A=Path('results/analysis')
D=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def trace(p,h):
 assert digest(p)==h,p
 return [json.loads(x) for x in p.read_text().splitlines()]
def paths(dic):
 return {Path(k).parents[1].name:(A/k.split('results/analysis/')[1],h) for k,h in dic.items() if k.endswith('calls.jsonl')}
def same(x,y):assert abs(float(x)-float(y))<1e-8,(x,y)
def measure(rows,ref=None):
 y=[int(x['truth']) for x in rows]
 if ref is not None:assert len(rows)==len(ref) and {int(x['row_index']):int(x['truth']) for x in rows}==ref
 m=metrics(y,[int(x['prediction']) for x in rows])
 ts=[float(x['elapsed_ns'])/1e6 for x in rows]
 assert min(ts)>0
 return m['accuracy'],m['macro_f1'],ts
def pct(t):
 v=sorted(t);k=.95*(len(v)-1);i=int(k)
 return v[i]+(k-i)*(v[i+1]-v[i])
E=A/'external_paper_metrics_20261116_v2'
cases=paths(load(E/'provenance.json')['source_sha256'])
B={r['case']:r for r in read(A/'deeplumina_carlos_online_audit_20261119_v1/conditions.csv')}
assert len(cases)==187 and len(B)==47
groups=defaultdict(list)
btimes=defaultdict(list)
br=Path(sys.argv[sys.argv.index('--b')+1]) if '--b' in sys.argv else None
for r in read(A/'consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv'):
 if r['classifier']!='svm':continue
 d=r['dataset'];key=r['id'].replace('_svm_','_')
 p=Path(r['calls_csv']);assert digest(p)==r['sha256']
 rows=read(p);ref={int(x['row_index']):int(x['label']) for x in rows if x['policy']=='Top-4'}
 for pol in ('Top-4','Adaptive-selection-margin'):
  data=[dict(x,truth=x['label'],elapsed_ns=float(x['ms'])*1e6) for x in rows if x['policy']==pol]
  groups[d,pol].append(measure(data,ref))
 for name in ['Neshov','HyTex','CellNN','DeepLumina']:
  ident=name+'_'+key
  if ident not in cases:
   assert ident=='DeepLumina_DTD_s42_f3',ident
  else:groups[d,name].append(measure(trace(*cases[ident]),ref))
 b=B[ident];assert len(ref)==int(b['calls'])
 acc,f1=float(b['b_accuracy']),float(b['b_macro_f1'])
 if br:
  folder=br/ident
  a,f,t=measure(trace(folder/'calls.jsonl',load(folder/'status.json')['calls_sha256']),ref)
  same(a,acc);same(f,f1);same(st.mean(t),b['b_latency_mean_ms']);btimes[d].extend(t)
 groups[d,'DeepLumina B'].append((acc,f1,[]))
out={}
for (d,m),v in sorted(groups.items()):
 a,f,t=zip(*v);times=sum(t,[])
 n=sum(len(x[2]) for x in groups[d,'Top-4']) if not times else len(times)
 out[d,m]=[len(v),n,st.mean(a)*100,st.stdev(a)*100 if len(a)>1 else '',st.mean(f)*100,st.mean(times) if times else '',pct(times) if times else '']
assert len(out)==42
receipt=D/'tiempos_b.csv'
if br:
 with receipt.open('w',newline='') as stream:
  w=csv.writer(stream,lineterminator='\n');w.writerow(['dataset','n','media_ms','p95_ms'])
  for d,t in sorted(btimes.items()):w.writerow([d,len(t),st.mean(t),pct(t)])
for r in read(receipt):
 d=r['dataset'];v=out[d,'DeepLumina B']
 assert int(r['n'])==v[1]
 same(r['media_ms'],sum(float(x['b_latency_mean_ms'])*int(x['calls']) for x in B.values() if x['case'].startswith('DeepLumina_'+d+'_'))/v[1])
 v[-2:]=[float(r['media_ms']),float(r['p95_ms'])]

for r in read(E/'external_dataset_metrics.csv'):
 key=(r['dataset'],r['method'].split()[0])
 x=out[key]
 if r['accuracy_mean']:
  same(x[2],100*float(r['accuracy_mean']));same(x[4],100*float(r['macro_f1_mean']))
  same(x[5],r['latency_mean_ms']);same(x[6],r['latency_p95_ms'])
N=A/'neshov_paperlike_fmd_10x10_consolidated_20261103_v1'
calls=paths(load(N/'provenance.json'))
v=defaultdict(list)
for r in read(N/'fold_metrics.csv'):
 k=int(r['repetition'])
 ident=f"NeshovPaperLike_FMD_r{k}_f{r['outer_fold']}"
 a,f,t=measure(trace(*calls[ident]));assert len(t)==100
 same(a,r['accuracy_online']);same(f,r['macro_f1_online']);v[k].append(a*100)
assert len(v)==10 and all(len(x)==10 for x in v.values())
means=list(map(st.mean,v.values()))
print('FMD 10x10',st.mean(means),st.stdev(means))
h=paths(load(A/'hytex_kth_paperlike_summary_20261102_v1/provenance.json'))
a,f,t=measure(trace(*h['HyTex_KTH_paperlike_s42_f0']))
assert len(t)==3168
print('KTH',a,f)
P=A.parent/'extensions/rgb_pixel_ngrams_outex13_official'
for r,z,n in zip(read(P/'baseline_reproduction.csv'),read(P/'official_results.csv')[:2],[655,648],strict=True):
 same(r['reproduced_accuracy'],n/680);same(z['accuracy'],n/680)
 if n==655:assert load(P/'validation.json')['determinism_checks'][z['method']]['identical_predictions']
print('Outex',655,648)
with (D/'panel.csv').open('w',newline='') as stream:
 w=csv.writer(stream,lineterminator='\n');w.writerow(['dataset','metodo','cobertura','condiciones','llamadas','exactitud_pct','de_pp','macro_f1_pct','media_ms','p95_ms'])
 for k,v in out.items():w.writerow([*k,'parcial' if k==('DTD','DeepLumina') else 'completa',*v])
print('Panel verificado',sum(v[0] for v in out.values()),'condiciones. Trazas B locales verificadas:',bool(br))
assert round(a*100,2)==93.91 and round(st.mean(means),2)==94.22 and round(st.stdev(means),2)==.40
training=load(A/'deeplumina_carlos_training_audit_20261119_v1/summary.json')
assert training['binary_learners']==2525 and all(not v['at_limit'] and not v['warnings'] for v in training['datasets'].values())
initial=load(A/'deeplumina_niter_review_20261104_v1/summary.json')
assert initial['estimators_at_max_iter']==1653 and initial['estimators']==2441
tex=Path('carlos/main.tex').read_text()
section=tex.split(r'\label{tab:adaptaciones}')[1].split(r'\bottomrule')[0]
for d,n in zip(['DTD','FMD','CUReT','Outex13Official1360','SoilOriginal','KTHTIPS2b'],['DTD','FMD','CUReT','Outex','Soil','KTH-TIPS2-b']):
 vals=['--' if d=='DTD' and m=='DeepLumina' else ('%.2f'%out[d,m][2]).replace('.',',') for m in ['Top-4','Adaptive-selection-margin','Neshov','HyTex','CellNN','DeepLumina','DeepLumina B']]
 assert ' & '.join([n,str(out[d,'Top-4'][0]),*vals])+r' \\' in section
print('Tabla de adaptaciones cotejada con el manuscrito.')
