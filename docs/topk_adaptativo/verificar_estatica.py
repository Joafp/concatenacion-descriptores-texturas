"""Verifica medias de métricas agregadas, con igual peso por conjunto.

Los hashes de predicciones y selecciones en estatica_texturas.csv son trazas
de la auditoría de origen. No se distribuyen predicciones. Aquí se comprueban
los CSV públicos y se reproducen sus agregaciones sin ningún archivo privado.
"""
import csv
import hashlib
import math
from statistics import mean
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HASHES = {'estatica_texturas.csv': '4d4c43dde1ad993114a32045bb27ca2eca4423cb015db54c2234cb6195152ef8', 'seleccion_condiciones.csv': '6869a17ad346012e967c062ebcac00c2223ef35d5a37489b59a86b177bcb8085', 'estatica_medias.csv': '1a769034260de5981e70b1352a2737f34a1d4037fb358a86f41ca21126e48f73'}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    b = (ROOT / name).read_bytes().replace(b'\r\n', b'\n')
    check(hashlib.sha256(b).hexdigest() == HASHES[name], name)
    return list(csv.DictReader(b.decode('utf-8').splitlines()))


def calculate(static, adaptive):
    pairs = {}
    for r in adaptive:
        if r['family'] != 'texture':
            continue
        k = '__'.join(r[i] for i in ('dataset', 'classifier', 'seed', 'outer_fold'))
        check(k not in pairs, k)
        pairs[k] = {'adaptive_direct': dict(dataset=r['dataset'], n=r['n_test'], k=r['k'],
                                           accuracy=r['direct_accuracy'], macro_f1=r['direct_macro_f1'])}
    check(len(pairs) == 27 and len(static) == 135, 'cobertura')
    for row in static:
        k, m = row['key'], row['method']
        check(k == row['dataset']+'__svm__42__'+row['outer_fold'], k)
        check(m not in pairs[k] and row['n'] == pairs[k]['adaptive_direct']['n'], k)
        pairs[k][m] = row
    methods = ['individual', 'complete22', 'gfs', 'topk', 'top4', 'adaptive_direct']
    for k, p in pairs.items():
        check(set(p) == set(methods), k)
        check([int(p[m]['k']) for m in ('individual','complete22','top4')] == [1,22,4], k)
        check(all(p[m]['k_gfs'] == p['topk']['k'] == p['gfs']['k']
                  and p[m]['selection_sha256'] == p['gfs']['selection_sha256']
                  for m in methods[:-1]), k)
    datasets = sorted({p['gfs']['dataset'] for p in pairs.values()})
    check(len(datasets) == 6, 'conjuntos')
    summary = []
    for d in datasets:
        group = [p for p in pairs.values() if p['gfs']['dataset'] == d]
        line = dict(dataset=d, n_conditions=len(group))
        for col in ('accuracy', 'macro_f1', 'k'):
            for m in methods:
                line[m+'_'+col] = mean(float(p[m][col]) for p in group)
            if col != 'k':
                for a,b in [('topk','gfs'), ('adaptive_direct','complete22')]:
                    line[a+'_minus_'+b+'_'+col+'_pp'] = mean(
                        100*(float(p[a][col])-float(p[b][col])) for p in group)
        summary.append(line)
    total = dict(dataset='Texturas', n_conditions=27)
    for col in list(summary[0])[2:]:
        total[col] = mean(r[col] for r in summary)
    return summary + [total]


def main():
    data = calculate(read('estatica_texturas.csv'), read('seleccion_condiciones.csv'))
    saved = read('estatica_medias.csv')
    check(len(saved) == len(data), 'filas')
    for actual, expected in zip(data, saved):
        check(actual['dataset'] == expected['dataset'], 'conjunto')
        for col in actual:
            if col != 'dataset':
                check(math.isclose(actual[col], float(expected[col]), rel_tol=0, abs_tol=1e-10), col)
        print(actual['dataset'], 'diferencias de exactitud (pp), Top-k menos GFS y adaptativo menos Completa-22',
              round(actual['topk_minus_gfs_accuracy_pp'], 4),
              round(actual['adaptive_direct_minus_complete22_accuracy_pp'], 4))
    print('OK. 27 condiciones de texturas con cinco métodos estáticos y Top-k adaptativo directo.')


if __name__ == '__main__':
    main()
