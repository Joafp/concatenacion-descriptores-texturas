# Procedencia de ViT en SoilOriginal

> Actualización posterior. Se recuperaron el comando de extracción de Soil y las versiones del entorno. Los pesos originales siguen sin identificarse. Ver el [informe de reconstrucción](entorno_julio/README.md).

## Resultado

La receta histórica exacta y su semilla siguen sin identificarse. El artefacto conservado es `embeddings_extensions/SoilOriginal/vit_b16.npy`, SHA-256 `5a7e6560a4ad6eed6c5fe1c3d5aac883d8fd8232999530d4fc6eb0440c748a9a`. Su identidad de archivo permite fijar la matriz histórica, pero no identifica el proceso que la produjo.

## Evidencia y alcance

- `src/01_extract_features.py` contiene una receta candidata con `google/vit-base-patch16-224`, procesador de Hugging Face, modo evaluación y preferencia por `pooler_output`. El valor predeterminado de `--seed` es 42 y el código inicializa los generadores antes de crear el modelo. Los scripts `scripts/extract_curet_soil.sh` y `scripts/run_curet_soil_pipeline.sh` invocan ViT para Soil sin semilla explícita. Su destino es `embeddings/Soil`, de 1186 filas históricas, distinto de las 1140 de SoilOriginal. Por ello 42 es una hipótesis derivada del valor predeterminado y no una semilla atribuible a la matriz investigada.
- `results/confirmatory/recovery/soil/ASSESSMENT.md` documenta la fuente de imágenes Kaggle v1, la exclusión de 5097 imágenes generadas y la deduplicación de 1189 originales a 1140, con siete clases. La comprobación `PASS_REEXTRACTED_GROUP_AWARE` respalda la procedencia de imágenes y las validaciones de matrices. No fija la semilla ni el estado del pooler de cada extractor.
- `src/soil_original_extension.py` y `scripts/prepare_soil_extraction_manifest.py` validan o preparan datos. El historial Git incluye `e184959` (13 de septiembre, incorporación de Soil al análisis de 20 descriptores) y `scripts/build_primary20_soil.py` consume resultados ya calculados. No se encontró una entrada versionada para el archivo ViT investigado al consultar su ruta en todas las referencias. La búsqueda previa del hash en el historial tampoco produjo coincidencias. El archivo presente localmente no tiene por sí solo un registro de producción verificable.
- `embeddings_extensions/SoilOriginal/beitv2_extension_metadata.json` identifica BEiT v2 y su receta, sin atribuirla a ViT. Los scripts de reanudación de noviembre preparan DeiT y enlazan las otras matrices existentes. Los registros de clasificación posteriores tampoco certifican la extracción de ViT.
- `revision_20261216/busqueda_vit.md` recoge la falta de metadatos individuales de ViT SoilOriginal y las búsquedas ya realizadas. El diagnóstico existente en `revision_20261216/vit_recuperacion/resultado_train.json` es compatible con la reconstrucción candidata de semilla 42 en CUReT y muestra discrepancias para Soil. Su alcance es el subconjunto de entrenamiento examinado. No descarta otras semillas, estados aleatorios o recetas.

## Hipótesis y prueba necesaria

El pooler puede inicializarse aleatoriamente cuando faltan sus pesos en el checkpoint. El valor 42 es un candidato razonable por el código y por el diagnóstico CUReT. No se encontró una semilla alternativa respaldada por registros para Soil. También siguen abiertos cambios de checkpoint, versión de bibliotecas, orden de inicialización o procesamiento de imágenes. No hay base para elegir una causa única.

Una atribución concluyente requeriría un registro de extracción vinculado al hash de SoilOriginal, con checkpoint y revisión, pesos efectivos del pooler o estado RNG, versiones, semilla y orden de muestras, o una reconstrucción independiente que reproduzca la matriz ordenada bajo una receta documentada. La coincidencia numérica respaldaría la receta comprobada, sin probar por sí sola la historia del archivo. En esta revisión se consultaron código, historial y evidencia existente, sin entrenar ni evaluar modelos.
