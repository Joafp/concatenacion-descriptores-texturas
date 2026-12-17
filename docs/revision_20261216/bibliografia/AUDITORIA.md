# Auditoría bibliográfica del 17 de diciembre de 2026

En los tres textos se encontraron 174 menciones de claves, 52 obras distintas y 17 fichas sin uso. Una cita agrupada cuenta una vez por obra. No faltan claves ni se repiten títulos normalizados o DOI.

| Texto | Obras | Menciones |
|---|---:|---:|
| Tesis | 48 | 62 |
| ES | 47 | 57 |
| EN | 45 | 55 |

La [matriz de citas](citas.csv) identifica línea, pasaje, alcance y enlace. El [catálogo](referencias.csv) cubre las fichas citadas y las de reserva. Se contrastaron datos editoriales con Crossref, actas, fichas, preprints y textos disponibles. Solo se revisa el apoyo textual para las obras citadas. Una ficha o un resumen permite confirmar el tema y la identidad, pero no acredita por sí solo cada detalle experimental. No se replicaron artículos externos ni se leyó íntegramente cada obra.

## Cambios aplicados

- Se sustituyó la entrada antigua de KTH por la guía de 2006 y se añadió la procedencia de Soil y BEiT v2 en la tesis. Se distinguieron las decisiones de partición locales de las descripciones de CUReT y Outex.
- Se incorporaron antecedentes de cascadas IDK y clasificación selectiva, así como la fuente original de Holm. Se alinearon las páginas de Wang con PMLR R16 y las de Swin, DINO y MAE con las actas registradas por DOI. Se corrigió el intervalo de Viola y Jones y la fecha de volumen de Han.
- Se corrigieron el DOI de Mäenpää y Pietikäinen, el último autor de Compact Bilinear Pooling y la edición de MSDNet. Estas tres fichas permanecen como reserva y no cuentan como trabajos citados.
- Las dos versiones del artículo conservan su protocolo local. Se separaron las sesiones de DTD y se verificaron los máximos de discrepancia de puntuación y los fallos de coseno por fecha.

## Fuentes y límites

[Comparadores y porcentajes publicados](comparadores.md) · [Arquitecturas y descriptores](descriptores.md) · [Métodos y conjuntos](metodos.md)

Las referencias de arquitecturas no identifican pesos históricos. Ningún artículo externo acredita la equivalencia entre los vectores guardados y la ejecución por imagen. Los análisis de [Soil](../soil.md), [latencia](../latencia.md) y [fidelidad](../fidelidad.md) documentan esa diferencia.

## Obras citadas

