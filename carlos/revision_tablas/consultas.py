"""Desde la raíz del repositorio, ejecutar python3 carlos/revision_tablas/consultas.py."""
from pathlib import Path
import csv
from statistics import mean
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

C=Path('carlos')
def read(name):
    with (C/name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

raw=read('margen_errores/azar.csv')
control={r['id']:r for r in read('analisis_paper/e1_ablacion.csv')}
assert len(raw)==len(control)==len(set(x['id'] for x in raw))==27
for r in raw:
    q=control[r['id']]
    assert q['dataset']==r['dataset']
    for k,j in [('margen','cas_acc'),('sorteos','rand_acc'),('base','base_acc'),('directa','dir_acc')]:
        assert abs(float(r[k])-float(q[j]))<1e-10
    assert float(r['margen'])>max(float(r['sorteos']),float(r['azar']))
assert sum(int(r['activaciones']) for r in raw)==6963
assert sum(int(r['n']) for r in raw)==31984
names={'DTD':'DTD','FMD':'FMD','CUReT':'CUReT','Outex13Official1360':'Outex','SoilOriginal':'Soil','KTHTIPS2b':'KTH-TIPS2-b'}
groups=[[r for r in raw if r['dataset']==d] for d in names]
assert list(map(len,groups))==[10,5,2,1,5,4]
def macro(f):
    return mean(mean(f(r) for r in g) for g in groups)
pct=100*macro(lambda r:int(r['activaciones'])/int(r['n']))
acc=[100*macro(lambda r:float(r[k])) for k in ['base','sorteos','margen','directa']]
assert [round(x,2) for x in acc]==[92.34,92.80,94.46,94.44]
assert round(pct,1)==21.1 and round(acc[2]-acc[1],2)==1.66
gains=[[100*(float(r['margen'])-float(r['sorteos'])) for r in g] for g in groups]
assert abs(mean(map(mean,gains))-(acc[2]-acc[1]))<1e-10
def fmt(x,n=2):
    return f'{x:.{n}f}'.replace('.',',')
navy='#173857'
teal='#006963'
gray='#4e6275'
grid='#d4dfe6'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.4,'pdf.fonttype':42,'text.color':navy,'axes.labelcolor':navy})
fig=plt.figure(figsize=(7.15,2.58))
left=fig.add_axes([.18,.24,.226,.58])
right=fig.add_axes([.664,.24,.259,.58])
for ax in [left,right]:
    ax.spines[['left','top','right']].set_visible(False)
    ax.spines['bottom'].set_color(gray)
    ax.tick_params(length=0,pad=5,labelcolor=navy)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=grid,lw=.6)
left.set(xlim=(91.95,95.42),ylim=(3.5,-.5),yticks=range(4),yticklabels=['Solo etapa inicial','Azar','Margen','Uso directo'],xticks=[92,93,94,95])
fig.text(.02,.908,'a) Exactitud media (%)',weight='bold',fontsize=9.6)
fig.text(.462,.908,'Consultas',ha='center',weight='bold')
fig.text(.55,.908,'b) Margen menos azar (pp)',weight='bold',fontsize=9.6)
for i,(x,f) in enumerate(zip(acc,['0',fmt(pct,1),fmt(pct,1),'100'])):
    col=teal if i==2 else navy
    left.plot(x,i,'D' if i==2 else 'o',color=col,ms=5)
    left.text(x+.16,i,fmt(x),va='center',color=col,weight='bold' if i==2 else 'normal')
    left.text(1.25,i,f+' %',transform=left.get_yaxis_transform(),ha='center',va='center',color=col)
right.set(xlim=(0,3.25),ylim=(5.5,-.5),yticks=range(6),yticklabels=list(names.values()),xticks=range(4))
right.axvline(0,color=gray,lw=.8)
fig.text(.962,.846,'Media',ha='center',weight='bold',fontsize=7.8)
for i,xs in enumerate(gains):
    placed=[]
    for x in sorted(xs):
        offset=next(h for h in ([-.12,.12,-.36,.36] if i==0 else [0,-.25,.25]) if all(x-u>.118 or abs(h-v)>.22 for u,v in placed))
        placed.append((x,offset))
        y=i+offset
        right.plot(x,y,'o',ms=3.45,mfc='white',mec=navy,mew=.85)
    right.text(1.15,i,'+'+fmt(mean(xs)),ha='center',va='center',transform=right.get_yaxis_transform(),color=teal,weight='bold')
    print(list(names.values())[i],len(xs),fmt(mean(xs)),fmt(min(xs)),fmt(max(xs)))
    if i!=5:right.axhline(i+.5,color=grid,lw=.5)
fig.text(.02,.035,'Cada círculo de (b) representa una condición. El desplazamiento vertical separa valores cercanos.',fontsize=8.2,color=gray)
fig.savefig(C/'figures/consultas_e1.pdf',metadata={'CreationDate':None,'ModDate':None})
