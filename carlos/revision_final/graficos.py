"""Ejecutar con Python 3.12, matplotlib y numpy desde el directorio del script."""
from pathlib import Path
import csv, json, hashlib, statistics as st
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
D=Path(__file__).resolve().parent
base=D.parents[1]/'results/analysis/independiente_rgb_20261216_v1'
figs=D.parent/'figures'
if not figs.exists():figs=D
navy='#163658';teal='#006f68';gold='#a84c12'
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#82909e','pdf.fonttype':42,'axes.labelcolor':navy,'text.color':navy,'xtick.color':navy,'ytick.color':navy,'ytick.major.size':0,'axes.titleweight':'bold'})
def finish(f,n):
 f.savefig(figs/(n+'.pdf'),bbox_inches='tight',pad_inches=.04,metadata={'CreationDate':None})
 plt.close(f)
def dec(x):return ('%.2f'%x).replace('.',',')
with (D.parents[1]/'results/analysis/top4_fixed_kth_completion_audit_20261115_v1/e1_complete_dataset_means.csv').open() as source:
 records=list(csv.DictReader(source))
assert len(records)==6
def avg(k):return st.mean(float(x[k]) for x in records)
chance,gate,direct=[100*avg(k+'_accuracy') for k in ['random','cascade','direct']]
rate=100*avg('request_fraction')
assert [round(x,2) for x in (chance,gate,direct)]==[92.80,94.46,94.44]
# La exactitud de la primera etapa procede del control aleatorio de la sección 5.4.
f,(a,b)=plt.subplots(1,2,figsize=(7.65,1.89),gridspec_kw={'width_ratios':[1.2,1]})
f.subplots_adjust(wspace=.23)
for ax,vals,ticks,lim,title in [(a,[92.34,chance,gate,direct],[92,93,94,95],(91.9,95.17),'a) Exactitud (%)'),(b,[0,round(rate,1),round(rate,1),100],[0,25,50,75,100],(-4,123),'b) Consultas a Top-4 (%)')]:
 ax.set_title(title,loc='left',fontsize=10,pad=8)
 ax.set_xticks(ticks);ax.set_xlim(*lim);ax.set_ylim(-.5,3.5)
 ax.set_yticks([3,2,1,0],['Solo etapa inicial','Azar','Margen','Uso directo'] if ax==a else ['']*4)
 ax.grid(axis='x',color='#dfe6ea',lw=.7)
 for i,v in enumerate(vals):
  c=teal if i==2 else navy
  ax.plot(v,3-i,'o' if i!=2 else 'D',color=c,ms=5)
  ax.annotate(dec(v) if ax==a else str(v).replace('.',','),(v,3-i),xytext=(7,0),textcoords='offset points',va='center',color=c,fontweight='bold' if i==2 else 'normal')
finish(f,'consultas_e1')
csvfile=D/'distribucion.csv'
if base.exists():
 groups={}
 for p in sorted(base.glob('*/calls.jsonl')):
  data=p.read_bytes();meta=json.loads(p.with_name('status.json').read_text())
  assert hashlib.sha256(data).hexdigest()==meta['sha256_calls_jsonl'] and meta['state']=='complete'
  obs=list(map(json.loads,data.splitlines()));assert len(obs)==meta['n_expected']
  groups.setdefault(p.parent.name.split('_svm')[0],[]).append(obs)
 assert len(groups)==6 and sum(len(g) for g in groups.values())==27 and sum(len(z) for g in groups.values() for z in g)==31984
 output={}
 for k,expected in [('direct',244.95),('margin',65.43)]:
  times=[[np.sort([x[k]['elapsed_ns']/1e6 for x in z]) for z in g] for g in groups.values()]
  assert round(st.mean(st.mean(v.mean() for v in g) for g in times),2)==expected
  assert all(v[0]>0 for g in times for v in g)
  output[k]=times
 t=np.arange(max(int(np.ceil(v[-1])) for tt in output.values() for g in tt for v in g)+1)
 def cdf(tt):return np.mean([np.mean([np.searchsorted(v,t,side='right')/len(v) for v in g],axis=0) for g in tt],axis=0)*100
 np.savetxt(csvfile,np.column_stack((t,cdf(output['direct']),cdf(output['margin']))),fmt=['%d','%.7f','%.7f'],delimiter=',',header='ms,direct,margin',comments='')
t,u,v=np.loadtxt(csvfile,delimiter=',',skiprows=1).T
assert u[-1]==v[-1]==100
print(t[-1],u[100],v[100])
f,(a,b)=plt.subplots(1,2,figsize=(7.8,2.64),gridspec_kw={'width_ratios':[1.34,1]})
f.subplots_adjust(wspace=.48)
a.set_title('a) Predicciones completadas (%)',loc='left',fontsize=10,pad=9)
a.set_ylim(0,103);a.set_yticks([0,25,50,75,100]);a.set_xlim(0,500);a.set_xlabel('Tiempo por imagen (ms)')
a.grid(axis='y',color='#dae3ea',lw=.65)
a.step(t,u,where='post',label='Uso directo',color=navy,lw=1.9,ls='--')
a.step(t,v,where='post',label='Margen',color=teal,lw=1.9)
a.axvline(100,lw=.75,color='#687887',ls=':',zorder=0)
for series,c in [(u,navy),(v,teal)]:
 a.scatter(100,series[100],s=18,color=c,zorder=4)
 a.annotate(dec(series[100])+' %',(100,series[100]),xytext=(8,6),textcoords='offset points',fontsize=8,color=c)
a.legend(loc='center left',frameon=False,fontsize=8.5,bbox_to_anchor=(.1,.45))
p=D/'pares.csv'
with p.open() as h:rows=list(csv.DictReader(h))
b.set_title('b) Cambio de exactitud (pp)',loc='left',fontsize=10,pad=9)
delta={d:st.mean(float(x['delta_pp']) for x in rows if x['dataset']==d) for d in sorted({x['dataset'] for x in rows})}
b.set_xlim(-.49,.25);b.set_ylim(-.6,5.6)
b.axvline(0,color='#8997a3',lw=1)
b.set_xticks([-.3,-.2,-.1,0,.1,.2]);b.xaxis.set_major_formatter(FuncFormatter(lambda x,_:'0' if x==0 else f'{x:.1f}'.replace('.',',')))
ys=sorted(delta,key=delta.get)
b.set_yticks(range(6),[{'SoilOriginal':'Soil','KTHTIPS2b':'KTH','Outex13Official1360':'Outex'}.get(k,k) for k in ys])
for i,k in enumerate(ys):
 x=delta[k];c=teal if x>0 else gold
 b.hlines(i,0,x,color=c,lw=1.6);b.plot(x,i,'o',color=c,ms=5)
 b.annotate(f'{x:+.3f}'.replace('.',','),(x,i),xytext=(5 if x>0 else -5,0),textcoords='offset points',ha='left' if x>0 else 'right',va='center',fontsize=8,color=c)
b.set_xlabel('Margen menos uso directo')
finish(f,'latencia_rgb')