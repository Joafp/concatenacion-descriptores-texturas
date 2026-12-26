#!/usr/bin/env python3
"""Copia agregados no sensibles y arma el suplemento de matrices. No lee predicciones."""
from __future__ import annotations

import csv
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SRC = Path(__file__).resolve().parents[1]
PAPER = Path("/home/joaquin/repos/tesis-topk-actual-20261222/paper/medicina")
SUP = PAPER / "suplemento"
FIG = SUP / "figuras"
DAT = SUP / "datos"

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
SOURCE_ES = {
    "medical_repeat": "repetición independiente",
    "deepdrid_original": "predicciones originales de C",
    "originalnorm_refit": "reajuste, L2 por bloque",
    "retfound_refit": "reajuste RETFound",
    "deepdrid_b_originalnorm": "DeepDRiD B exploratorio",
    "deepdrid_b_retfound": "DeepDRiD B, corrida RETFound",
}
SOURCE_SHORT = {
    "medical_repeat": "Repetición",
    "deepdrid_original": "C original",
    "originalnorm_refit": "Familias",
    "retfound_refit": "RETFound",
    "deepdrid_b_originalnorm": "B familias",
    "deepdrid_b_retfound": "B RETFound",
}
DATASET_ES = {
    "HVDGlaucoma": "Glaucoma",
    "OcularToxoplasmosis": "Toxoplasmosis",
    "DeepDRiD": "DeepDRiD",
}
METHOD_ES = {
    "individual": "Individual",
    "complete22": "Completa-22",
    "gfs": "GFS",
    "pretrained16": "Preentrenados-16",
    "complete23": "Completa-23",
    "retfound": "RETFound",
    "dinov2_l": "DINOv2-L",
}


def rows(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def copy_aggregates():
    SUP.mkdir(exist_ok=True)
    FIG.mkdir(exist_ok=True)
    DAT.mkdir(exist_ok=True)
    for name in [
        "metricas_clase.csv",
        "matrices_confusion.csv",
        "figuras_indice.csv",
        "reajustes_resumen.json",
        "c_extremos_resumen.csv",
        "c_extremos_detalle.csv",
    ]:
        shutil.copy2(SRC / "tablas" / name, DAT / name)
    for name in ["AUDITORIA_REAJUSTES.md", "AUDITORIA_C.md", "AUDITORIA_MATRICES.md"]:
        shutil.copy2(SRC / name, SUP / name)


def plot_all():
    matrices = rows(DAT / "matrices_confusion.csv")
    index = rows(DAT / "figuras_indice.csv")
    grouped = {}
    for r in matrices:
        key = (r["source"], r["dataset"], r["classifier"], r["method"])
        grouped.setdefault(key, []).append(r)
    for item in index:
        key = (item["source"], item["dataset"], item["classifier"], item["method"])
        cells = grouped[key]
        labels = []
        for c in cells:
            if c["true_name"] not in labels:
                labels.append(c["true_name"])
        n = len(labels)
        mat = np.zeros((n, n), dtype=int)
        support = np.zeros(n, dtype=int)
        lookup = {name: i for i, name in enumerate(labels)}
        for c in cells:
            i, j = lookup[c["true_name"]], lookup[c["predicted_name"]]
            mat[i, j] = int(c["count"])
            support[i] = int(c["row_support"])
        perc = np.zeros_like(mat, dtype=float)
        for i in range(n):
            perc[i] = 0 if support[i] == 0 else 100.0 * mat[i] / support[i]
        fig, ax = plt.subplots(figsize=(5.0, 4.4))
        im = ax.imshow(perc, cmap="Blues", vmin=0, vmax=100)
        tick = [CLASS_ES.get(x, x) for x in labels]
        ax.set_xticks(range(n), tick, rotation=25, ha="right")
        ax.set_yticks(range(n), tick)
        ax.set_xlabel("Predicción")
        ax.set_ylabel("Clase real")
        title = (
            f"{DATASET_ES[item['dataset']]} · {item['classifier'].upper()} · "
            f"{METHOD_ES.get(item['method'], item['method'])}\n"
            f"{SOURCE_ES[item['source']]} · {item['n']} predicciones"
        )
        ax.set_title(title, fontsize=9)
        for i in range(n):
            for j in range(n):
                color = "white" if perc[i, j] >= 55 else "black"
                ax.text(
                    j,
                    i,
                    f"{mat[i, j]}\n{perc[i, j]:.1f}%",
                    ha="center",
                    va="center",
                    color=color,
                    fontsize=8,
                )
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="% de la fila")
        fig.tight_layout()
        fig.savefig(FIG / item["file"], dpi=140)
        plt.close(fig)


