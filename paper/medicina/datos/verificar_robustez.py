"""Robustez descriptiva. Ejecutar sin argumentos para verificar, o --generar
para reconstruir robustez.csv. Diferencias en puntos porcentuales de
Completa-22 menos Individual, calculadas antes del redondeo. Los recuentos
son por partición y no suponen independencia de los pliegues repetidos.
"""
import argparse
import csv
from io import StringIO
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
DATASETS = ('HVDGlaucoma', 'OcularToxoplasmosis', 'DeepDRiD')
SEEDS = (42, 123, 2026)
HEADS = ('svm', 'resmlp')
METRICS = ('accuracy', 'macro_f1')


def load():
    values = {}
    with (ROOT / 'condiciones.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            key = row['dataset'], row['classifier'], int(row['seed']), int(row['outer_fold'])
            if key in values:
                raise ValueError(('Partición duplicada', key))
            values[key] = {}
            for metric in METRICS:
                full = float(row['full_'+metric])
                individual = float(row['individual_'+metric])
                if not (0 <= full <= 1 and 0 <= individual <= 1):
                    raise ValueError(('Métrica fuera de intervalo', key, metric))
                values[key][metric] = 100*(full-individual)
    expected = {(d, h, s, f) for d in DATASETS[:2] for h in HEADS
                for s in SEEDS for f in range(5)}
    expected.update(('DeepDRiD', h, 42, 0) for h in HEADS)
    if set(values) != expected:
        raise ValueError(('Particiones faltantes o imprevistas', set(values) ^ expected))
    return values


def report(values):
    rows = []
    averages = {}
    for d in DATASETS:
        for h in HEADS:
            for m in METRICS:
                deltas = [(s, scores[m]) for (ds, head, s, f), scores in values.items()
                          if (ds, head) == (d, h)]
                averages[d, h, m] = mean(x for s, x in deltas)
                if d == 'DeepDRiD':
                    continue
                row = dict(dataset=d, classifier=h, metric=m)
                for seed in SEEDS:
                    row[f'seed_{seed}_pp'] = f'{mean(x for s, x in deltas if s == seed):.8f}'
                row['mean_pp'] = f'{averages[d,h,m]:.8f}'
                row['wins'] = sum(x > 0 for s, x in deltas)
                row['ties'] = sum(x == 0 for s, x in deltas)
                row['losses'] = sum(x < 0 for s, x in deltas)
                rows.append(row)
    print('Media sin una colección, igual peso para las dos restantes (pp)')
    print('Excluida,clasificador,exactitud,macro_F1')
    for d in DATASETS:
        for h in HEADS:
            pair = [mean(averages[t,h,m] for t in DATASETS if t != d) for m in METRICS]
            print(d, h, *(f'{v:.6f}' for v in pair), sep=',')
    buf = StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--generar', action='store_true')
    args = parser.parse_args()
    result = report(load())
    path = ROOT / 'robustez.csv'
    if args.generar:
        with path.open('w', encoding='utf-8', newline='') as stream:
            stream.write(result)
    if path.read_text(encoding='utf-8') != result:
        raise ValueError('robustez.csv no coincide con condiciones.csv')
    print(result, end='')
    print('OK. 62 condiciones, 8 filas de robustez y 6 contrastes de sensibilidad.')


if __name__ == '__main__':
    main()
