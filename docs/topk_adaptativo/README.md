# Verificación del estudio de concatenación adaptativa

La [edición breve](../../carlos/articulo_breve.pdf) distingue la selección por partición, la evaluación externa y la medición de tiempo. Estos archivos corresponden al protocolo de 22 candidatos de la metodología 1.4. La versión ampliada documenta el control de 21 candidatos y el origen del cuarteto histórico.

La numeración de la tabla siguiente corresponde a la [versión ampliada](../../carlos/main_topk_margen.pdf). En la edición breve, la Figura 3 muestra las curvas y la Tabla 1 compara cuatro controles estáticos y el uso directo adaptativo en las mismas 27 particiones. Las Tablas 2, 3 y 4 presentan la selección adaptativa, el control aleatorio y la latencia. La edición breve incluye solo las 27 condiciones de texturas. En los CSV por condición se identifican mediante `family=texture`. El verificador mantiene también las 62 condiciones oculares del informe ampliado.

## Cómo comprobar las cifras

Desde la raíz del repositorio, con Python 3.9 o posterior y su biblioteca estándar, ejecutar

    python3 docs/topk_adaptativo/verificar.py
    python3 docs/topk_adaptativo/verificar_estatica.py

El primer programa comprueba las huellas de los CSV, las 89 condiciones, las 1.958 puntuaciones internas y los 5.696 pares de llamadas. El cálculo utiliza métricas agregadas. La ejecución no entrena clasificadores ni requiere GPU.

El segundo programa reconstruye la comparación estática de la Tabla 1 del artículo breve a partir de las [135 filas por método y partición](estatica_texturas.csv) y la selección adaptativa. El [resumen por conjunto](estatica_medias.csv) incluye exactitud, macro-F1, número de bloques y diferencias antes del redondeo. En el CSV, `topk` es Top-g a igual tamaño que GFS y `adaptive_direct` es la concatenación elegida por validación anidada. La columna `top4` conserva el tamaño histórico de cuatro bloques, elegido con datos de prueba. El artículo ya no incluye ese control.

La auditoría local de controles_repro_20261222_v1 cerró el 23 de diciembre con 159.920 predicciones de cinco métodos y las mismas 31.984 observaciones por método. Se contrastaron identificadores y etiquetas con las predicciones de la ruta directa adaptativa. El verificador público trabaja sobre las métricas agregadas. Las huellas de los archivos de origen sirven para cotejar copias locales. Las predicciones por imagen no se incluyen.

| Evidencia | Lectura |
|---|---|
| [Curvas](curvas.csv) y [medias](curvas_medias.csv) | Figura 3. Cada condición contiene 22 valores de macro-F1 interno. El máximo de la curva media de texturas se alcanza en seis. La media de los tamaños elegidos por partición, equiponderando conjuntos, es 10,90. |
| [Selecciones](seleccion_condiciones.csv) y [resumen](seleccion_resumen.csv) | Tabla 2. La exactitud y el macro-F1 se expresan entre 0 y 1. El conteo de observaciones incluye repeticiones entre particiones. |
| [Control aleatorio](azar_texturas.csv) | Sección 4.2. La esperanza usa las exactitudes inicial y conjunta ponderadas por las fracciones de salidas tempranas y consultas. La diferencia media se calcula antes del redondeo. |
| [Intervalos de DeepDRiD](intervalos_deepdrid.csv) | Sección 4.3. Diferencias de cascada menos directo en puntos porcentuales. Los intervalos archivados proceden de 2.000 remuestreos de pacientes. Los agregados no permiten repetir el remuestreo. |
| [Pilotos](pilotos_condiciones.csv) y [resumen](pilotos_resumen.csv) | Tabla 3. Cada condición aporta 64 pares. Los tiempos en milisegundos y las clases corresponden a las mismas llamadas. Las columnas con sufijo pct expresan porcentajes y las que terminan en pp, puntos porcentuales. |

La calidad de texturas asigna igual peso a cada conjunto tras promediar sus particiones. El ahorro del piloto de texturas utiliza el cociente de las medias de tiempo de las 27 condiciones. La sensibilidad sin el primer pliegue de Soil se informa por separado. La columna query_fraction recoge la fracción de consultas. La columna mean_blocks cuenta los bloques efectivamente adquiridos, incluido el inicial cuando queda fuera del prefijo.

## Procedencia y límites

Las campañas locales de origen son textura_rank22_metodologia_1_4_20261220_v1, med_metodologia_1_4_20261220_v1 y deepdrid_regular_20261222_v1. La auditoría transversal del 22 de diciembre de 2026 consolidó las condiciones y los pilotos. La publicación contiene resúmenes por partición y por conjunto, sin imágenes, identificadores de pacientes ni predicciones individuales.

La prueba externa quedó fuera de la elección de k. La evaluación de texturas, glaucoma y toxoplasmosis es retrospectiva. La separación por paciente solo está acreditada en DeepDRiD. En los pilotos se comparó cada vector con su referencia mediante similitud coseno con umbral 0,999. Las discrepancias se conservan. Las mediciones de una sesión por familia no estiman la variabilidad entre sesiones.

El cierre del 23 de diciembre no incorporó un nuevo control de extracción RGB ni sesiones adicionales de latencia. Las cifras del piloto corresponden a las llamadas originales.
