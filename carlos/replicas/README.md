# Auditoría de las adaptaciones de referencia · 17 de diciembre de 2026

El [artículo en español](../main_topk_margen.pdf) separa tres comparaciones. La Tabla 19 contextualiza publicaciones. La 20 comprueba resultados agregados en ensayos que siguen componentes del protocolo original. La 21 usa las observaciones del panel en línea de 47 condiciones SVM. E1 y la medición de latencia de 27 condiciones son experimentos distintos.

## Recalcular las métricas

Desde la raíz del repositorio con Python 3.10 o posterior y las aserciones habilitadas, ejecutar

```sh
python3 carlos/replicas/auditar.py
python3 carlos/revision_tablas/auditar.py
```

El primer programa genera [panel.csv](panel.csv). Comprueba los hashes de las trazas disponibles, los índices y las etiquetas de prueba, recalcula métricas y coteja la Tabla 21. Las 328 combinaciones de política y condición corresponden a seis series de 47 y una de 46. El cotejo no garantiza identidad de preprocesamiento, entrenamiento ni hardware. La [auditoría de manifiestos](../../results/analysis/external_top4_manifest_hash_audit_20261117_v1/summary.json) distingue los hashes de los archivos esperados de los registrados por llamada.

DeepLumina B se verificó además con 36.264 llamadas locales y sus recibos. Para repetir ese paso se puede añadir al primer comando la opción `--b results/analysis/deeplumina_carlos_20261118_v1/online/B` en el entorno que conserva las trazas. El repositorio público utiliza los [registros de condición](../../results/analysis/deeplumina_carlos_online_audit_20261119_v1/conditions.csv) y [tiempos_b.csv](tiempos_b.csv). La media se comprueba por ponderación de llamadas. Recalcular el percentil 95 de B requiere las trazas locales.

La exactitud y el macro-F1 son porcentajes promediados sobre las condiciones de cada conjunto. La desviación estándar muestral de la exactitud se expresa en puntos porcentuales y queda vacía si hay una sola condición. La media y el percentil 95 de latencia usan todas las llamadas de cada grupo, con interpolación lineal para el percentil. Las sesiones fueron distintas. DTD con SVM incluye una pausa y DeepLumina A en DTD tiene cobertura parcial. Su fila de nueve condiciones queda solo para diagnóstico. No se infieren aceleraciones entre métodos. Adaptive-selection-margin designa el ensamble en línea.

## Alcance de cada comprobación

