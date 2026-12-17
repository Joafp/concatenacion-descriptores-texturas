# Figuras de la revisión para el tutor

Las figuras en español del artículo se regeneran desde la raíz del repositorio con Python, NumPy y Matplotlib. Ejecutar en una carpeta de trabajo independiente si se desea conservar los PDF de la entrega.

    python3 carlos/revision_final/grafico_e1.py carlos/figures
    python3 carlos/revision_final/graficos.py

El primer programa usa las medias de E1. El segundo usa esas mismas medias, el resultado publicado de la etapa inicial (92,34 %), los pares agregados de la revisión del 17 de diciembre y las distribuciones acumuladas. Los datos de partida corresponden a la revisión e4e4c22.

La curva usa los 31.984 pares de la campaña independiente. Si están disponibles las trazas locales, el programa verifica sus hashes y recalcula las dos distribuciones a intervalos de un milisegundo. Para cada tiempo obtiene la proporción de llamadas terminadas por condición y luego calcula la media por conjunto y la media de los seis conjuntos. Sin las trazas usa el CSV agregado. Los 100 ms son un punto de lectura descriptivo elegido después de medir.
