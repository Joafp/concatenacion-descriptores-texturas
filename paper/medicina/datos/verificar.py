"""Verificar con Python estándar las tablas médicas sin acceder a imágenes.

Las métricas son proporciones en [0,1]. Los descriptores conservan la clave
del ranking congelado. archived_inner_f1 procede del archivo nested para
glaucoma y toxoplasmosis. En DeepDRiD se usan solo agregados y la selección
interna, sin una segunda fuente de macro-F1 interno ni una repetición.
"""
from collections import defaultdict
import csv
import hashlib
from itertools import product
from math import isclose
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent
HASHES = {
    'condiciones': '20a52beae9a7cf578c9cd2caeac6785198283dcb9ae1b994a9f487f09626f9d3',
    'repeticion_condiciones': '9f5260ee395aaf4fbe9993585294377612f7a8a40d4024847d9c19b2ca901dd5',
    'resumen': '2fd6f29269c43dbc04f9b5c52375ffd6686f81437f486f8f69c4497b18a4b0b7',
    'sensibilidad': '825ca128952cf8b57657eb0634b92b3368db65447a41ec97104aea5011d1c258',
    'validacion_condiciones': '2bf12876e72d513fe28b19bc763a4182b26ee335e067c20d08e30aeddbbcacec',
    'validacion_interna_por_descriptor': '32f430fe9bc14ff61b251122f41ba92ebe618c33495a07932891dfe26d82d5b8',
}
METRICS = ('individual_accuracy', 'full_accuracy', 'individual_macro_f1', 'full_macro_f1')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def equal(x, y):
    check(isclose(float(x), float(y), rel_tol=0, abs_tol=1e-10), (x, y))


def read(name):
    path = BASE / (name+'.csv')
    content = path.read_bytes().replace(b'\r\n', b'\n')
    check(hashlib.sha256(content).hexdigest() == HASHES[name], name)
    return list(csv.DictReader(content.decode('utf-8').splitlines()))


def group(r):
    return r['dataset'], r['classifier']


def key(r):
    return group(r) + (r['seed'], r['outer_fold'])


def wilcoxon(d):
    """Bilateral exacto sin ceros ni empates. Una diferencia por conjunto."""
    vals = sorted(map(abs, d))
    check(len(d) == len(set(vals)) == 3 and vals[0] > 0, d)
    ranks = [vals.index(abs(v))+1 for v in d]
    total = sum(ranks)
    positive = sum(r for r, v in zip(ranks, d) if v > 0)
    w = min(positive, total-positive)
    sums = [sum(r*b for r, b in zip(ranks, bits)) for bits in product((0, 1), repeat=3)]
    return w, mean(min(x, total-x) <= w for x in sums)


def summary(rows, name):
    groups = defaultdict(list)
    for row in rows:
        groups[group(row)].append(row)
    lines = read(name)
    check(len(lines) == len(groups) and set(map(group, lines)) == set(groups), name)
    for line in lines:
        sub = groups[group(line)]
        equal(len(sub), line['n_conditions'])
        equal(len(sub), 1 if line['dataset'] == 'DeepDRiD' else 15)
        for m in METRICS:
            equal(mean(float(r[m]) for r in sub), line[m])
        if name == 'resumen':
            equal(mean(int(r['dimension']) for r in sub), line['mean_dimension'])
        print(name, *group(line), *(round(100*float(line[m]), 4) for m in METRICS))
    return lines


def main():
    base = read('condiciones')
    repeat = read('repeticion_condiciones')
    check(len(base) == len(set(map(key, base))) == 62, 'condiciones')
    check(len(repeat) == 60 and set(map(key, repeat)) ==
          {key(r) for r in base if r['dataset'] != 'DeepDRiD'}, 'repeticiones')
    estimates = summary(base, 'resumen')
    repeated = summary(repeat, 'sensibilidad')
    original = {key(row): row for row in base}
    for method, expected in [('individual', 7), ('full', 37)]:
        fields = [method + '_accuracy', method + '_macro_f1']
        changed = sum(any(abs(float(row[m]) - float(original[key(row)][m])) > 1e-10
                          for m in fields) for row in repeat)
        check(changed == expected, (method, changed))
        print(method, 'ajustes con cambios', changed, '/ 60')
    for row in repeated:
        base_row, = [b for b in estimates if group(b) == group(row)]
        deltas = [100 * (float(r['full_'+m]) - float(r['individual_'+m]))
                  for m in ('accuracy', 'macro_f1') for r in (base_row, row)]
        print('Tabla 6', *group(row), *(round(v, 2) for v in deltas))
    curves = defaultdict(list)
    descriptors = defaultdict(list)
    for row in read('validacion_condiciones'):
        curves[key(row)].append(row)
        descriptors[group(row)+(row['descriptor'],)].append(row)
    check(set(curves) == set(map(key, base)), 'validación')
    gaps = []
    for row in base:
        scores = curves[key(row)]
        check(len(scores) == len({r['descriptor'] for r in scores}) == 22, key(row))
        equal(sum(int(r['dimension']) for r in scores), 20652)
        chosen, = [r for r in scores if r['selected'] == '1']
        check(chosen['descriptor'] == row['selected'], key(row))
        equal(chosen['dimension'], row['dimension'])
        best = max(float(r['macro_f1']) for r in scores)
        equal(chosen['macro_f1'], best)
        if row['dataset'] != 'DeepDRiD':
            diff = 100*abs(best-float(row['archived_inner_f1']))
            if diff > 1e-8:
                gaps.append(diff)
                print('Diferencia interna (pp), mismo ganador', key(row), round(diff, 5))
    check(len(gaps) == 9, 'contraste con archivo nested')
    print('Máxima diferencia interna (pp)', max(gaps))
    lines = read('validacion_interna_por_descriptor')
    check(len(lines) == len(descriptors) == 132, 'matriz')
    for row in lines:
        part = descriptors.pop(group(row)+(row['descriptor'],))
        equal(row['n_conditions'], len(part))
        equal(row['n_selected'], sum(int(r['selected']) for r in part))
        equal(row['macro_f1_mean'], mean(float(r['macro_f1']) for r in part))
        check(all(row['dimension'] == r['dimension'] for r in part), 'dimensión')
    for classifier in ('svm', 'resmlp'):
        for metrica in ('accuracy','macro_f1'):
            delta = [float(r['full_'+metrica])-float(r['individual_'+metrica])
                     for r in estimates if r['classifier'] == classifier]
            w, p = wilcoxon(delta)
            print(classifier, metrica, 'Wilcoxon bilateral exacto, n=3, W=', w, 'p=', p)
    print('OK. 62 selecciones y 60 controles independientes.')


if __name__ == '__main__':
    main()
