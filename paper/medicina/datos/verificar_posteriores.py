"""Verifica los análisis posteriores del artículo. No lee imágenes ni Set-C."""
import csv
import json
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent

def rows(name):
    with (BASE / name).open() as fp:
        return list(csv.DictReader(fp))

def avg(data, dataset, family, key='accuracy'):
    sub = [r for r in data if r['dataset'] == dataset and r['family'] == family]
    if len(sub) != 15:
        raise SystemExit(f'{dataset} {family}: {len(sub)} filas')
    return 100 * mean(float(r[key]) for r in sub)

def close(got, expected, label):
    if abs(got - expected) > 0.015:
        raise SystemExit(f'{label}: {got:.4f} != {expected}')

fam = rows('familias_l2bloque.csv')
for dataset, family, acc, f1 in [
    ('HVDGlaucoma', 'classic6', 77.78, 74.56),
    ('HVDGlaucoma', 'pretrained16', 84.35, 80.51),
    ('HVDGlaucoma', 'complete22', 85.96, 82.68),
    ('OcularToxoplasmosis', 'classic6', 61.48, 55.05),
    ('OcularToxoplasmosis', 'pretrained16', 81.03, 73.36),
    ('OcularToxoplasmosis', 'complete22', 83.21, 76.19),
]:
    close(avg(fam, dataset, family), acc, family + ' acc')
    close(avg(fam, dataset, family, 'macro_f1'), f1, family + ' f1')

for dataset, expected in [('HVDGlaucoma', 86.00), ('OcularToxoplasmosis', 83.38)]:
    sub = [r for r in fam if r['dataset'] == dataset and r['family'] == 'complete22']
    close(100 * mean(float(r['accuracy_C1']) for r in sub), expected, dataset + ' C1')
    if sum(r['C'] == '1' for r in sub) != 13:
        raise SystemExit(dataset + ' C interno distinto de 13 veces C=1')

doble = rows('familias_doble_l2.csv')
close(avg(doble, 'HVDGlaucoma', 'complete22', 'accuracy_C1'), 80.12, 'doble C1 gla')
close(avg(doble, 'OcularToxoplasmosis', 'complete22', 'accuracy_C1'), 74.46, 'doble C1 tox')
close(avg(doble, 'HVDGlaucoma', 'complete22'), 84.87, 'doble C gla')
close(avg(doble, 'OcularToxoplasmosis', 'complete22'), 82.73, 'doble C tox')

raw = rows('familias_sin_l2.csv')
close(avg(raw, 'HVDGlaucoma', 'complete22'), 75.17, 'raw gla')
close(avg(raw, 'OcularToxoplasmosis', 'complete22'), 33.49, 'raw tox')
close(avg(raw, 'HVDGlaucoma', 'pretrained16'), 84.61, 'raw pre gla')
close(avg(raw, 'OcularToxoplasmosis', 'pretrained16'), 82.24, 'raw pre tox')

rf = rows('retfound.csv')
for dataset, family, acc in [
    ('HVDGlaucoma', 'retfound', 74.13),
    ('HVDGlaucoma', 'dinov2_l', 75.59),
    ('HVDGlaucoma', 'pretrained17', 84.92),
    ('HVDGlaucoma', 'complete23', 86.13),
    ('OcularToxoplasmosis', 'retfound', 67.24),
    ('OcularToxoplasmosis', 'dinov2_l', 78.76),
    ('OcularToxoplasmosis', 'pretrained17', 82.24),
    ('OcularToxoplasmosis', 'complete23', 83.13),
]:
    close(avg(rf, dataset, family), acc, family)

b = json.loads((BASE / 'deepdrid_b_familias.json').read_text())
chosen = {r['family']: r for r in b if r['chosen']}
close(100 * chosen['complete22']['accuracy'], 82.25, 'B complete22')
close(100 * chosen['pretrained16']['accuracy'], 82.50, 'B pretrained16')
rb = json.loads((BASE / 'deepdrid_b_retfound.json').read_text())
chosen = {r['family']: r for r in rb if r['chosen']}
close(100 * chosen['retfound']['accuracy'], 79.00, 'B retfound')
close(100 * chosen['dinov2_l']['accuracy'], 82.50, 'B dinov2_l')
print('posteriores OK')
