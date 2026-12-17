# Auditoría de las adaptaciones de referencia · 17 de diciembre de 2026

El [artículo en español](../main_topk_margen.pdf) separa tres comparaciones. La Tabla 21 contextualiza publicaciones. La 22 comprueba resultados agregados en ensayos que siguen componentes del protocolo original. La 23 usa las observaciones del panel en línea de 47 condiciones SVM. E1 y la medición de latencia de 27 condiciones son experimentos distintos.

## Recalcular las métricas

Desde la raíz del repositorio con Python 3.10 o posterior y las aserciones habilitadas, ejecutar

```sh
python3 carlos/replicas/auditar.py
python3 carlos/revision_tablas/auditar.py
```

El primer programa genera [panel.csv](panel.csv). Comprueba los hashes de las trazas disponibles, los índices y las etiquetas de prueba, recalcula métricas y coteja la Tabla 23. Las 328 combinaciones de política y condición corresponden a seis series de 47 y una de 46. El cotejo no garantiza identidad de preprocesamiento, entrenamiento ni hardware. La [auditoría de manifiestos](../../results/analysis/external_top4_manifest_hash_audit_20261117_v1/summary.json) distingue los hashes de los archivos esperados de los registrados por llamada.

DeepLumina B se verificó además con 36.264 llamadas locales y sus recibos. Para repetir ese paso se puede añadir al primer comando la opción `--b results/analysis/deeplumina_carlos_20261118_v1/online/B` en el entorno que conserva las trazas. El repositorio público utiliza los [registros de condición](../../results/analysis/deeplumina_carlos_online_audit_20261119_v1/conditions.csv) y [tiempos_b.csv](tiempos_b.csv). La media se comprueba por ponderación de llamadas. Recalcular el percentil 95 de B requiere las trazas locales.

La exactitud y el macro-F1 son porcentajes promediados sobre las condiciones de cada conjunto. La desviación estándar muestral de la exactitud se expresa en puntos porcentuales y queda vacía si hay una sola condición. La media y el percentil 95 de latencia usan todas las llamadas de cada grupo, con interpolación lineal para el percentil. Las sesiones fueron distintas. DTD con SVM incluye una pausa y DeepLumina A en DTD tiene cobertura parcial. Su fila de nueve condiciones queda solo para diagnóstico. No se infieren aceleraciones entre métodos. Adaptive-selection-margin designa el ensamble en línea.

## Alcance de cada comprobación

- [Paiva et al., tabla 4](https://doi.org/10.1016/j.image.2023.117028). Las dos filas SVM de Outex coinciden al redondear a un decimal. Se cotejaron [ambos resúmenes locales](../../results/extensions/rgb_pixel_ngrams_outex13_official/). El recibo de determinismo del histograma original cubre la implementación 1. Ninguna coincidencia prueba identidad de las predicciones de los autores.
- [Neshov et al., secciones 4.1–4.2 y tabla 3](https://www.mdpi.com/2079-9292/14/23/4779). BEiTv2-base, capas 2/5/8/11 con promedio espacial sin CLS y MLP de 64 unidades, 100 épocas. Se comprobaron 10.000 llamadas de FMD. El 94,22 ± 0,40 % resume diez repeticiones con semillas 42 a 420. El 94,20 % del panel procede de tres semillas y cinco pliegues. Faltan los índices originales para dirimir la diferencia frente al 96,7 ± 1,9 % publicado.
- [HyTexNet, sección 4.1](https://doi.org/10.1016/j.knosys.2026.115482). Se recalcularon 3.168 predicciones de KTH con un tercio para entrenamiento. La adaptación usa DenseNet-121 congelada y 514 rasgos artesanales. La selección local de poses y escalas y el entrenamiento limitan la comparación con el 99,79 % publicado. En el panel separado por muestra, 83,92 % es exactitud y 82,59 % es macro-F1. La variante con ajuste del extractor solo cubre cuatro conjuntos y no reemplaza la congelada.
- [DeepLumina, tablas 4, 5, 9 y 10](https://doi.org/10.1155/2022/9510987). Dos pasadas de ResNet-101 de 1.000 salidas con RGB y luminancia YIQ, códigos aleatorios dispersos y SVM lineales. Los pesos de timm y el optimizador local no acreditan identidad con MATLAB. A tiene [avisos de convergencia](../../results/analysis/deeplumina_niter_review_20261104_v1/summary.json) y falta DTD s42 f3. B cambió conjuntamente estandarización y presupuesto de iteraciones. Los 85,53 y 85,63 % en FMD son medias locales. El 90,00 % de un solo pliegue no representa el panel.
- [Chang et al.](https://doi.org/10.1016/j.eswa.2023.122100). El control local de seis escalas LBP y contornos dCellNN usa 768 rasgos. Se verificaron sus predicciones sobre las 47 condiciones. El panel no establece la correspondencia de su entrenamiento con el original.

Para cerrar la fidelidad faltan los índices de partición y los artefactos originales de entrenamiento. Repetir las mismas configuraciones locales no resolvería esas incógnitas.