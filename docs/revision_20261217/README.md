# Revisión científica del 17 de diciembre de 2026

**Dictamen interno.** El resultado defendible es una reducción del tiempo medio de inferencia en el equipo y los seis conjuntos estudiados. La diferencia de exactitud cambia de signo según la composición del panel. La evidencia disponible no permite garantizar equivalencia predictiva, una mejora en todas las imágenes ni superioridad frente a otros trabajos.

![Sensibilidad por conjunto](sensibilidad.svg)

## Qué se comprobó

Se verificó el SHA-256 de los 27 registros de llamadas contra sus archivos de estado y se revisaron las posiciones, los identificadores y los tamaños de prueba. Se calcularon diferencias pareadas con 31.984 observaciones. Una imagen puede participar en varios pliegues. Las medias del panel dan igual peso a cada conjunto después de promediar sus condiciones.

| Medida en ms | Directa | Margen |
|---|---:|---:|
| Media | 244,95 | 65,43 |
| Mediana | 238,48 | 16,62 |
| P90 | 274,94 | 230,04 |
| P95 | 283,96 | 255,18 |
| P99 | 302,57 | 285,09 |

Los percentiles se calcularon por condición con interpolación lineal inclusiva y luego se promediaron. En CUReT f0 subieron P90, P95 y P99. Las 3.797 llamadas por margen más lentas que sus pares directos activaron la segunda etapa. Son 3.797 de 6.963 activaciones y 0 de 25.021 salidas tempranas. El 11,51 % del manuscrito equipondera conjuntos. El cociente bruto de 3.797 entre 31.984 da 11,87 %.

La salida por margen corrigió 167 errores del uso directo e introdujo 152. Al contar todas las observaciones por igual, la diferencia es +0,0469 puntos porcentuales. Al equiponderar los conjuntos es −0,0023. La diferencia refleja el peso de cada conjunto, especialmente las 18.800 observaciones de DTD frente a las 680 de Outex.

## Objeciones del tribunal

| Pregunta | Respuesta respaldada | Límite o prueba pendiente |
|---|---|---|
| ¿Por qué cuatro bloques? | Se eligieron tras observar una curva de 21 bloques. La biblioteca de E1 tiene 22. | El tamaño es exploratorio. Para confirmarlo hay que fijarlo antes de evaluar datos nuevos. |
| ¿Se filtraron etiquetas de prueba? | En las rutas revisadas, la puntuación interna usa entrenamiento externo y se comprueba la separación de grupos. | La exposición previa a resultados de prueba influyó en el diseño. La revisión de código no certifica todas las ejecuciones históricas. |
| ¿Es completamente anidada la validación? | Se reajustaron cabezas dentro de los pliegues. El ranking ya estaba fijado y se reutilizaron las predicciones para elegir base y cuantil. | Estimar todo el procedimiento exige recalcular el ranking y separar selección y evaluación. |
| ¿Se demostró no inferioridad? | El margen de un punto fue retrospectivo. La cota histórica depende de los seis conjuntos y de su modelo estadístico. | Preespecificar el margen según la aplicación. La falta de significación no demuestra equivalencia. |
| ¿Es robusto el contraste frente al azar? | El margen ganó 1,66 puntos en promedio a igual número de consultas. El valor p de 0,0312 es nominal. | Quedó fuera de Holm. Mantener el contraste como exploratorio. |
| ¿La semilla de Soil es la original? | Generó un archivo idéntico en las 1.140 imágenes. | La coincidencia no identifica el estado completo original ni garantiza la misma salida con cualquier lote. |
| ¿Por qué hay dos cifras de ahorro? | El 75 % corresponde a perfiles de componentes de E1. El 73,29 % se midió en otra campaña con dos cabezas de Soil reajustadas. | El control exacto por lotes tampoco constituye una medición por imagen. |
| ¿Cuál es la novedad? | El trabajo cuantifica cuándo adquirir una concatenación de descriptores de textura y contrasta la selección por margen con consultas aleatorias al mismo presupuesto. | Las [cascadas IDK](https://proceedings.mlr.press/r16/wang18c.html) ya abordaron la inferencia adaptativa. [HyTexNet](https://www.sciencedirect.com/science/article/pii/S095070512600225X) estudia fusión de características de textura. No se reclama la invención de esas ideas ni una comparación directa bajo protocolos distintos. |

La revisión del código cubrió las funciones de selección de `src/run_topk_individual_control.py`, `src/run_confirmatory_nested.py` y `src/singleton_ranking.py`. Las reservas se contrastaron con el capítulo metodológico y las tablas de los artículos. La revisión fue interna y asistida por modelos. Falta una réplica por un investigador externo.

## Revisión reproducible

Ejecutar `python3 analisis.py` y luego `python3 figura.py` en esta carpeta con Python 3.12. Con los registros locales se regeneran [los datos por condición](pares.csv). Sin ellos se usa el CSV publicado para recomputar [las seis exclusiones](sensibilidad.csv) y el gráfico. La comprobación pública empieza en los datos agregados.

Los intervalos de exclusión son descriptivos. No se transformaron 31.984 pares dependientes en réplicas independientes ni se fijó un nuevo umbral después de observar las diferencias. Para otra campaña física con las cabezas recuperadas se debe fijar previamente el entorno, el orden de ejecución, los criterios de fidelidad y la regla de análisis. El resultado válido de la campaña actual permanece intacto.

## Orden de ejecución y predicciones discordantes

El análisis posterior usa 31.984 pares de la campaña independiente. Para cada par se cotejó el SHA-256 del registro de entrada con su recibo y el de la serie de llamadas con su estado de cierre. Se verificaron condición, posición, índice y etiqueta. [orden.csv](orden.csv) conserva sumas de tiempo en nanosegundos y recuentos por condición y primera ruta. Cada condición aparece dos veces.

Desde este directorio, ejecutar `python3 orden.py` para verificar los agregados contra [pares.csv](pares.csv). Con los registros locales, añadir `--archivo /ruta/a/independiente_rgb_20261216_v1` para regenerar el CSV. Los archivos individuales del experimento quedan en el entorno de medición. El programa `python3 figura_pares.py` requiere Matplotlib y genera los paneles c y d de la Figura 5.

Para cada orden se promedian primero los tiempos dentro de cada condición, luego las condiciones de cada conjunto y finalmente los seis conjuntos. El ahorro es uno menos la razón de las medias de la cascada y el uso directo, expresado en porcentaje.

| Primera ruta | Pares | Directa (ms) | Cascada (ms) | Ahorro | Activación media |
|---|---:|---:|---:|---:|---:|
| Directa | 16.012 | 245,78 | 64,44 | 73,78 % | 21,21 % |
| Cascada | 15.972 | 244,10 | 66,36 | 72,81 % | 20,90 % |

En ambos órdenes el tiempo medio de la cascada fue menor en las 27 condiciones. Cada imagen de una condición se midió en un orden. Los grupos difieren en su composición y en la frecuencia de activación. La diferencia entre los ahorros es descriptiva.

De las 367 predicciones distintas, 167 corrigieron errores, 152 introdujeron errores y 48 asignaron dos clases incorrectas distintas. Todas ocurrieron en salidas tempranas. DTD aportó 346 discrepancias y un saldo de 15 aciertos. FMD aportó +1, CUReT −4, Outex −2, Soil +1 y KTH-TIPS2-b +4. Se cuentan observaciones, incluidas las que reutilizan una imagen en particiones distintas.
