"""Cotejo de la selección secuencial GFS con las condiciones estáticas.

Fuentes agregadas, sin predicciones ni etiquetas:
med_metodologia_1_4_20261220_v1/recompute/static_conditions.csv (60)
auditoria_transversal_20261222_v1/csv/static_conditions.csv (2 DeepDRiD)
Los pares se verifican a nivel de partición. La coincidencia de agregados
no prueba identidad de predicciones por imagen. Todas las métricas están
expresadas como proporciones en los archivos y como porcentajes al imprimir.
"""
from pathlib import Path
from statistics import mean
import csv
import hashlib
import math

ROOT = Path(__file__).resolve().parent
DATASETS = ('HVDGlaucoma', 'OcularToxoplasmosis', 'DeepDRiD')
MODELS = ('svm', 'resmlp')
REF = ('individual_accuracy', 'full_accuracy', 'individual_macro_f1', 'full_macro_f1')
VALUES = ('gfs_accuracy', 'gfs_macro_f1', 'gfs_k')
SHA256 = '0c9d43e63626096530844bbc4531ed06c7b48e5dbc49cc43ff45c6efadf75832'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def rows(filename):
    path = ROOT / filename
    content = path.read_bytes().replace(b'\r\n', b'\n')
    if filename == 'gfs.csv':
        require(hashlib.sha256(content).hexdigest() == SHA256, 'SHA-256 de gfs.csv')
    indexed = {}
    for r in csv.DictReader(content.decode('utf-8').splitlines()):
        key = r['dataset'], r['classifier'], int(r['seed']), int(r['outer_fold'])
        require(key not in indexed, ('Duplicado', key))
        indexed[key] = r
    return indexed


def display(head, dataset, x):
    print(f'{head},{dataset},{100*x[0]:.6f},{100*x[1]:.6f},{x[2]:.6f}')


def main():
    base = rows('condiciones.csv')
    gfs = rows('gfs.csv')
    wanted = {(ds, h, s, f) for ds in DATASETS[:2] for h in MODELS
              for s in (42, 123, 2026) for f in range(5)}
    wanted.update(('DeepDRiD', h, 42, 0) for h in MODELS)
    require(set(base) == set(gfs) == wanted, 'Cobertura')
    for key, r in gfs.items():
        for col in REF:
            require(math.isclose(float(r[col]), float(base[key][col]),
                                 abs_tol=1e-12, rel_tol=0), (key, col))
        require(1 <= int(r['gfs_k']) <= 8, key)
        require(all(0 <= float(r[c]) <= 1 for c in VALUES[:2]), key)
    print('clasificador,colección,exactitud_pct,macro_f1_pct,k_medio')
    for h in MODELS:
        summaries = []
        for d in DATASETS:
            block = [r for k, r in gfs.items() if k[:2] == (d, h)]
            values = [mean(float(r[c]) for r in block) for c in VALUES]
            display(h, d, values)
            summaries.append(values)
        display(h, 'Media por colección', list(map(mean, zip(*summaries))))
    with (ROOT / 'gfs_repeticion.csv').open() as stream:
        repeat = {r['key']: r for r in csv.DictReader(stream)}
    changes = 0
    expected = set()
    for (dataset, model, seed, fold), original in gfs.items():
        if dataset == 'DeepDRiD':
            continue
        idx = f'{dataset}__{model}__{seed}__{fold}'
        expected.add(idx)
        changes += any(abs(float(original['gfs_' + m]) - float(repeat[idx][m])) > 1e-10
                       for m in ('accuracy', 'macro_f1'))
    require(expected == set(repeat) and changes == 29, 'Repetición GFS')
    print('Repetición GFS con cambios', changes, '/', len(repeat))
    print('OK. 62 condiciones con 248 métricas de referencia coincidentes.')


if __name__ == '__main__':
    main()
