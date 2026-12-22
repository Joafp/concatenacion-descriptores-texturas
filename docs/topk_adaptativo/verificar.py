"""Verifica agregados publicados sin imágenes, modelos ni dependencias externas.

Ejecutar con Python 3.9 o posterior. Los IC por paciente se transcriben de la
auditoría. No es posible repetir el remuestreo con los agregados públicos.
"""
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent
HASHES = {
    'azar_texturas': 'd842c4bed678b954b55e9ae5fbc22b24a435e16f78e91753bdb455f87658a342',
    'curvas': '75f07b3e32e47048ee9b5e30177dceb679599fb5f676d31e69badd20762ed4c3',
    'curvas_medias': '5048064a745f7d594241af4949bf64ab2693274926cffd7a57b7d9f7125d619d',
    'intervalos_deepdrid': '0b998657295182633dac54f2f5cf442466fe787aca72b9060cfe8e3132fd5391',
    'pilotos_condiciones': 'a7c069abac8cfe6ddfbf2f1dcd65bf07bf4289df7e3b2efb1cc5b1c086f2246a',
    'pilotos_resumen': '3f54429cec05d50a30fb8551b165d95dcce27770104dddd70c1a49aadbd4f5c8',
    'seleccion_condiciones': '6869a17ad346012e967c062ebcac00c2223ef35d5a37489b59a86b177bcb8085',
    'seleccion_resumen': '0b837c8f2521235217f86f4fe8e9331ea9bef76e9682fd12d1832b63a63591e5',
}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def close(a, b):
    check(math.isclose(float(a), float(b), abs_tol=1e-10, rel_tol=1e-12), (a, b))


def read(name):
    path = BASE / (name + '.csv')
    # Ignorar la conversión de saltos de línea en Windows.
    data = path.read_bytes().replace(b'\r\n', b'\n')
    check(hashlib.sha256(data).hexdigest() == HASHES[name], name)
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def group(r):
    return r['dataset'] + '__' + r['classifier']


def key(r):
    name = group(r) + '__' + r['seed']
    return name if r['family'] == 'deepdrid' else name + '__' + r['outer_fold']


def avg(rows, col):
    return mean(float(r[col]) for r in rows)


def savings(rows):
    return 100*(1-avg(rows, 'cascade_mean_ms')/avg(rows, 'direct_mean_ms'))


def table(name):
    rows = read(name + '_condiciones')
    by_group = defaultdict(list)
    for r in rows:
        by_group[group(r)].append(r)
        if name == 'pilotos':
            close(r['n_pairs'], 64)
            close(r['saving_pct'], savings([r]))
        else:
            for m in ('accuracy', 'macro_f1'):
                d = float(r['cascade_'+m])-float(r['direct_'+m])
                close(r['delta_'+m+'_pp'], 100*d)
    report = read(name + '_resumen')
    check(len(rows) == len(set(map(key, rows))) == 89, name)
    check(set(by_group) == set(map(group, report)) and len(report) == len(by_group) == 12, name)
    totals = {'n_test_sum_not_independent': 'n_test', 'class_diff_vs_sealed': 'class_diff_vs_sealed',
              'nonmae_fail_comparisons': 'nonmae_fail', 'mae_fail_comparisons': 'mae_fail'}
    for line in report:
        part = by_group[group(line)]
        for col, value in line.items():
            if col in ('dataset', 'classifier'):
                continue
            if col in totals:
                expected = sum(int(r[totals[col]]) for r in part)
            elif col == 'saving_pct':
                expected = savings(part)
            elif col == 'n_conditions':
                expected = len(part)
            else:
                expected = avg(part, 'k' if col == 'k_mean' else col)
            close(value, expected)
    return rows, by_group


def curves(name):
    result = defaultdict(list)
    for r in read(name):
        x = result[r['id']]
        close(r['k'], len(x)+1)
        v = float(r['macro_f1_interno'])
        if x:
            close(r['cambio_vs_anterior_pp'], 100*(v-x[-1]))
        x.append(v)
    check(all(len(x) == 22 for x in result.values()), name)
    return result


def verify():
    rows, groups = table('seleccion')
    pilots, _ = table('pilotos')
    check({key(r): r['k'] for r in rows} == {key(r): r['k'] for r in pilots}, 'pilotos')
    tex = [r for r in rows if r['family'] == 'texture']
    tg = sorted(set(map(group, tex)))
    check(len(tex) == 27 and len(tg) == 6, 'texturas')
    x = curves('curvas')
    y = curves('curvas_medias')
    check(set(x) == set(map(key, rows)) and set(y) == set(groups) | {'Texturas'}, 'curvas')
    for r in rows:
        v = x[key(r)]
        close(r['k'], 1+v.index(max(v)))
    for g, part in groups.items():
        for j in range(22):
            close(y[g][j], mean(x[key(r)][j] for r in part))
    z = y['Texturas']
    for j in range(22):
        close(z[j], mean(y[g][j] for g in tg))
    xt = [x[key(r)] for r in tex]
    print('Texturas, macro-F1 interno (%)', ' '.join(f'{100*v:.4f}' for v in z))
    print('Máximo medio en k', 1+z.index(max(z)))
    print('k=4 seleccionado', sum(r['k']=='4' for r in tex), '/27')
    print('Caídas 4 a 5', sum(v[4]<v[3] for v in xt))
    print('Primera caída 4 a 5', sum(v[0]<=v[1]<=v[2]<=v[3]>v[4] for v in xt))
    for r in tex:
        q = float(r['query_fraction'])
        close(r['random_expected_accuracy'], (1-q)*float(r['base_accuracy'])+q*float(r['direct_accuracy']))
    control = read('azar_texturas')
    check(sorted(r['dataset']+'__svm' for r in control) == tg, 'azar')
    for r in control:
        part = groups[r['dataset']+'__svm']
        close(r['n_conditions'], len(part))
        for m in ('cascade_accuracy', 'random_expected_accuracy'):
            close(r[m], avg(part, m))
    for col in ('k', 'mean_blocks', 'direct_accuracy', 'cascade_accuracy', 'random_expected_accuracy'):
        print('Texturas', col, mean(avg(groups[g], col) for g in tg))
    print('Margen menos azar (pp)', 100*(avg(control,'cascade_accuracy')-avg(control,'random_expected_accuracy')))
    for r in read('intervalos_deepdrid'):
        close(r['observed'], groups['DeepDRiD__'+r['classifier']][0][r['metric']])
        check(float(r['low']) <= float(r['high']), 'IC')
    pt = [r for r in pilots if r['family']=='texture']
    print('Ahorro en pilotos de texturas (%)', savings(pt))
    print('Sin Soil pliegue 0 (%)', savings([r for r in pt if (r['dataset'],r['outer_fold']) != ('SoilOriginal','0')]))
    print('OK. 89 condiciones, 5696 pares de llamadas y 1958 puntuaciones internas.')


if __name__ == '__main__':
    verify()
