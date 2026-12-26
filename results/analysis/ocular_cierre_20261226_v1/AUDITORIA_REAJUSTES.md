# Auditoría de reajustes Completa-22 y Preentrenados-16

No se reentrenó. Se contrastaron predicciones archivadas de `ocular_c_originalnorm_v1` y `ocular_retfound_svm_v1`.

## Protocolo contrastado

- Normalización igual: True
- Rejilla de C igual: True
- SVM igual: True
- Regla de selección igual: True
- Orden Completa-22 igual: True
- Orden Preentrenados-16 igual: True
- Semillas: [42, 123, 2026]; solver: {'class_weight': 'balanced', 'penalty': 'l2', 'loss': 'squared_hinge', 'multi_class': 'ovr', 'max_iter': 1000, 'tol': 0.0001, 'output_type': 'numpy'}

## Medias de exactitud (%)

| Colección | Familia | originalnorm C interno | RETFound C interno | originalnorm C=1 | RETFound C=1 |
|---|---|---:|---:|---:|---:|
| HVDGlaucoma | complete22 | 85.96 | 86.24 | 86.00 | 86.13 |
| HVDGlaucoma | pretrained16 | 84.35 | 84.40 | 84.33 | 84.22 |
| OcularToxoplasmosis | complete22 | 83.21 | 83.21 | 83.38 | 83.54 |
| OcularToxoplasmosis | pretrained16 | 81.03 | 81.59 | 82.56 | 82.48 |

Paper original, SVM Completa-22, C=1, L2 por bloque: glaucoma 85,91; toxoplasmosis 83,30.
Esas predicciones originales no están archivadas. No se reconstruyen aquí.

## Glaucoma Completa-22: 85,96 frente a 86,24

La campaña de familias con normalización del paper obtuvo 85.96.
La campaña RETFound, con la misma receta declarada, obtuvo 86.24.
Particiones: verdad igual en 15/15; row_id igual en 15/15.
SVD: hashes iguales en 15/15.
C distinto en 3/15 particiones.
Predicciones distintas en 15/15 particiones (74 de 4608 decisiones).
Aun con el mismo C, las predicciones diferían en 12/12 particiones.
Curvas internas distintas en 15/15; máxima diferencia absoluta 0.015188.
n_iter distinto en 15/15.
C=1: originalnorm 86.00; RETFound 86.13; paper original 85,91.

La diferencia no se explica por un cambio de particiones, de orden de bloques, de normalización ni de solver declarado.
Tampoco se explica solo por el C elegido: con C=1 las dos corridas ya discrepan.
Las curvas internas distintas indican que el ajuste cuML LinearSVC no reprodujo el mismo máximo interno.
El paper ya había documentado cambios al reajustar Completa-22. No se elige 86,24 por ser más alto.
La Tabla de familias conserva 85,96. La Tabla RETFound conserva 86,24 de esa corrida.

## Otras discrepancias

- Glaucoma Preentrenados-16: 84.35 frente a 84.40; predicciones distintas en 15/15.
- Toxoplasmosis Completa-22: 83.21 frente a 83.21; predicciones distintas en 7/15.
- Toxoplasmosis Preentrenados-16: 81.03 frente a 81.59; predicciones distintas en 8/15.

Cada tabla del artículo debe conservar la corrida que la produjo.
