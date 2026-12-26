"""Verifica agregados del cierre: reajustes, matrices y extremos de C. Sin predicciones individuales."""
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent
SUP = BASE.parent / "suplemento" / "datos"


def rows(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def close(got, expected, label, tol=0.015):
    if abs(got - expected) > tol:
        raise SystemExit(f"{label}: {got:.4f} != {expected}")


ref = json.loads((SUP / "reajustes_resumen.json").read_text())
want = {
    ("HVDGlaucoma", "complete22"): (85.96, 86.24, 86.00, 86.13),
    ("HVDGlaucoma", "pretrained16"): (84.35, 84.40, 84.33, 84.22),
    ("OcularToxoplasmosis", "complete22"): (83.21, 83.21, 83.38, 83.54),
    ("OcularToxoplasmosis", "pretrained16"): (81.03, 81.59, 82.56, 82.48),
}
for item in ref["summaries"]:
    key = (item["dataset"], item["family"])
    a, b, c1a, c1b = want[key]
    label = f"{key[0]} {key[1]}"
    close(item["acc_originalnorm"], a, label + " originalnorm")
    close(item["acc_retfound"], b, label + " retfound")
    close(item["acc_C1_originalnorm"], c1a, label + " C1 originalnorm")
    close(item["acc_C1_retfound"], c1b, label + " C1 retfound")
    if item["folds_truth_diff"] or item["folds_row_diff"] or item["folds_svd_diff"]:
        raise SystemExit(f"{label}: particiones o SVD distintas")
gla = next(s for s in ref["summaries"] if s["dataset"] == "HVDGlaucoma" and s["family"] == "complete22")
if gla["folds_pred_diff"] != 15 or gla["folds_same_C_pred_diff"] != 12:
    raise SystemExit("glaucoma complete22: el patrón de predicciones cambió")

mats = rows(SUP / "matrices_confusion.csv")
mets = rows(SUP / "metricas_clase.csv")
grouped = defaultdict(list)
for r in mats:
    grouped[(r["source"], r["dataset"], r["classifier"], r["method"])].append(r)
for key, cells in grouped.items():
    total = sum(int(c["count"]) for c in cells)
    n = int(cells[0]["n_predictions"])
    if total != n:
        raise SystemExit(f"{key}: suma {total} != {n}")
    by_true = defaultdict(int)
    for c in cells:
        by_true[c["true_class"]] += int(c["count"])
        support = int(c["row_support"])
        pct = float(c["row_percent"])
        if support and abs(pct - 100.0 * int(c["count"]) / support) > 1e-9:
            raise SystemExit(f"{key}: porcentaje de fila")
    for c in cells:
        if int(c["row_support"]) != by_true[c["true_class"]]:
            raise SystemExit(f"{key}: soporte")

for r in mets:
    support = int(r["support"])
    tp, fp, fn, tn = int(r["tp"]), int(r["fp"]), int(r["fn"]), int(r["tn"])
    n = int(r["n_predictions"])
    if tp + fn != support or tp + fp + fn + tn != n:
        raise SystemExit(f"conteos {r['source']} {r['method']} {r['class_name']}")
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / support if support else 0.0
    spec = tn / (tn + fp) if tn + fp else 0.0
    f1 = 0.0 if prec + rec == 0 else 2 * prec * rec / (prec + rec)
    for got, exp, name in [
        (float(r["precision"]), prec, "precision"),
        (float(r["recall"]), rec, "recall"),
        (float(r["specificity"]), spec, "specificity"),
        (float(r["f1"]), f1, "f1"),
    ]:
        if abs(got - exp) > 1e-12:
            raise SystemExit(f"{name} {r['source']} {r['method']} {r['class_name']}")

# Sensibilidad agrupada de la repetición SVM Completa-22 en glaucoma.
rep = [r for r in mets if r["source"] == "medical_repeat" and r["dataset"] == "HVDGlaucoma" and r["classifier"] == "svm" and r["method"] == "complete22"]
if [int(r["n_predictions"]) for r in rep] != [4608, 4608, 4608]:
    raise SystemExit("denominador glaucoma")
close(100 * float(rep[0]["recall"]), 92.15, "sens avanzado agrupada", tol=0.02)

crows = rows(SUP / "c_extremos_resumen.csv")
def crow(campaign, dataset, family):
    found = [r for r in crows if r["campaign"] == campaign and r["dataset"] == dataset and r["family"] == family]
    if len(found) != 1:
        raise SystemExit(f"falta C {campaign} {dataset} {family}")
    return found[0]

r = crow("l2_bloque", "HVDGlaucoma", "complete22")
if int(r["n_C_100"]) != 1 or int(r["n_C_0_01"]) != 0:
    raise SystemExit("C borde originalnorm glaucoma complete22")
r = crow("doble_l2", "HVDGlaucoma", "complete22")
if int(r["n_C_100"]) != 7:
    raise SystemExit("C borde doble L2 glaucoma complete22")
r = crow("sin_l2", "OcularToxoplasmosis", "complete22")
if int(r["n_C_0_01"]) != 15 or int(r["n_plateau"]) != 15:
    raise SystemExit("C borde raw toxo complete22")
print("cierre OK")
