# Origen de scores E1

El productor es `scripts/run_top4_fixed_e1_e2.py`, función `run_condition` y `score_matrix`. La concatenación usa el orden `top4_blocks` y cada bloque se normaliza por fila con `l2_rows`. El score es `decision_function` de la cabeza guardada en `models.joblib`. La predicción se obtiene mediante argmax en el orden de clases. La ruta usa el margen entre los dos scores mayores de la base y el umbral guardado en `selection_pretest.json`. Los scores originales se guardaron en `scores_predictions.json.gz`.

`reconstruir.py` compara los scores reconstruidos desde cachés y cabezas originales con los del archivo, incluidos los de cada base. Verifica los hashes de los modelos, decisiones y predicciones del manifiesto de preparación. No ajusta cabezas ni extrae imágenes. La ejecución con dos hilos y GPU deshabilitada produjo igualdad numérica exacta en 6.607.576 elementos de 127 cabezas y 27 condiciones. Las predicciones y máscaras reconstruidas coinciden en todas las condiciones. El resultado está en `diagnostico.json`.

Este resultado identifica la procedencia de los scores archivados. No establece identidad entre características físicas RGB y cachés, ni reproduce tiempos físicos. Soil usa aquí los modelos y cachés originales de E1, no la variante independiente.

Para reproducir desde la raíz, usar `.venv-confirmatory/bin/python revision_20261216/origen_e1/reconstruir.py`.
