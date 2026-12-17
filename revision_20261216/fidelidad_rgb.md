# Qué se puede reproducir de E1

> Actualización posterior. Se recuperaron el comando de extracción de Soil y las versiones del entorno. Los pesos originales siguen sin identificarse. Ver el [informe de reconstrucción](entorno_julio/README.md).

El cálculo desde las matrices originales reproduce las 6.607.576 puntuaciones. Volver a partir de RGB sigue dando diferencias. El criterio de identidad se mantiene en cero. Estos controles son posteriores a los resultados y no sustituyen ninguna medición de calidad ni de latencia.

## SoilOriginal

La búsqueda en código, registros locales y nombres de archivos de Drive no identificó los parámetros del pooler histórico. En 684 filas de entrenamiento comunes a f1 y f4 se estimó la primera fila de la proyección a partir de la inversa de la tangente hiperbólica y del pooler nuevo conocido. Para la inicialización normal CPU se contrastaron las semillas enteras de 0 a 100.000 sin desplazamiento. El máximo coseno del control fue 0,9310 en la semilla 42 y el de la matriz histórica fue 0,1539. Es una búsqueda aproximada sobre una dirección de la matriz. No descarta otras inicializaciones ni prueba cuál se usó. Se probaron también ventanas acotadas de normales truncadas y dos posiciones candidatas del constructor con semilla 42.

La aproximación afín por mínimos cuadrados se ajustó por separado dentro del entrenamiento de cada pliegue. Se reservaron grupos completos con semilla 42. Las matrices de diseño con intercepto tuvieron rango numérico 768 de 769 columnas para el corte relativo de 10⁻⁶. No se recuperaron parámetros únicos.

| Pliegue | Filas de ajuste | Control interno | Coseno mínimo | Error máximo | Vectores idénticos |
|---|---:|---:|---:|---:|---:|
| 1 | 840 | 72 | 0,999726 | 0,03300 | 0 |
| 4 | 839 | 73 | 0,999894 | 0,02031 | 0 |

Las reservas de ambos pliegues pueden compartir imágenes. Los controles no usan el test externo del pliegue correspondiente. Para identificar la receta falta una copia verificable de los pesos y sesgos, o del estado de inicialización junto con el entorno de extracción.

## E1 y las llamadas RGB

Se compararon 16 posiciones equiespaciadas por condición, incluidas la primera y la última. Las observaciones se repiten entre particiones. En 61.712 puntuaciones de 127 cabezas, evaluar fila a fila en lugar de un lote de 16 sobre los mismos vectores cambió 40.867 valores. La diferencia absoluta máxima fue 1,155 × 10⁻¹⁴. No cambiaron predicciones ni activaciones en esa muestra.

En la ruta directa, 0 de 1.728 vectores RGB coincidieron exactamente con el archivo tanto antes como después de normalizar por fila. En las 25 condiciones sin cambio de cabeza, la suma de las diferencias de vectores ponderadas por los coeficientes explicó el cambio observado con un residuo inferior a 1,38 × 10⁻¹⁴. El mayor cambio observado fue 0,009854. En f1 y f4 de Soil cambiaron las cabezas y se omitió la descomposición.

## SigLIP en DTD

Se compararon las primeras 16 imágenes de entrenamiento del pliegue 0 con los mismos pesos y transformaciones. El lote de 32 incluyó 16 imágenes adicionales. Hubo dos repeticiones idénticas por tamaño. La comparación se refiere a las 16 imágenes comunes.

| Tamaño | Error absoluto máximo frente al archivo | Vectores idénticos |
|---|---:|---:|
| 1 | 0,00741982 | 0 |
| 16 | 0,00000697 | 0 |
| 32 | 0,00741756 | 0 |

El código de SigLIP en src/extract_sota_2024.py fija 32 por defecto. El productor de reextracciones admite sobrescribirlo. El mejor acuerdo en este control no demuestra el lote histórico. No se extiende la atribución a otros bloques o conjuntos. Las diferencias de precisión, versiones, orden y configuración del dispositivo siguen abiertas.
