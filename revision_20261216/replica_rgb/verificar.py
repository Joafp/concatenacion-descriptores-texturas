"""Comprueba la coherencia de las tablas publicadas, sin ejecutar modelos."""
from pathlib import Path
import csv
if not __debug__:raise RuntimeError('Ejecutar sin -O')
def table(n):
 with Path(__file__).with_name(n+'.csv').open() as f:return list(csv.DictReader(f))
a=table('condiciones');b=table('cabezas')
assert len(a)==len(set(x['condition'] for x in a))==27
assert len(b)==len(set((x['condition'],x['head']) for x in b))==127
assert sum(int(x['rows']) for x in a)==31984
assert sum(int(x['total']) for x in b)==6607576
for x in a:
 g=[y for y in b if y['condition']==x['condition']]
 assert len(g)==int(x['heads']) and {x['base'],'top4_direct'}<={y['head'] for y in g}
 assert int(x['elements'])==sum(int(y['total']) for y in g)
 assert int(x['cascade_changes'])==int(x['route_changes'])==0
 assert all(int(y['total'])==int(y['identical'])>0 and int(y['class_changes'])==float(y['max_abs'])==0 for y in g)
assert set(x['condition'] for x in a)==set(y['condition'] for y in b)
for ds in sorted(set(x['dataset'] for x in a)):
 g=[x for x in a if x['dataset']==ds]
 print(ds,len(g),*[sum(int(x[k]) for x in g) for k in ['rows','heads','elements']])
print('OK: 27 condiciones, 31.984 observaciones, 127 cabezas, 6.607.576 puntuaciones exactas.')