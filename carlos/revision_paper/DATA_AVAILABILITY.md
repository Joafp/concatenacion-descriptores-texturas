# Data and code for the Top-k manuscript

The verification script, predictions, timing traces and sample manifests are in the [frozen public repository snapshot](https://github.com/Joafp/concatenacion-descriptores-texturas/tree/97e4a8a4fe3b551f529a6e1f8814f6125cccaf78). The image collections and pretrained checkpoints are obtained separately.

## Exact image lists used in E1

The counts describe manifest rows before a train/test split is applied.

| Dataset | Images | Classes | Recipe | Manifest and source |
|---|---:|---:|---|---|
| DTD | 5,640 | 47 | Ten official splits with training deduplication against test. | [Manifest](../../results/confirmatory/sample_manifests/DTD.csv) · [Oxford VGG](https://www.robots.ox.ac.uk/~vgg/data/dtd/) |
| FMD | 1,000 | 10 | Grouped five-fold evaluation. | [Manifest](../../results/confirmatory/sample_manifests/FMD.csv) · [MIT CSAIL](https://people.csail.mit.edu/lavanya/fmd.html) |
| CUReT | 5,612 | 61 | Grayscale crops. The two halves alternate 92 common capture conditions across all classes. | [Manifest](../../results/confirmatory/sample_manifests/CUReT.csv) · [Columbia CAVE](https://cave.cs.columbia.edu/repository/CURET/about) |
| Outex TC 00013 | 1,360 | 68 | RGB 128 × 128 BMP suite, 680 official train and 680 test images. | [Manifest](../../results/extensions/outex13_official1360/sample_manifests/Outex13Official1360.csv) · [Archive audit](../../results/extensions/outex13_official1360/sample_manifests/Outex13Official1360.audit.json) |
| SoilOriginal | 1,140 | 7 | Version 1 original tree, exact deduplication, filename-family grouping. | [Manifest](../../results/extensions/soil_original/sample_manifests/SoilOriginal.csv) · [Original distribution](https://www.kaggle.com/datasets/ai4a-lab/comprehensive-soil-classification-datasets/versions/1) (version 1, 12 June 2025, CC BY-NC-SA 4.0; cite Sheth et al., [doi:10.1016/j.engappai.2025.111425](https://doi.org/10.1016/j.engappai.2025.111425)) · [Source recovery](../../results/confirmatory/recovery/soil/ASSESSMENT.md) |
| KTH-TIPS2-b | 4,752 | 11 | One full physical sample per class held out in each of four splits. | [Manifest](../../results/extensions/kth_tips2b/sample_manifests/KTHTIPS2b.csv) · [KTH collection](https://www.csc.kth.se/cvap/databases/kth-tips/) |

Train, test and inner-fold indices are in the [frozen E1 protocol](../../results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json). For the static and online comparisons, consult the indices for the corresponding campaign. The [online trace index](../../results/analysis/consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv) lists the 94 timing files and their SHA-256 digests.

## Manifest checksums

| Dataset | SHA-256 |
|---|---|
| DTD | 2cf599cd934d8569ded9e73cd8019bef53627878d98260d7c071921bdd635b3b |
| FMD | 43f5d02a493763bff351e842d0ec29ac4fdcc9facccfa1364a028ed81d793984 |
| CUReT | 42f1af10b02ab55b9ffce3019e318a52b758f6c8ec7d70d4428fa2c397524a34 |
| Outex TC 00013 | 6499321a05630111dda4e3a7421995555553deea4807f23a5b4673a011856447 |
| SoilOriginal | c2ad216f0fc9a014835fd3bfbefe14d16d82ed2e7c612a1529a384d3d36d49fd |
| KTH-TIPS2-b | df7d23f6681f2d5974d47f33ef5246845f51435d9db539d0522d6de8ab5cb2e7 |

## Source of each table and figure

Paths are relative to the root of the frozen snapshot. Numbers follow the
English manuscript (`main_en.tex`) and, in brackets, the Spanish draft
(`main.tex`), as of 29 November 2026. Rows marked *archived* point to
results that the manuscript reuses without recomputing them.

| Item | EN [ES] | Source |
|---|---|---|
| Static accuracy of Single, Full-22 and Top-4 | Table 2 [2] | `results/analysis/thesis_accuracy_primary_20261115_v3/static_accuracy_svm.csv` and `static_accuracy_resmlp.csv` |
| Three-method Friedman tests and noninferiority against Full-22 | §5.1 [§5.1] | `results/analysis/thesis_accuracy_primary_20261115_v3/statistics.json` and `carlos/analisis_paper/estadistica_3_metodos_accuracy.txt` |
| Block-count sweep, outer test | Figure 3a [3a] | `results/analysis/thesis_accuracy_primary_20261115_v3/` |
| Block-count sweep, inner SVM validation | Figure 3b [3b] | `results/exploratory/k_sweep/<dataset>/k_sweep_inner.csv` |
| Sweep by dataset | Figure E.1 [7] | `results/analysis/thesis_accuracy_primary_20261115_v3/per_dataset_curves.csv` |
| Greedy forward selection comparison (*archived*) | §5.1 [§5.1] | `results/analysis/selection_stats/` |
| E1: direct Top-4 vs Top-4 cascade | Table 3, Figure 4 [Table 3, Figure 4] | `results/analysis/top4_fixed_kth_completion_audit_20261115_v1/e1_complete_dataset_means.csv` |
| E1 macro precision, recall and F1 | Table B.1 [11] | same file |
| E1 changes in correctness | Table 4 [4] | `carlos/analisis_paper/e1_mcnemar_compuerta.csv`, summed by dataset. Correctable = `rescatados` + `b_top4_acierta_cascada_falla`; retained = `c_cascada_acierta_top4_falla`. Recipe: `carlos/analisis_paper/e1_por_imagen.sh` and `e1_analisis_por_imagen.awk` |
| E1 and E4 contrasts (Holm family, random control, noninferiority) | Table 5 [5] | `carlos/analisis_paper/e1_contrastes.txt`, `e1_no_inferioridad.txt` and `e4_e5_resumen.txt` |
| E1 dispersion across conditions and Cohen's kappa | Table C.1 [12] | `carlos/analisis_paper/e1_resumen_por_dataset.csv` |
| E1 confusion matrices | Figure C.1 [5] | `carlos/analisis_paper/e1_confusion.csv`; per-class metrics for all six datasets in `e1_por_clase.csv` |
| KTH-TIPS2-b examples | Figure C.2 [6] | Chosen with `carlos/analisis_paper/e1_por_imagen.csv` and `results/analysis/hytex_kth_external_queue_20261102_v1/canonical_manifest.csv` |
| E2 gates at a matched escalation count | Table D.1 [14] | `results/analysis/top4_fixed_kth_completion_audit_20261115_v1/e2_conditions.csv`; Holm adjustment in `e2_statistics.csv` |
| E4 ResMLP on the SVM-ranked blocks | Table B.2 [13] | `results/analysis/e4_resmlp_complete_audit_20261116_v1/summary.json` |
| E5 Top-4 + RGB N-grams + SVD | Table A.3 [10] | `results/analysis/e5_top4_plus_ngram_audit_20261116_v1/` |
| Block-count rules applied within training | Table E.1 [15] | `carlos/analisis_paper/reglas_k.awk` and `reglas_k.txt` |
| E1 observed changes by dataset | Table E.2 [16] | `results/analysis/ars_revision_existing_analyses_20261115_v1/e1_dataset_observed_ranges.csv` |
| E1 split coverage and first-stage selections | Table E.3 [17] | `cheap` field of `results/analysis/top4_fixed_kth_completion_audit_20261115_v1/e1_conditions.csv` |
| Online panel: accuracy and mean latency | Table 6 [6] | `results/analysis/thesis_accuracy_primary_20261115_v3/online_means.csv` |
| Online panel: always-on ensembles | Table F.1 [18] | same file (policies `Ens-diversidad` and `Ens-tombola`) |
| Pooled 95th-percentile latency | §5.3 [§5.3] | `carlos/analisis_paper/latencia_p95_reunida.csv` |
| Online timing harness, coverage and timing caveats | §4.1 [§4.1] | `scripts/benchmark_local_single_image.py` (the aliased runner uses the same timing boundary) and `results/analysis/blocker_resolution_20261101/full_panel_online_v1/coverage.json` |
| Published results and their protocols | Table 7 [7] | `docs/fsc_tex/METRICAS_PUBLICADAS_Y_COMPARABILIDAD_2026-11-23.md` |

## Verify the archived results

From the root of the frozen snapshot:

~~~bash
python3 scripts/verify_topk_paper_evidence.py
~~~

The command verifies the recorded E1 predictions and cost projections and the physical online panel aggregates, including the latency percentiles reported in the paper. The [editorial review notes](REVISION_PARA_REVISTA.md) explain the scope and how to rebuild the manuscript.