def tex_escape(s):
    return s.replace("_", r"\_")


def write_tex():
    metrics = rows(DAT / "metricas_clase.csv")
    index = rows(DAT / "figuras_indice.csv")
    lines = [
        r"\documentclass[runningheads]{llncs}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{lmodern}",
        r"\usepackage[spanish,es-noshorthands,es-nodecimaldot,es-tabla]{babel}",
        r"\usepackage{graphicx}",
        r"\usepackage{booktabs}",
        r"\usepackage{array}",
        r"\usepackage{longtable}",
        r"\graphicspath{{figuras/}}",
        r"\begin{document}",
        r"\title{Suplemento. Matrices de confusión y métricas por clase}",
        r"\author{Carlos Ayala \and Joaquín Delgado}",
        r"\institute{Facultad Politécnica, Universidad Nacional de Asunción}",
        r"\maketitle",
        r"\section{Alcance}",
        "Las matrices usan recuentos agregados. Cada celda muestra el recuento y el porcentaje de la fila.",
        "El soporte es el denominador de la fila. La especificidad es uno contra el resto.",
        "Glaucoma y toxoplasmosis del contraste principal usan repeticiones independientes, porque las predicciones originales de Individual y Completa-22 no quedaron archivadas.",
        "Los reajustes de familias y de RETFound se informan por separado.",
        "DeepDRiD C usa las predicciones originales. DeepDRiD B es exploratorio y no se compara con C.",
        "En glaucoma y toxoplasmosis cada imagen aparece una vez por semilla: 1.536 imágenes y 4.608 predicciones en glaucoma; 411 imágenes y 1.233 predicciones en toxoplasmosis.",
        r"\section{Métricas por clase}",
        "Fuente abreviada: Repetición = repetición independiente; C original = predicciones originales de DeepDRiD C; Familias = reajuste con L2 por bloque; RETFound = corrida RETFound; B familias y B RETFound = DeepDRiD B exploratorio.",
        r"{\scriptsize",
        r"\begin{longtable}{@{}llllrrrrr@{}}",
        r"\toprule",
        r"Fuente & Colección & Método & Clase & Soporte & Prec. & Sens. & Esp. & F1\\",
        r"\midrule",
        r"\endhead",
    ]
    wanted = {(r["source"], r["dataset"], r["classifier"], r["method"]) for r in index}
    for r in metrics:
        key = (r["source"], r["dataset"], r["classifier"], r["method"])
        if key not in wanted:
            continue
        fuente = SOURCE_SHORT[r["source"]] + "/" + r["classifier"]
        lines.append(
            " & ".join(
                [
                    tex_escape(fuente),
                    DATASET_ES[r["dataset"]],
                    METHOD_ES.get(r["method"], r["method"]),
                    CLASS_ES.get(r["class_name"], r["class_name"]),
                    r["support"],
                    f"{100*float(r['precision']):.1f}",
                    f"{100*float(r['recall']):.1f}",
                    f"{100*float(r['specificity']):.1f}",
                    f"{100*float(r['f1']):.1f}",
                ]
            )
            + r"\\"
        )
    lines += [
        r"\bottomrule",
        r"\end{longtable}",
        r"}",
        r"Prec., Sens., Esp. y F1 se expresan en porcentaje de la matriz agrupada.",
        r"La sensibilidad media por pliegue del artículo puede diferir de la sensibilidad de esta matriz agrupada.",
        r"\section{Matrices}",
    ]
    for item in index:
        cap = (
            f"{DATASET_ES[item['dataset']]}, {item['classifier']}, "
            f"{METHOD_ES.get(item['method'], item['method'])}, {SOURCE_ES[item['source']]}. "
            f"Denominador: {item['n']} predicciones."
        )
        lines += [
            r"\begin{figure}[htbp]",
            r"\centering",
            rf"\includegraphics[width=0.72\linewidth]{{{item['file']}}}",
            rf"\caption{{{cap}}}",
            r"\end{figure}",
        ]
    lines += [r"\end{document}", ""]
    (SUP / "suplemento_matrices.tex").write_text("\n".join(lines))


def main():
    copy_aggregates()
    plot_all()
    write_tex()
    print("suplemento listo", SUP)


if __name__ == "__main__":
    main()
