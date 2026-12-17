# Reconstrucción de la extracción del 21 de julio

## SoilOriginal

Se recuperaron el comando, el código de entrada y la salida de ViT-B/16. Los extractos estructurados de procedencia.json y versiones.json incluyen huellas de los eventos. Se omitieron las conversaciones. El archivo vistex_julio.py conserva el programa reconstruido aplicando al código inicial el cambio anterior a la ejecución. Se incluye como referencia histórica y puede escribir sobre datos si se ejecuta en la ubicación original.

El 18 de julio se verificaron torch 2.12.1+cu126, torchvision 0.27.1+cu126, Transformers 5.14.1 y timm 1.0.28 en .venv-confirmatory sobre una RTX 4060. El 21 de julio a las 18:12:51 de Paraguay ese entorno lanzó el extractor ViT con CUDA y lote 16. La matriz existente tiene marca de modificación de las 18:13:41. La respuesta a las 18:13:42 confirma la forma 1140 × 768 y que faltaban pooler.dense.weight y pooler.dense.bias. A las 18:16:46 se pidió continuar con lote 8 y omitir archivos válidos existentes. La hora del archivo y la salida respaldan el lote 16. No se obtuvo una huella del archivo en el instante de creación.

El programa llamó a get_extractor directamente. La función set_seed del programa principal de 01_extract_features.py no se invoca por esa vía. No se conservan en la evidencia recuperada el estado aleatorio ni los tensores del pooler recién inicializado. Este hallazgo actualiza las búsquedas previas que no habían encontrado el comando.

Se extrajo el token CLS final en lotes de 16 en el entorno confirmatorio. Para cada pliegue se usaron solo sus 912 filas de entrenamiento externo, en orden de índice. Los lotes pueden tener una composición diferente de los originales. Con los grupos internos fijados en el diagnóstico anterior, se ajustó por mínimos cuadrados una matriz afín desde CLS hacia atanh del archivo. El rango numérico fue 768 de 769 columnas al usar un corte relativo de 1e-6. El control es posterior y no mide desempeño externo.

| Pliegue | Ajuste | Control | Máximo absoluto anterior | Máximo con CLS | Filas exactas |
|---|---:|---:|---:|---:|---:|
| f1 | 840 | 72 | 0,032997 | 0,00000178814 | 0 |
| f4 | 839 | 73 | 0,020308 | 0,00000168383 | 0 |

En el paquete local, cls_soil corresponde a f1 y cls_f4 a f4. Cada aproximacion.npz contiene weight, bias, fold y fit_indices. Usar tanh(CLS @ weight.T + bias) en doble precisión y convertir a float32. Los controles pueden compartir imágenes entre pliegues. No combinar parámetros entre pliegues. Las matrices son aproximaciones diagnósticas y no intervinieron en E1 ni en la campaña de latencia.

## SigLIP en DTD

Se reconstruyó un entorno candidato en entorno_julio/venv_dtd a partir de las versiones generales descritas en el capítulo metodológico antiguo del commit 2443995. Python 3.14.4, torch 2.12.0+cu126, torchvision 0.27.0+cu126, Transformers 5.9.0 y timm 1.0.27. Las versiones de parche y la variante CUDA son hipótesis. El inventario está en dtd_julio/freeze.txt. Para instalar en otro entorno usar Python 3.14 y uv pip install con ese archivo como requirements y el índice adicional de PyTorch cu126. Los pesos y las imágenes se verificaron por hash.

Dos repeticiones por tamaño sobre las primeras 32 imágenes de entrenamiento de DTD f0 dieron resultados idénticos dentro de cada tamaño. Frente al archivo hubo 0 de 32 vectores idénticos por tamaño. El máximo absoluto fue 0,00741982 para lote 1, 0,00001198 para lote 8, 0,00001204 para lote 16 y 0,00741756 para lote 32. En las primeras 16 filas de lote 16 fue 0,00000697. Las salidas coincidieron con el entorno confirmatorio en todas las filas disponibles para comparar a igual tamaño (16, 16 y 32 filas para lotes 1, 16 y 32). Las transformaciones explícita y de referencia dieron tensores idénticos. En las primeras 16 filas, sustituir SDPA por atención eager tampoco dio coincidencias exactas.

La verificación desde vectores archivados sigue siendo exacta. Ninguna de estas pruebas demuestra igualdad de E1 desde RGB. No se modificó la regla de igualdad, el archivo de E1 ni las puntuaciones publicadas.