- [ai4alab2025soil](https://www.kaggle.com/datasets/ai4a-lab/comprehensive-soil-classification-datasets) — Ficha de la colección. Los conteos tras deduplicación se verifican localmente.
- [chang2024cellnn](https://doi.org/10.1016/j.eswa.2023.122100) — D: LBP multiescala y contornos de dCellNN con fusión ponderada. La adaptación 6LBP+dCellNN usa decisiones locales de entrada y cabeza.
- [cimpoi2014dtd](https://doi.org/10.1109/CVPR.2014.461) — DTD. Colección y particiones. La deduplicación es local.
- [cimpoi2016fisher](https://doi.org/10.1007/s11263-015-0872-3) — C: bancos de filtros profundos para textura. No constituye la receta de los bloques congelados.
- [dalal2005hog](https://doi.org/10.1109/CVPR.2005.177) — D: histogramas de gradientes para detección humana. Aquí se usan como descriptor de textura con tamaño fijado.
- [demsar2006statistical](https://www.jmlr.org/papers/v7/demsar06a.html) — Comparaciones entre conjuntos con Wilcoxon y Friedman. Los valores exactos dependen de los resultados propios.
- [desa2026hipervit](https://arxiv.org/abs/2609.10917v1) — Preprint v1. Tabla 1, resultados de HiPerViT en DTD, FMD y KTH-TIPS2-b.
- [dosovitskiy2021vit](https://arxiv.org/abs/2010.11929) — D: ViT por parches. El bloque usa google/vit-base-patch16-224; la procedencia del pooler histórico sigue abierta.
- [fang2024eva02](https://doi.org/10.1016/j.imavis.2024.105171) — D: EVA-02. El bloque base usa la salida previa a clasificación y una transformación fijada por checkpoint.
- [garcia2008extension](https://jmlr.org/papers/v9/garcia08a.html) — Extensión para comparaciones múltiples. El no rechazo no constituye una prueba de equivalencia.
- [geifman2017selective](https://arxiv.org/abs/1705.08500) — C: clasificación selectiva. Aquí la salida temprana activa o evita un rescate.
- [gupta2026astexnet](https://doi.org/10.3390/app16125743) — D: ponderación multiescala, GeM y PCA. Se cita como comparación publicada, con sus particiones.
- [gupta2026hytexnet](https://doi.org/10.1016/j.knosys.2026.115482) — D: percentil local y DenseNet-121. Las versiones locales de backbone congelado y ajuste fino son distintas.
- [guyon2003feature](https://www.jmlr.org/papers/v3/guyon03a.html) — C: revisión de selección de variables. No prescribe el ranking ni los presupuestos locales.
- [han2021dynamic](https://doi.org/10.1109/TPAMI.2021.3117837) — C: revisión de redes dinámicas. La cascada local ejecuta extractores independientes.
- [haralick1979glcm](https://doi.org/10.1109/PROC.1979.11328) — D: estadísticas espaciales de textura. La implementación local fija niveles, distancias, ángulos y seis propiedades.
- [he2016resnet](https://doi.org/10.1109/CVPR.2016.90) — D: redes residuales. Se extraen ResNet-50/101 con checkpoints locales congelados.
- [he2022mae](https://doi.org/10.1109/CVPR52688.2022.01553) — D: autoencoders enmascarados. Se utiliza el encoder MAE-B y una salida agrupada o CLS según disponibilidad.
- [holm1979](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf#page=2) — Procedimiento secuencial de comparaciones múltiples. Texto contrastado en la copia de la USP.
- [huang2017densenet](https://doi.org/10.1109/CVPR.2017.243) — D: conexiones densas. La biblioteca usa DenseNet-121 congelada.
- [jain1991gabor](https://doi.org/10.1016/0031-3203(91)90143-S) — D: filtros Gabor para textura. Aquí se resumen respuestas con media y desviación sobre una rejilla fija.
- [khan2015compact](https://doi.org/10.1016/j.patrec.2014.07.020) — D: compresión informacional de textura y fusión tardía de color. Top-k conserva bloques completos.
- [kohavi1997wrappers](https://doi.org/10.1016/S0004-3702(97)00043-X) — C: selección wrapper. GFS local evalúa bloques completos mediante SVM.
- [kornblith2019similarity](https://proceedings.mlr.press/v97/kornblith19a.html) — D: similitud de representaciones con CKA. El ensamble complementario usa CKA lineal sobre entrenamiento productor.
- [liu2019survey](https://doi.org/10.1007/s11263-018-1125-z) — Contexto. Evolución de las representaciones de textura y límites de generalización entre dominios.
- [liu2021swin](https://doi.org/10.1109/ICCV48922.2021.00986) — D: atención jerárquica por ventanas desplazadas. Se usa Swin-T y salida agrupada.
- [ma2019eddi](https://proceedings.mlr.press/v97/ma19c.html) — C: adquisición de información mediante VAE parcial. La regla local usa umbrales de margen.
- [mallikarjuna2006kth](https://www.csc.kth.se/cvap/databases/kth-tips/kth-tips2.pdf) — Guía KTH-TIPS2. Muestras físicas, materiales y captura. La inversión de las particiones es local.
- [mehta2016drlbp](https://doi.org/10.1016/j.patrec.2015.11.019) — D: DRLBP publicado. El bloque drlbp local usa rotaciones e histograma restringido, sin reproducir el operador completo.
- [nan2017adaptive](https://proceedings.neurips.cc/paper_files/paper/2017/hash/d9ff90f4000eacd3a6c9cb27f78994cf-Abstract.html) — C: clasificación adaptativa bajo presupuesto. La compuerta local utiliza margen y costo de bloques.
- [neshov2025aggregation](https://doi.org/10.3390/electronics14234779) — Agregación de capas. Tabla 3 y protocolos de FMD, DTD, KTH y Soil.
- [ojala2002lbp](https://doi.org/10.1109/TPAMI.2002.1017623) — D: LBP multirresolución e invariancia. La biblioteca fija radios, vecinos y histogramas propios.
- [ojala2002outex](https://doi.org/10.1109/ICPR.2002.1044854) — Marco Outex. El reparto TC-00013 se verifica con el manifiesto.
- [oquab2024dinov2](https://arxiv.org/abs/2304.07193) — D: representación visual autosupervisada. Se usan DINOv2 Small, Base y Large congelados, con salida agrupada.
- [paiva2023rgb](https://doi.org/10.1016/j.image.2023.117028) — D: secuencias RGB. El hash, la SVD y la normalización de 256 componentes son decisiones locales.
- [peng2022beitv2](https://doi.org/10.48550/arXiv.2208.06366) — D: BEiT v2 y tokenizador visual. El bloque usa BEiT-v2-B ajustado previamente en ImageNet.
- [puig2010selection](https://doi.org/10.1016/j.patcog.2010.05.005) — D: selección de métodos independiente de aplicación. Top-k ordena candidatos dentro de cada entrenamiento.
- [scabini2023radam](https://doi.org/10.1016/j.patcog.2023.109802) — D: agregación multicapas y autoencoders aleatorios. La tesis no incorpora RADAM como bloque; el paper lo cita para el protocolo KTH.
- [scabini2025survey](https://doi.org/10.3390/jimaging11090304) — Evaluación de modelos congelados. Tabla 3, BEiTv2-B/16 ImageNet-21k.
- [sharan2013fmd](https://doi.org/10.1007/s11263-013-0609-0) — FMD. Reconocimiento de materiales. Los pliegues y semillas son locales.
- [sheth2025soil](https://doi.org/10.1016/j.engappai.2025.111425) — Contexto de clasificación y aumento de datos de suelos. No respalda por sí solo los grupos locales.
- [simon2022deeplumina](https://doi.org/10.1155/2022/9510987) — D: RGB y luminancia con ResNet101 y SVM. Los ajustes locales A y B conservan reservas de convergencia y protocolo.
- [simonyan2015vgg](https://arxiv.org/abs/1409.1556) — D: VGG. Se usa vgg16.tv_in1k congelado hasta la representación anterior al clasificador.
- [tan2019efficientnet](https://proceedings.mlr.press/v97/tan19a.html) — D: escalado de EfficientNet. Se usa B0 con pesos ra.in1k.
- [teerapittayanon2016branchynet](https://doi.org/10.1109/ICPR.2016.7900006) — C: salidas tempranas dentro de redes. La ruta local combina extractores independientes.
- [touvron2021deit](https://proceedings.mlr.press/v139/touvron21a.html) — D: DeiT y destilación. La biblioteca usa DeiT-S; el nombre no acredita identidad de todas las matrices históricas.
- [varma2003filter](https://doi.org/10.1109/CVPR.2003.1211534) — Subconjunto CUReT. La alternancia de índices pertenece a la evaluación local.
- [viola2001rapid](https://doi.org/10.1109/CVPR.2001.990517) — C: cascadas de detección. La tarea y la regla de margen locales difieren.
- [wang2018idk](https://proceedings.mlr.press/r16/wang18c.html) — C: cascadas de modelos. La selección local se hace con macro-F1 OOF y umbrales de margen.
- [woo2023convnextv2](https://doi.org/10.1109/CVPR52729.2023.01548) — D: ConvNeXt V2 y preentrenamiento enmascarado. Se usa Tiny con ajuste previo en ImageNet, sin ajuste local del backbone.
- [xu2012greedy](https://icml.cc/2012/papers/592.pdf) — C: aprendizaje bajo presupuesto de prueba. El costo local se proyecta por bloques.
- [zhai2023siglip](https://doi.org/10.1109/ICCV51070.2023.01100) — D: pérdida sigmoide de preentrenamiento imagen-texto. Se usa el encoder visual SigLIP-B; la receta histórica de entrada requiere verificación.
