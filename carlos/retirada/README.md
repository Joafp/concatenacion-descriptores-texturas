# Retirada de descriptores de Top-4 en E1

El apéndice M del [paper en español](../main_topk_margen.pdf) distingue dos preguntas. ¿Cuánto cambia el clasificador entrenado si pierde una señal? ¿Cuánto recupera al entrenarse sin esa señal?

## Reconstruir las tablas 23 y 24

Desde la raíz del repositorio, con Python 3.10 o posterior y su biblioteca estándar, ejecutar

    python3 carlos/retirada/resumen.py

El programa verifica el SHA-256 de las predicciones, coteja 31.984 pares de etiqueta y predicción directa por condición e índice con [el archivo de E1](../analisis_paper/e1_por_imagen.csv) y comprueba que las correcciones menos las pérdidas expliquen cada cambio de exactitud.

- [posiciones.csv](posiciones.csv) reproduce la tabla 23. Se promedian las diferencias en puntos porcentuales dentro de cada conjunto y luego entre los seis conjuntos con igual peso. Una misma posición puede corresponder a distintos descriptores.
- [condiciones.csv](condiciones.csv) incluye 108 anulaciones (masked) y cuatro reajustes (refit). Para la tabla 24, filtrar Outex13Official1360 y emparejar por rank. Las dos exactitudes corresponden a accuracy_pct en cada modalidad. El cambio, las correcciones y las pérdidas corresponden a delta_pp, gains y losses de refit respecto del cuarteto original.
- [plan.json](plan.json) documenta el diseño exploratorio. En Outex se reutilizó la partición oficial. Dos aciertos adicionales al reajustar sin BEiTv2-B no demuestran una ventaja en imágenes nuevas.

## Procedencia y límites

Los scripts pre.py y ejecutar.py documentan la ejecución local en Linux desde la raíz del archivo experimental, con NumPy 2.4.4 y scikit-learn 1.9.0. Requieren los protocolos congelados, los vectores, las etiquetas y los modelos originales de confianza. El inventario fuentes.json registra 114 archivos de entrada con sus hashes. La reconstrucción de las tablas usa las predicciones incluidas y no requiere esos modelos. La ejecución original protege el directorio de salida contra sobrescritura.

La comprobación parte de vectores almacenados. No implica una extracción nueva desde RGB, una reproducción exacta de los puntajes de clase ni una medición de latencia. E1 permanece intacto.