- [Paiva et al., tabla 4](https://doi.org/10.1016/j.image.2023.117028). Las dos filas SVM de Outex coinciden al redondear a un decimal. Se cotejaron [ambos resúmenes locales](../../results/extensions/rgb_pixel_ngrams_outex13_official/). El recibo de determinismo del histograma original cubre la implementación 1. Ninguna coincidencia prueba identidad de las predicciones de los autores.
- [Neshov et al., secciones 4.1–4.2 y tabla 3](https://www.mdpi.com/2079-9292/14/23/4779). BEiTv2-base, capas 2/5/8/11 con promedio espacial sin CLS y MLP de 64 unidades, 100 épocas. Se comprobaron 10.000 llamadas de FMD. El 94,22 ± 0,40 % resume diez repeticiones con semillas 42 a 420. El 94,20 % del panel procede de tres semillas y cinco pliegues. Faltan los índices originales para dirimir la diferencia frente al 96,7 ± 1,9 % publicado.
- [HyTexNet, sección 4.1 y tablas 2 y 6](https://doi.org/10.1016/j.knosys.2026.115482). La red congelada corresponde al 94,65 % de la ablación y el ajuste del último bloque al 99,79 % del modelo final. El 99,14 ± 0,11 % resume cinco ejecuciones aparte. En el panel con separación física, 83,92 % es exactitud y 82,59 % es macro-F1. El control de ajuste parcial que usa un tercio de KTH para entrenamiento se documenta por separado abajo.
- [DeepLumina, tablas 4, 5, 9 y 10](https://doi.org/10.1155/2022/9510987). Dos pasadas de ResNet-101 de 1.000 salidas con RGB y luminancia YIQ, códigos aleatorios dispersos y SVM lineales. Los pesos de timm y el optimizador local no acreditan identidad con MATLAB. A tiene [avisos de convergencia](../../results/analysis/deeplumina_niter_review_20261104_v1/summary.json) y falta DTD s42 f3. B cambió conjuntamente estandarización y presupuesto de iteraciones. Los 85,53 y 85,63 % en FMD son medias locales. El 90,00 % de un solo pliegue no representa el panel.
- [Chang et al.](https://doi.org/10.1016/j.eswa.2023.122100). El control local de seis escalas LBP y contornos dCellNN usa 768 rasgos. Se verificaron sus predicciones sobre las 47 condiciones. El panel no establece la correspondencia de su entrenamiento con el original.

Para cerrar la fidelidad faltan los índices de partición y los artefactos originales de entrenamiento. Repetir las mismas configuraciones locales no resolvería esas incógnitas.
## Controles por imagen en KTH y FMD

Desde la raíz del repositorio ejecutar

```sh
python3 carlos/replicas/verificar_kth.py
python3 carlos/replicas/validar_fmd.py
```

En KTH, los tres controles usan los mismos índices de entrenamiento y prueba (1.584 y 3.168). Las 44 muestras físicas aparecen a ambos lados. Se eligieron localmente las escalas 2 a 7 y los identificadores de imagen 1 a 6 para entrenamiento. Los controles de HyTex usan DenseNet-121. El segundo ajusta denseblock4 y norm5 junto con el clasificador. La [extracción mínima de predicciones](ajuste_kth.csv) permite comprobar los 76 errores corregidos y los 71 introducidos respecto de la red congelada. Son cinco aciertos netos en un reparto. Los resultados locales no establecen el efecto general de ajustar el extractor.

El [resumen de Top-4](top4_kth.json) conserva los hashes de las fuentes, la semilla 42 y la selección interna agrupada en cuatro pliegues. La biblioteca de 21 excluye BEiTv2 multicapa. Se seleccionaron DINOv2, DINOv2 Large, BEiTv2 final y EVA-02 Base. Los 3.134 aciertos se deducen de la exactitud archivada. No hay traza individual de Top-4 para atribuirle correcciones por imagen en este ensayo.

Una sola proporción de aciertos sobre 3.168 imágenes no redondea a 99,79 %. Con 6 y 7 errores se obtienen 99,81 % y 99,78 %. Sin los denominadores y la regla de agregación originales, esta comprobación aritmética solo se aplica a la partición local. No establece un error de los autores.

En FMD, el [desglose por condición](cambios_fmd.csv) compara DeepLumina A y B en 3.000 observaciones. Ambas aciertan 2.512 veces y ambas fallan 377. B corrige 57 y pierde 54. Para Neshov, la desviación muestral de las 10 medias es 0,40 puntos y la de los 100 pliegues es 2,47. No son muestras independientes.

La opción `--local /ruta/al/repositorio_con_trazas` regenera los archivos de control a partir del archivo completo de experimentos. Sin esa opción se verifican los registros publicados, las predicciones de KTH y los totales de FMD frente a los recibos por condición. No se entrena ningún modelo.

## Decisiones de implementación cotejadas

- La referencia de [Neshov](https://www.mdpi.com/2079-9292/14/23/4779) identifica el modelo [BEiTv2 de timm](https://huggingface.co/timm/beitv2_base_patch16_224.in1k_ft_in22k_in1k). El código local numera los bloques desde uno, usa interpolación bilineal a 224 píxeles por lado y promedia los tokens espaciales sin CLS antes de la normalización final. El clasificador usa Adam con tasa 0,001 y penalización 0,0001. Compartir el identificador del modelo no garantiza el mismo reparto o las mismas predicciones.
- En [HyTexNet](https://doi.org/10.1016/j.knosys.2026.115482) se implementó el percentil empírico con el sexto de ocho vecinos. La versión local recorre desde la esquina superior izquierda en sentido horario, excluye un píxel de borde y normaliza cada histograma con L1. Mantener la red congelada y ajustar el bloque final corresponden a controles distintos.
- En [DeepLumina](https://pmc.ncbi.nlm.nih.gov/articles/PMC9023203/) la versión local utiliza una matriz ternaria generada con NumPy y clasificadores LinearSVC. La identidad con el generador y el optimizador de MATLAB queda sin verificar. Mantener fija la matriz y cambiar por separado el escalado y el límite de iteraciones permitiría distinguir ambos efectos.

En la revisión de los artículos y recursos públicos se localizaron modelos base y conjuntos de datos. No se identificó un paquete de los autores que incluya para cada método la receta, las particiones exactas y los pesos finales necesarios para reconstruir las evaluaciones. La ausencia de ese material en las fuentes consultadas no demuestra que no exista.

## Aciertos exclusivos frente a Top-4 directo con SVM

El mismo programa genera [aciertos_pareados.csv](aciertos_pareados.csv) al emparejar las predicciones por condición e índice y verificar la etiqueta de prueba. Cada fila indica el número de casos donde solo acertó Top-4 y donde solo acertó la adaptación. La diferencia de esos recuentos dividida por el total de observaciones de la condición, multiplicada por cien, es el cambio de exactitud en puntos porcentuales.

Se incluyen 47 condiciones de Neshov, 47 de HyTex, 47 de 6LBP+dCellNN y 46 de DeepLumina A. En el CSV, CellNN identifica 6LBP+dCellNN y DeepLumina identifica A. Para B se conservan métricas agregadas en el repositorio público. El recuento de 42 condiciones favorables a Top-4 frente a Neshov corresponde al panel en línea de la Tabla 21. Las cinco restantes son de Soil. Se trata de una comparación descriptiva de implementaciones locales sobre observaciones que pueden repetirse entre particiones.
