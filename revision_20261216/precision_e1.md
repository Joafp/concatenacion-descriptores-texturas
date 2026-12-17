# Precisión de E1 frente a la campaña RGB

## Alcance

Se consultaron AGENTS.md, skills/tesis-experimentos/SKILL.md, los índices de experimentos, inventario e historial, y el diagnóstico DINOv2 de octubre. Se leyeron los registros existentes de E1 y de la campaña independiente. No se ejecutaron extractores, ajustes, benchmarks ni nuevas evaluaciones de calidad.

## Evidencia numérica

E1 normaliza cada bloque mediante `l2_rows` en float32 y calcula `LinearSVC.decision_function` sobre una matriz de prueba. La ruta física normaliza cada vector float32 en `top4_policy_core.normalized`, concatena y llama a la cabeza de una imagen. Para el caso binario E1 representa el score como dos columnas de signo opuesto y mitad de magnitud. El journal compara ambas convenciones. La cabeza, el orden de bloques y los umbrales se conservan salvo las dos cabezas Top-4 reconstruidas de Soil.

Se contrastaron cuatro filas DTD con cabeza archivada, usando únicamente los vectores físicos guardados, los NPY de referencia, los coeficientes almacenados y los scores ya registrados. Para cada bloque se calculó su contribución algebraica `W_j (z_vivo,j − z_archivo,j)`. La suma se comparó con la diferencia de scores registrados. No se ejecutó una nueva política sobre las imágenes.

| Condición y posición | Máx. diferencia score observada | Máx. residuo tras suma lineal |
|---|---:|---:|
| DTD f0, 0 | 0,000464966 | 2,31e-15 |
| DTD f3, 1454 | 0,000318573 | 2,62e-15 |
| DTD f4, 353 | 0,001581897 | 4,59e-15 |
| DTD f7, 101 | 0,000142210 | 3,28e-15 |

En estas filas, las diferencias de vectores normalizados explican los cambios de scores hasta el residuo indicado. SigLIP aporta la mayor contribución máxima por bloque en las cuatro filas. Los máximos por bloque pueden ocurrir en clases distintas y no deben sumarse como escalares. La diferencia de normalización forma parte de la diferencia de vector observada. Este cálculo no identifica qué operación del extractor originó la desviación ni permite extrapolar la atribución a todas las condiciones.

## Qué se sabe y qué falta

Los adaptadores históricos de src/01_extract_features.py procesan lotes con valor predeterminado 16; el runner físico procesa una imagen por llamada. Las operaciones GPU pueden producir pequeñas diferencias numéricas con distintas formas de lote. La campaña registra precisión matmul highest, TF32 de matmul desactivado y cuDNN TF32 activado. Los recibos históricos no establecen de forma completa la configuración de cada extracción. La variación de lote, versiones, preprocesamiento y kernels es una hipótesis plausible. La comparación disponible no aísla esas causas.

Un coseno de 0,999 o superior no implica igualdad exacta de scores. El margen puede cruzar el umbral cuando cambia el orden o la diferencia de las puntuaciones superiores. El criterio cero se conserva. Las diferencias de clase y ruta de la campaña independiente se registraron sin excluir llamadas. Las dos cabezas nuevas de Soil requieren una comparación separada con sus nuevas referencias.

## Prueba aislada propuesta

Los NPZ de los pares, los NPY originales, las cabezas y los scores archivados permiten repetir la descomposición algebraica sin GPU ni nuevas extracciones. Puede extenderse a más filas y separar contribuciones por clase. No permiten reconstruir kernels, versiones o tensores intermedios que nunca se guardaron.

Para aislar el efecto de lote haría falta una prueba nueva, con autorización específica, sobre unas pocas imágenes de entrenamiento fijadas previamente. Se congelarían checkpoint, procesador, versión, dispositivo, precisión y orden. Se cambiaría solo el tamaño de lote entre 1 y 16, guardando entradas procesadas y vectores antes y después de normalizar. Un segundo control mantendría idéntico vector para comparar la cabeza en lote y por fila. No se usarían etiquetas de prueba ni se modificarían los umbrales. Esa prueba no se ejecutó aquí.

## Fuentes locales

- scripts/run_top4_fixed_e1_e2.py, funciones score_matrix y run_condition.
- src/run_confirmatory_nested.py, función l2_rows y configuración LinearSVC.
- src/fsc_tex/top4_policy_core.py y top4_online_journal.py.
- src/01_extract_features.py, TimmExtractor y HuggingFaceExtractor.
- revision_20261216/campana27/diseno.md y host_final_*.json.
- results/analysis/independiente_rgb_20261216_v1/DTD_svm_s42_f*/journal/.
- results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json y fuentes E1 allí identificadas.
- docs/fsc_tex/RESULTADO_DIAGNOSTICO_PARIDAD_GPU_2026-10-26.md, evidencia limitada a DINOv2-small.
