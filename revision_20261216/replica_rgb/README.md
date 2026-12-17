# Reproducción de E1 desde RGB · 17 de diciembre de 2026

Las 6.607.576 puntuaciones de prueba coincidieron exactamente con el archivo, con diferencia absoluta máxima cero. También coincidieron todas las predicciones de las cabezas, las decisiones de activación y las clases de la cascada. Cada par de condición y cabeza se cuenta una vez. Una misma imagen puede aparecer en varios pliegues.

| Conjunto | Condiciones | Observaciones | Cabezas SVM | Puntuaciones |
|---|---:|---:|---:|---:|
| CUReT | 2 | 5.612 | 10 | 1.711.660 |
| DTD | 10 | 18.800 | 50 | 4.418.000 |
| FMD | 5 | 1.000 | 25 | 50.000 |
| KTH-TIPS2b | 4 | 4.752 | 12 | 156.816 |
| Outex TC-00013 | 1 | 680 | 5 | 231.200 |
| SoilOriginal | 5 | 1.140 | 25 | 39.900 |
| **Total** | **27** | **31.984** | **127** | **6.607.576** |

## Cómo revisar la evidencia

Desde esta carpeta, ejecutar `python3 verificar.py` con Python 3.12. El programa comprueba [condiciones.csv](condiciones.csv) y [cabezas.csv](cabezas.csv). Los JSON contienen los recuentos de las comparaciones. Los primeros pilotos fallidos se conservan para explicar por qué se cambiaron las recetas. Para consolidar los resultados locales usar `python3 consolidar.py`. Los programas de extracción y puntuación requieren los manifiestos, las imágenes, los modelos y los archivos originales de E1. Los pesos y las imágenes quedan fuera del paquete público.

Se usaron imágenes en el orden de cada manifiesto y lotes completos cuando una fila de prueba los requería. Para las puntuaciones se normalizaron por fila los bloques regenerados, se respetó su orden de concatenación y se aplicaron las SVM y los umbrales archivados. La comparación usó igualdad numérica directa. Se verificaron los índices, las clases y las máscaras de activación.

## Qué permitió reproducir los resultados

- **Soil.** El punto de control de Google carecía del pooler. En cada pliegue se estimó la transformación afín de CLS a la inversa de tanh con grupos del entrenamiento. El filtro sobre 16 coeficientes y el contraste de la matriz completa se fijaron en [el protocolo](../semilla_soil/protocolo.json). Se recorrieron las 2^32 inicializaciones efectivas de CPU. La única candidata fue 4010049491 en ambos ajustes, que pueden compartir imágenes. Los [controles internos](SoilVit/internal.json) coincidieron en 72/72 y 73/73 filas. PyTorch 2.12.1+cu126 y Transformers 5.14.1 reprodujeron los 1.140 vectores con lotes de 16. El SHA-256 del NPY regenerado fue `5a7e6560a4ad6eed6c5fe1c3d5aac883d8fd8232999530d4fc6eb0440c748a9a`, idéntico al histórico. La semilla efectiva permite regenerar una solución compatible. No identifica de forma única el estado original completo.
- **CUReT.** ViT-B/16 con semilla 42 y lotes de 16 reprodujo los bloques necesarios para sus dos condiciones.
- **Outex.** Se separaron los índices 991, 1034, 1137, 1302 y 1329 del grupo inicial de 1.355 imágenes para los extractores afectados. El bloque BEiT usó el manifiesto completo.
- **DTD.** Los cuatro bloques Top-4 coincidieron bajo [PyTorch 2.12.0+cu130](cu130/freeze.txt) y cuDNN 9.20 en una RTX 4060. Las CNN auxiliares requirieron lotes de 32 en esta configuración. Se conservaron las ocho filas finales ya verificadas. BEiT usó CUDA 12.6 y lotes de 16. La comparación entre entornos no aísla una única causa.

## Alcance

Esta reconstrucción posterior usó el archivo para contrastar recetas. No volvió a estimar generalización ni entrenó las SVM. La medición independiente de una imagen por llamada conservó dos cabezas nuevas de Soil y registró ocho cambios de ruta y siete de clase por brazo respecto de E1. La reducción física del 73,29 % pertenece a esa campaña. El 75,00 % de E1 sigue siendo una proyección por componentes.

Los informes del 16 de diciembre describen etapas previas. Esta comprobación amplía el control que partía de matrices archivadas.