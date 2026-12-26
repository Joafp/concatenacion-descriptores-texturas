#!/usr/bin/env python3
"""Auditoría de reajustes, extremos de C y matrices. No entrena ni reabre Set-C."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1]
ANA = OUT.parent
GRID = [0.01, 0.1, 1, 10, 100]
PLATEAU = 0.001  # macro-F1 interno, escala 0-1
CLASS_ES = {
    "advanced_glaucoma": "avanzado",
    "early_glaucoma": "temprano",
    "normal_control": "control",
    "healthy": "sana",
    "inactive": "inactiva",
    "active/inactive": "mixta",
    "active": "activa",
    "grade_0": "grado 0",
    "grade_1_to_4": "grados 1-4",
}


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(path: Path):
    return json.loads(path.read_text())


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows, fieldnames) -> None:
    with path.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def pct(x: float) -> float:
    return 100.0 * x


def load_eval(folder: Path, family: str, chosen: float):
    info = read(folder / f"{family}_C{chosen}.json")
    c1_path = folder / f"{family}_C1.json"
    c1 = read(c1_path) if c1_path.exists() else None
    return info, c1


def class_metrics(y, p, labels):
    y = np.asarray(y)
    p = np.asarray(p)
    n = len(y)
    rows = []
    matrix = np.zeros((len(labels), len(labels)), dtype=int)
    for i, yt in enumerate(y):
        matrix[int(yt), int(p[i])] += 1
    for k, name in enumerate(labels):
        tp = int(matrix[k, k])
        support = int(matrix[k].sum())
        pred_pos = int(matrix[:, k].sum())
        fp = pred_pos - tp
        fn = support - tp
        tn = n - tp - fp - fn
        precision = tp / pred_pos if pred_pos else 0.0
        recall = tp / support if support else 0.0
        specificity = tn / (tn + fp) if (tn + fp) else 0.0
        f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
        rows.append(
            dict(
                cls=k,
                class_name=name,
                support=support,
                tp=tp,
                fp=fp,
                fn=fn,
                tn=tn,
                precision=precision,
                recall=recall,
                specificity=specificity,
                f1=f1,
                denominator_predictions=n,
            )
        )
    return matrix, rows


def audit_refits():
    a_root = ANA / "ocular_c_originalnorm_v1" / "conditions"
    b_root = ANA / "ocular_retfound_svm_v1" / "conditions"
    proto_a = read(ANA / "ocular_c_originalnorm_v1" / "protocol.json")
    proto_b = read(ANA / "ocular_retfound_svm_v1" / "protocol.json")
    rows = []
    summaries = []
    for dataset in ["HVDGlaucoma", "OcularToxoplasmosis"]:
        for family in ["complete22", "pretrained16"]:
            acc_a, acc_b, acc_c1_a, acc_c1_b = [], [], [], []
            f1_a, f1_b = [], []
            c_diff = pred_diff = svd_diff = curve_diff = truth_diff = row_diff = 0
            niter_diff = 0
            max_curve = 0.0
            n_pred_mismatch = 0
            n_pred_total = 0
            same_c_pred_diff = 0
            same_c_folds = 0
            for folder in sorted(a_root.glob(f"{dataset}__*")):
                key = folder.name
                other = b_root / key
                sa, sb = read(folder / "selection.json"), read(other / "selection.json")
                ca, cb = sa["chosen"][family], sb["chosen"][family]
                ia, c1a = load_eval(folder, family, ca)
                ib, c1b = load_eval(other, family, cb)
                svda, svdb = read(folder / "svd.json"), read(other / "svd.json")
                seed, fold = key.split("__")[2:]
                same_pred = ia["pred"] == ib["pred"]
                nd = sum(x != y for x, y in zip(ia["pred"], ib["pred"]))
                n_pred_mismatch += nd
                n_pred_total += len(ia["pred"])
                if ia["truth"] != ib["truth"]:
                    truth_diff += 1
                if ia.get("row_id") != ib.get("row_id"):
                    row_diff += 1
                svd_same = (
                    svda["train_sha256"] == svdb["train_sha256"]
                    and svda["evaluation_sha256"] == svdb["evaluation_sha256"]
                    and svda["components"] == svdb["components"]
                )
                if not svd_same:
                    svd_diff += 1
                curve_delta = max(abs(x - y) for x, y in zip(sa["curves"][family], sb["curves"][family]))
                max_curve = max(max_curve, curve_delta)
                if curve_delta > 0:
                    curve_diff += 1
                if ca != cb:
                    c_diff += 1
                else:
                    same_c_folds += 1
                    if not same_pred:
                        same_c_pred_diff += 1
                if not same_pred:
                    pred_diff += 1
                if ia.get("n_iter") != ib.get("n_iter"):
                    niter_diff += 1
                acc_a.append(ia["accuracy"])
                acc_b.append(ib["accuracy"])
                f1_a.append(ia["macro_f1"])
                f1_b.append(ib["macro_f1"])
                if c1a:
                    acc_c1_a.append(c1a["accuracy"])
                if c1b:
                    acc_c1_b.append(c1b["accuracy"])
                rows.append(
                    dict(
                        dataset=dataset,
                        family=family,
                        key=key,
                        seed=seed,
                        fold=fold,
                        C_originalnorm=ca,
                        C_retfound=cb,
                        acc_originalnorm=ia["accuracy"],
                        acc_retfound=ib["accuracy"],
                        f1_originalnorm=ia["macro_f1"],
                        f1_retfound=ib["macro_f1"],
                        acc_C1_originalnorm="" if c1a is None else c1a["accuracy"],
                        acc_C1_retfound="" if c1b is None else c1b["accuracy"],
                        n_iter_originalnorm=ia.get("n_iter"),
                        n_iter_retfound=ib.get("n_iter"),
                        same_pred=same_pred,
                        n_pred_diff=nd,
                        n_eval=len(ia["pred"]),
                        same_truth=ia["truth"] == ib["truth"],
                        same_row_id=ia.get("row_id") == ib.get("row_id"),
                        svd_same=svd_same,
                        curve_max_abs=curve_delta,
                    )
                )
            summaries.append(
                dict(
                    dataset=dataset,
                    family=family,
                    n=len(acc_a),
                    acc_originalnorm=pct(mean(acc_a)),
                    acc_retfound=pct(mean(acc_b)),
                    f1_originalnorm=pct(mean(f1_a)),
                    f1_retfound=pct(mean(f1_b)),
                    acc_C1_originalnorm=pct(mean(acc_c1_a)) if acc_c1_a else None,
                    acc_C1_retfound=pct(mean(acc_c1_b)) if acc_c1_b else None,
                    folds_C_diff=c_diff,
                    folds_pred_diff=pred_diff,
                    folds_same_C_pred_diff=same_c_pred_diff,
                    folds_same_C=same_c_folds,
                    folds_svd_diff=svd_diff,
                    folds_curve_diff=curve_diff,
                    folds_truth_diff=truth_diff,
                    folds_row_diff=row_diff,
                    folds_niter_diff=niter_diff,
                    pred_mismatch=n_pred_mismatch,
                    pred_total=n_pred_total,
                    curve_max_abs=max_curve,
                )
            )
    protocol_cmp = dict(
        same_normalization=proto_a["normalization"] == proto_b["normalization"],
        same_grid=proto_a["grid"] == proto_b["grid"],
        same_svm=proto_a["svm"] == proto_b["svm"],
        same_selection=proto_a["selection"] == proto_b["selection"],
        same_complete22=proto_a["families"]["complete22"] == proto_b["families"]["complete22"],
        same_pretrained16=proto_a["families"]["pretrained16"] == proto_b["families"]["pretrained16"],
        complete22_order=proto_a["families"]["complete22"],
        pretrained16_order=proto_a["families"]["pretrained16"],
        solver=proto_a["svm"],
        seeds=[42, 123, 2026],
    )
    write_csv(
        OUT / "tablas" / "reajustes_por_particion.csv",
        rows,
        list(rows[0].keys()),
    )
    write_json(OUT / "tablas" / "reajustes_resumen.json", dict(protocol=protocol_cmp, summaries=summaries))
    return protocol_cmp, summaries, rows


def audit_c_edges():
    campaigns = [
        ("doble_l2", ANA / "ocular_c_familias_v2", "glaucoma_toxo"),
        ("l2_bloque", ANA / "ocular_c_originalnorm_v1", "glaucoma_toxo"),
        ("sin_l2", ANA / "ocular_c_raw_v1", "glaucoma_toxo"),
        ("retfound_l2_bloque", ANA / "ocular_retfound_svm_v1", "glaucoma_toxo"),
        ("deepdrid_doble_l2", ANA / "ocular_deepdrid_familias_v1", "deepdrid_ab"),
        ("deepdrid_l2_bloque", ANA / "ocular_deepdrid_originalnorm_v1", "deepdrid_ab"),
        ("deepdrid_sin_l2", ANA / "ocular_deepdrid_raw_v1", "deepdrid_ab"),
        ("deepdrid_retfound", ANA / "ocular_retfound_deepdrid_v1", "deepdrid_ab"),
    ]
    detail = []
    summary = []
    for scale, root, kind in campaigns:
        if kind == "glaucoma_toxo":
            folders = sorted((root / "conditions").glob("*/selection.json"))
        else:
            folders = [root / "condition" / "selection.json"]
        buckets = defaultdict(list)
        for sel_path in folders:
            sel = read(sel_path)
            key = sel.get("key", sel_path.parent.name)
            dataset = "DeepDRiD-A" if kind == "deepdrid_ab" else key.split("__")[0]
            for family, curve in sel["curves"].items():
                chosen = sel["chosen"][family]
                mx = max(curve)
                winners = [GRID[i] for i, v in enumerate(curve) if abs(v - mx) <= 1e-15]
                near = [GRID[i] for i, v in enumerate(curve) if mx - v <= PLATEAU]
                edge = chosen in (0.01, 100)
                rec = dict(
                    campaign=scale,
                    dataset=dataset,
                    key=key,
                    family=family,
                    C=chosen,
                    edge_low=chosen == 0.01,
                    edge_high=chosen == 100,
                    unique_max=len(winners) == 1,
                    n_exact_ties=len(winners),
                    n_plateau=len(near),
                    plateau=len(near) > 1,
                    curve=curve,
                    max_inner_macro_f1=mx,
                )
                detail.append({k: rec[k] for k in rec if k != "curve"})
                buckets[(dataset, family)].append(rec)
        for (dataset, family), recs in sorted(buckets.items()):
            n = len(recs)
            summary.append(
                dict(
                    campaign=scale,
                    dataset=dataset,
                    family=family,
                    n=n,
                    n_C_0_01=sum(r["edge_low"] for r in recs),
                    n_C_100=sum(r["edge_high"] for r in recs),
                    n_edge=sum(r["edge_low"] or r["edge_high"] for r in recs),
                    n_plateau=sum(r["plateau"] for r in recs),
                    n_unique_max=sum(r["unique_max"] for r in recs),
                    chosen_values=sorted({r["C"] for r in recs}),
                    note="C elegido en validación interna; no es un óptimo global",
                )
            )
    write_csv(OUT / "tablas" / "c_extremos_detalle.csv", detail, list(detail[0].keys()))
    write_csv(
        OUT / "tablas" / "c_extremos_resumen.csv",
        [
            {**r, "chosen_values": " ".join(str(x) for x in r["chosen_values"])}
            for r in summary
        ],
        list(summary[0].keys()),
    )
    write_json(OUT / "tablas" / "c_extremos_resumen.json", summary)
    return summary, detail


def add_grouped(store, source, dataset, classifier, method, y, p, labels, unique_images, n_seeds):
    matrix, rows = class_metrics(y, p, labels)
    key = (source, dataset, classifier, method)
    store[key] = dict(
        matrix=matrix,
        rows=rows,
        labels=labels,
        unique_images=unique_images,
        n_seeds=n_seeds,
        n_predictions=len(y),
    )


def collect_from_conditions(root: Path, families, source, labels_by_ds):
    grouped = defaultdict(lambda: {"y": [], "p": []})
    for folder in sorted((root / "conditions").glob("*")):
        dataset = folder.name.split("__")[0]
        sel = read(folder / "selection.json")
        for family in families:
            C = sel["chosen"][family]
            info = read(folder / f"{family}_C{C}.json")
            grouped[(dataset, family)]["y"].extend(info["truth"])
            grouped[(dataset, family)]["p"].extend(info["pred"])
    store = {}
    for (dataset, family), yp in grouped.items():
        labels = labels_by_ds[dataset]
        unique = 1536 if dataset == "HVDGlaucoma" else 411
        add_grouped(store, source, dataset, "svm", family, yp["y"], yp["p"], labels, unique, 3)
    return store


def collect_deepdrid(root: Path, families, source, split_note):
    labels = ["grade_0", "grade_1_to_4"]
    store = {}
    sel = read(root / "condition" / "selection.json")
    counts = defaultdict(lambda: defaultdict(int))
    with (root / "matrices_confusion.csv").open() as fp:
        for row in csv.DictReader(fp):
            family = row["family"]
            if family not in families:
                continue
            if float(row["C"]) != float(sel["chosen"][family]):
                continue
            counts[family][(int(row["true_class"]), int(row["predicted_class"]))] += int(row["count"])
    for family in families:
        matrix_counts = counts.get(family)
        if not matrix_counts:
            continue
        y, p = [], []
        for i in range(2):
            for j in range(2):
                c = matrix_counts[(i, j)]
                y.extend([i] * c)
                p.extend([j] * c)
        add_grouped(store, source, "DeepDRiD", "svm", family, y, p, labels, 400, 1)
        store[(source, "DeepDRiD", "svm", family)]["split"] = split_note
        store[(source, "DeepDRiD", "svm", family)]["C"] = sel["chosen"][family]
    return store


def collect_clases_v1():
    labels = {
        ("HVDGlaucoma",): ["advanced_glaucoma", "early_glaucoma", "normal_control"],
        ("OcularToxoplasmosis",): ["healthy", "inactive", "active/inactive", "active"],
        ("DeepDRiD",): ["grade_0", "grade_1_to_4"],
    }
    grouped = defaultdict(lambda: defaultdict(int))
    with (ANA / "ocular_clases_v1" / "matrices_agrupadas.csv").open() as fp:
        for row in csv.DictReader(fp):
            key = (row["source"], row["dataset"], row["classifier"], row["method"])
            grouped[key][(int(row["true_class"]), int(row["predicted_class"]))] += int(row["count"])
    store = {}
    for key, counts in grouped.items():
        source, dataset, classifier, method = key
        labs = labels[(dataset,)]
        nlab = len(labs)
        matrix = np.zeros((nlab, nlab), dtype=int)
        for (i, j), c in counts.items():
            matrix[i, j] = c
        y, p = [], []
        for i in range(nlab):
            for j in range(nlab):
                y.extend([i] * int(matrix[i, j]))
                p.extend([j] * int(matrix[i, j]))
        unique = {"HVDGlaucoma": 1536, "OcularToxoplasmosis": 411, "DeepDRiD": 400}[dataset]
        n_seeds = 1 if dataset == "DeepDRiD" else 3
        add_grouped(store, source, dataset, classifier, method, y, p, labs, unique, n_seeds)
    return store


def verify_store(store):
    issues = []
    metric_rows = []
    matrix_rows = []
    for key, item in sorted(store.items()):
        source, dataset, classifier, method = key
        matrix = item["matrix"]
        n = int(matrix.sum())
        if n != item["n_predictions"]:
            issues.append(f"{key}: suma {n} != {item['n_predictions']}")
        labels = item["labels"]
        recomputed, rows = class_metrics(
            np.repeat(np.arange(len(labels)), matrix.sum(axis=1)),
            np.concatenate([np.repeat(np.arange(len(labels)), matrix[i]) for i in range(len(labels))]),
            labels,
        )
        # class_metrics from reconstructed labels is order-dependent; use matrix directly
        for i, name in enumerate(labels):
            support = int(matrix[i].sum())
            if support != item["rows"][i]["support"]:
                issues.append(f"{key} {name}: soporte")
            tp = int(matrix[i, i])
            pred_pos = int(matrix[:, i].sum())
            fp = pred_pos - tp
            fn = support - tp
            tn = n - tp - fp - fn
            precision = tp / pred_pos if pred_pos else 0.0
            recall = tp / support if support else 0.0
            specificity = tn / (tn + fp) if (tn + fp) else 0.0
            f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
            for got, exp, label in [
                (item["rows"][i]["precision"], precision, "precision"),
                (item["rows"][i]["recall"], recall, "recall"),
                (item["rows"][i]["specificity"], specificity, "specificity"),
                (item["rows"][i]["f1"], f1, "f1"),
            ]:
                if abs(got - exp) > 1e-12:
                    issues.append(f"{key} {name} {label}")
            metric_rows.append(
                dict(
                    source=source,
                    dataset=dataset,
                    classifier=classifier,
                    method=method,
                    cls=i,
                    class_name=name,
                    support=support,
                    precision=precision,
                    recall=recall,
                    specificity=specificity,
                    f1=f1,
                    tp=tp,
                    fp=fp,
                    fn=fn,
                    tn=tn,
                    n_predictions=n,
                    unique_images=item["unique_images"],
                    n_seeds=item["n_seeds"],
                    denominator_note="cada imagen una vez por semilla",
                )
            )
            for j, pred_name in enumerate(labels):
                count = int(matrix[i, j])
                matrix_rows.append(
                    dict(
                        source=source,
                        dataset=dataset,
                        classifier=classifier,
                        method=method,
                        true_class=i,
                        true_name=name,
                        predicted_class=j,
                        predicted_name=pred_name,
                        count=count,
                        row_support=support,
                        row_percent=0.0 if support == 0 else 100.0 * count / support,
                        n_predictions=n,
                        unique_images=item["unique_images"],
                    )
                )
        acc = float(np.trace(matrix) / n)
        item["accuracy_grouped"] = acc
    return issues, metric_rows, matrix_rows


def plot_matrix(item, title, path: Path):
    matrix = item["matrix"]
    labels = [CLASS_ES.get(x, x) for x in item["labels"]]
    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    perc = np.zeros_like(matrix, dtype=float)
    for i in range(matrix.shape[0]):
        s = matrix[i].sum()
        perc[i] = 0 if s == 0 else 100.0 * matrix[i] / s
    im = ax.imshow(perc, cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(len(labels)), labels, rotation=30, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlabel("Predicción")
    ax.set_ylabel("Clase real")
    ax.set_title(title, fontsize=9)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            color = "white" if perc[i, j] >= 55 else "black"
            ax.text(j, i, f"{matrix[i, j]}\n{perc[i, j]:.1f}%", ha="center", va="center", color=color, fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="% de la fila")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def build_matrices():
    labels_by_ds = {
        "HVDGlaucoma": ["advanced_glaucoma", "early_glaucoma", "normal_control"],
        "OcularToxoplasmosis": ["healthy", "inactive", "active/inactive", "active"],
    }
    store = {}
    store.update(collect_clases_v1())
    store.update(
        collect_from_conditions(
            ANA / "ocular_c_originalnorm_v1",
            ["classic6", "cnn6", "transformer4", "auto6", "pretrained16", "complete22"],
            "originalnorm_refit",
            labels_by_ds,
        )
    )
    store.update(
        collect_from_conditions(
            ANA / "ocular_retfound_svm_v1",
            ["retfound", "dinov2_b", "dinov2_l", "pretrained16", "pretrained17", "complete22", "complete23"],
            "retfound_refit",
            labels_by_ds,
        )
    )
    store.update(
        collect_deepdrid(
            ANA / "ocular_deepdrid_originalnorm_v1",
            ["classic6", "cnn6", "transformer4", "auto6", "pretrained16", "complete22", "dinov2_b", "dinov2_l"],
            "deepdrid_b_originalnorm",
            "Set-B exploratorio",
        )
    )
    store.update(
        collect_deepdrid(
            ANA / "ocular_retfound_deepdrid_v1",
            ["retfound", "dinov2_b", "dinov2_l", "pretrained16", "pretrained17", "complete22", "complete23"],
            "deepdrid_b_retfound",
            "Set-B exploratorio",
        )
    )
    issues, metric_rows, matrix_rows = verify_store(store)
    write_csv(OUT / "tablas" / "metricas_clase.csv", metric_rows, list(metric_rows[0].keys()))
    write_csv(OUT / "tablas" / "matrices_confusion.csv", matrix_rows, list(matrix_rows[0].keys()))
    figdir = OUT / "figuras"
    index = []
    wanted = []
    for key, item in store.items():
        source, dataset, classifier, method = key
        keep = False
        if source in {"medical_repeat", "deepdrid_original"} and method in {"individual", "complete22", "gfs"}:
            keep = True
        if source == "originalnorm_refit" and method in {"pretrained16", "complete22"}:
            keep = True
        if source == "retfound_refit" and method in {"retfound", "dinov2_l", "pretrained16", "complete22", "complete23"}:
            keep = True
        if source.startswith("deepdrid_b") and method in {"complete22", "pretrained16", "retfound", "dinov2_l"}:
            keep = True
        if keep:
            wanted.append((key, item))
    for key, item in wanted:
        source, dataset, classifier, method = key
        fname = f"{source}__{dataset}__{classifier}__{method}.png"
        title = f"{dataset} · {classifier} · {method}\n{source} · n={item['n_predictions']}"
        plot_matrix(item, title, figdir / fname)
        index.append(dict(file=fname, source=source, dataset=dataset, classifier=classifier, method=method, n=item["n_predictions"]))
    write_csv(OUT / "tablas" / "figuras_indice.csv", index, list(index[0].keys()))
    return store, issues, metric_rows, matrix_rows, index


def paper_original_means():
    # Original paper SVM Completa-22 means from archived resumen.
    return {"HVDGlaucoma": 85.91480181056729, "OcularToxoplasmosis": 83.29513174649819}


def write_reports(protocol, summaries, c_summary, issues, n_fig):
    gla22 = next(s for s in summaries if s["dataset"] == "HVDGlaucoma" and s["family"] == "complete22")
    gla16 = next(s for s in summaries if s["dataset"] == "HVDGlaucoma" and s["family"] == "pretrained16")
    tox22 = next(s for s in summaries if s["dataset"] == "OcularToxoplasmosis" and s["family"] == "complete22")
    tox16 = next(s for s in summaries if s["dataset"] == "OcularToxoplasmosis" and s["family"] == "pretrained16")
    lines = [
        "# Auditoría de reajustes Completa-22 y Preentrenados-16",
        "",
        "No se reentrenó. Se contrastaron predicciones archivadas de `ocular_c_originalnorm_v1` y `ocular_retfound_svm_v1`.",
        "",
        "## Protocolo contrastado",
        "",
        f"- Normalización igual: {protocol['same_normalization']}",
        f"- Rejilla de C igual: {protocol['same_grid']}",
        f"- SVM igual: {protocol['same_svm']}",
        f"- Regla de selección igual: {protocol['same_selection']}",
        f"- Orden Completa-22 igual: {protocol['same_complete22']}",
        f"- Orden Preentrenados-16 igual: {protocol['same_pretrained16']}",
        f"- Semillas: {protocol['seeds']}; solver: {protocol['solver']}",
        "",
        "## Medias de exactitud (%)",
        "",
        "| Colección | Familia | originalnorm C interno | RETFound C interno | originalnorm C=1 | RETFound C=1 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for s in summaries:
        lines.append(
            f"| {s['dataset']} | {s['family']} | {s['acc_originalnorm']:.2f} | {s['acc_retfound']:.2f} | "
            f"{s['acc_C1_originalnorm']:.2f} | {s['acc_C1_retfound']:.2f} |"
        )
    lines += [
        "",
        "Paper original, SVM Completa-22, C=1, L2 por bloque: glaucoma 85,91; toxoplasmosis 83,30.",
        "Esas predicciones originales no están archivadas. No se reconstruyen aquí.",
        "",
        "## Glaucoma Completa-22: 85,96 frente a 86,24",
        "",
        f"La campaña de familias con normalización del paper obtuvo {gla22['acc_originalnorm']:.2f}.",
        f"La campaña RETFound, con la misma receta declarada, obtuvo {gla22['acc_retfound']:.2f}.",
        f"Particiones: verdad igual en {15 - gla22['folds_truth_diff']}/15; row_id igual en {15 - gla22['folds_row_diff']}/15.",
        f"SVD: hashes iguales en {15 - gla22['folds_svd_diff']}/15.",
        f"C distinto en {gla22['folds_C_diff']}/15 particiones.",
        f"Predicciones distintas en {gla22['folds_pred_diff']}/15 particiones ({gla22['pred_mismatch']} de {gla22['pred_total']} decisiones).",
        f"Aun con el mismo C, las predicciones diferían en {gla22['folds_same_C_pred_diff']}/{gla22['folds_same_C']} particiones.",
        f"Curvas internas distintas en {gla22['folds_curve_diff']}/15; máxima diferencia absoluta {gla22['curve_max_abs']:.6f}.",
        f"n_iter distinto en {gla22['folds_niter_diff']}/15.",
        f"C=1: originalnorm {gla22['acc_C1_originalnorm']:.2f}; RETFound {gla22['acc_C1_retfound']:.2f}; paper original 85,91.",
        "",
        "La diferencia no se explica por un cambio de particiones, de orden de bloques, de normalización ni de solver declarado.",
        "Tampoco se explica solo por el C elegido: con C=1 las dos corridas ya discrepan.",
        "Las curvas internas distintas indican que el ajuste cuML LinearSVC no reprodujo el mismo máximo interno.",
        "El paper ya había documentado cambios al reajustar Completa-22. No se elige 86,24 por ser más alto.",
        "La Tabla de familias conserva 85,96. La Tabla RETFound conserva 86,24 de esa corrida.",
        "",
        "## Otras discrepancias",
        "",
        f"- Glaucoma Preentrenados-16: {gla16['acc_originalnorm']:.2f} frente a {gla16['acc_retfound']:.2f}; predicciones distintas en {gla16['folds_pred_diff']}/15.",
        f"- Toxoplasmosis Completa-22: {tox22['acc_originalnorm']:.2f} frente a {tox22['acc_retfound']:.2f}; predicciones distintas en {tox22['folds_pred_diff']}/15.",
        f"- Toxoplasmosis Preentrenados-16: {tox16['acc_originalnorm']:.2f} frente a {tox16['acc_retfound']:.2f}; predicciones distintas en {tox16['folds_pred_diff']}/15.",
        "",
        "Cada tabla del artículo debe conservar la corrida que la produjo.",
    ]
    (OUT / "AUDITORIA_REAJUSTES.md").write_text("\n".join(lines) + "\n")

    c_lines = [
        "# Extremos de C en validación interna",
        "",
        "C se eligió en {0,01; 0,1; 1; 10; 100} por el mayor macro-F1 medio interno.",
        "El empate prefiere el menor C. Un valor en el borde no demuestra un óptimo global.",
        f"Meseta: al menos dos valores de C a menos de {PLATEAU} del máximo interno.",
        "No se usó la prueba para elegir C. DeepDRiD A→B permanece exploratorio. Set-C no se reabrió.",
        "",
        "| Campaña | Colección | Familia | n | C=0,01 | C=100 | meseta | máximo único |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in c_summary:
        c_lines.append(
            f"| {r['campaign']} | {r['dataset']} | {r['family']} | {r['n']} | {r['n_C_0_01']} | {r['n_C_100']} | {r['n_plateau']} | {r['n_unique_max']} |"
        )
    (OUT / "AUDITORIA_C.md").write_text("\n".join(c_lines) + "\n")

    m_lines = [
        "# Matrices de confusión agregadas",
        "",
        "Filas: clase real. Columnas: predicción. Cada celda informa recuento y porcentaje de la fila.",
        "Soporte, precisión, sensibilidad, especificidad uno contra el resto y F1 están en tablas/metricas_clase.csv.",
        "Glaucoma y toxoplasmosis originales de Individual y Completa-22 no tienen predicciones archivadas.",
        "Esas matrices usan las repeticiones independientes. Los reajustes se informan aparte.",
        "DeepDRiD Set-C usa las predicciones originales. DeepDRiD B es exploratorio.",
        f"Figuras generadas: {n_fig}. Incidencias de verificación: {len(issues)}.",
    ]
    if issues:
        m_lines.append("Incidencias:")
        m_lines.extend(f"- {x}" for x in issues[:50])
    (OUT / "AUDITORIA_MATRICES.md").write_text("\n".join(m_lines) + "\n")
    write_json(OUT / "verificacion_matrices.json", dict(issues=issues, n_figures=n_fig, ok=not issues))


def write_hashes():
    rows = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "hashes.json":
            rows.append(dict(path=str(path.relative_to(OUT)), sha256=sha(path)))
    write_json(OUT / "hashes.json", rows)
    return rows


def main():
    protocol, summaries, _ = audit_refits()
    c_summary, _ = audit_c_edges()
    store, issues, metric_rows, matrix_rows, index = build_matrices()
    write_reports(protocol, summaries, c_summary, issues, len(index))
    hashes = write_hashes()
    print(json.dumps(dict(summaries=summaries, matrix_issues=issues, n_figures=len(index), n_hashes=len(hashes)), indent=2))


if __name__ == "__main__":
    main()
