"""Desde el directorio con orden.csv y pares.csv, Python 3 y Matplotlib."""
from pathlib import Path
import csv,statistics as st
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
D=Path(__file__).resolve().parent
def read(p):
 with (D/p).open() as f:return list(csv.DictReader(f))
r=read('orden.csv');p=read('pares.csv')
def tot(k):return sum(int(x[k]) for x in r)
assert tot('different_escalated')==0 and tot('different')==367
def avg(k):
 return st.mean(st.mean(float(x[k]) for x in p if x['dataset']==d) for d in sorted({x['dataset'] for x in p}))
navy='#163658';teal='#006f68';gold='#a84c12'
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#82909e','pdf.fonttype':42,'axes.labelcolor':navy,'text.color':navy,'xtick.color':navy,'ytick.color':navy,'ytick.major.size':0,'axes.titleweight':'bold'})
f,(a,b)=plt.subplots(1,2,figsize=(7.8,1.76),gridspec_kw={'width_ratios':[1.25,1]})
f.subplots_adjust(wspace=.50)
a.set_title('c) Tiempo por percentil (ms)',loc='left',fontsize=10,pad=9)
a.set_ylim(-.58,3.56);a.set_xlim(0,370)
a.set_xticks([0,100,200,300]);a.set_yticks([3,2,1,0],['Mediana','P90','P95','P99'])
a.grid(axis='x',color='#dae3ea',lw=.65)
for i,k in enumerate(['99','95','90','50']):
 l,h=avg('margin'+k),avg('direct'+k)
 a.plot([l+60 if l<60 else l,h],[i,i],color='#a2b5c3',lw=2)
 for x,c,direction,m in [(l,teal,-1,'o'),(h,navy,1,'D')]:
  a.plot(x,i,m,color=c,ms=5)
  right=direction>0 or x<60
  a.annotate(f'{x:.1f}'.replace('.',','),(x,i),xytext=(6 if right else -6,0),textcoords='offset points',color=c,fontsize=8.3,va='center',ha='left' if right else 'right')
b.set_title('d) Cambios de predicción',loc='left',fontsize=10,pad=9)
b.set_xlim(0,197);b.set_ylim(-.51,2.56)
b.set_yticks([2,1,0],['Correcciones','Aciertos perdidos','Ambas fallan'])
b.set_xticks([0,50,100,150]);b.grid(axis='x',color='#dae3ea',lw=.65)
for i,(v,c) in enumerate([(tot('different')-tot('gains')-tot('losses'),'#62788b'),(tot('losses'),gold),(tot('gains'),teal)]):
 b.barh(i,v,height=.45,color=c,zorder=3)
 b.text(v+4,i,str(v),color=c,va='center',fontsize=9,fontweight='bold')
f.savefig(D/'pares_rgb.pdf',bbox_inches='tight',pad_inches=.04,metadata={'CreationDate':None})