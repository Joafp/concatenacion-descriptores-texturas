# Verificación de tablas del artículo en español · 17 de diciembre de 2026

Desde la raíz del repositorio, con Python 3 y las aserciones habilitadas, ejecutar

```sh
python3 carlos/revision_tablas/auditar.py
python3 scripts/verify_topk_paper_evidence.py
```

El primer programa contrasta 314 valores decimales de seis tablas de [main.tex](../main.tex) con los CSV. El segundo verifica E1 (31.984 observaciones) y los registros del panel en línea (94 condiciones, 362.640 llamadas). Ninguno vuelve a entrenar modelos ni mide latencias nuevas.

| Tabla | Valores | Comprobación |
|---|---:|---|
| 2 | 45 | Top-k y GFS comparten k dentro de cada condición. Se verifican 47 pares por clasificador y cuatro pares SVM del control agrupado de KTH. |
| 3 | 42 | Exactitud estática por cabeza, conjunto y estrategia. |
| 4 | 52 | Se recalculan exactitud, desviación muestral, diferencia antes de redondear, activación y costo proyectado de E1. Outex tiene una sola partición. |
| 7 | 49 | Exactitud, macro-F1, tiempos físicos y reducción por razón de medias. Se verifican además los tamaños y los tiempos de las 27 condiciones contra pares.csv. |
| 10 | 42 | Precisión, exhaustividad y F1 macro de ambas rutas de E1. |
| 16 | 84 | Exactitud y tiempo de tres políticas en línea con dos clasificadores. |

La ventaja media de Top-k sobre GFS con SVM es 0,45355 puntos. Sustituir únicamente KTH por su control agrupado la reduce a 0,06074. La sensibilidad al agrupamiento limita el alcance del resultado.

En la Tabla 7 se promedian primero las condiciones de cada conjunto y luego los seis conjuntos. La diferencia media de exactitud es −0,0023 puntos, pese a que el total de aciertos aumenta en 15 al ponderar cada observación por igual. El ahorro del 73,29 % se calcula sobre las medias de tiempo sin redondear.

La Tabla 20 distingue las dos rutas de E1 del panel en línea de la Tabla 16 y de las [siete fuentes externas](../../docs/revision_20261216/bibliografia/comparadores.md). La revisión de las publicaciones es documental. La adaptación local de Neshov en FMD se identifica mediante repetition_metrics.csv, con diez repeticiones de diez pliegues y 10.000 predicciones. El 94,22 ± 0,40 % describe la dispersión entre repeticiones. No establece equivalencia con los pesos o las particiones originales.