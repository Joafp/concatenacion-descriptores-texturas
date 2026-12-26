# Extensión de la evaluación en fondo de ojo

Protocolo de análisis del 23 de diciembre de 2026. Complementa el artículo de concatenación. Las estimaciones originales se conservan con sus definiciones. Los contrastes añadidos tras conocer resultados son exploratorios.

## 1. Escala de entrada y regularización

Para cada imagen se normaliza cada descriptor z por su norma L2, con divisor mínimo 10⁻¹². Se concatenan los bloques y se vuelve a aplicar L2 al vector completo. Con m bloques no nulos de norma uno, la norma antes del último paso es √m. Para 22 bloques vale 4,6904. Tras el segundo paso cada bloque contribuye 1/22 de la energía. Un bloque nulo se conserva como cero. La dimensión sigue siendo 20.652.

| Contraste | Configuraciones | Interpretación |
|---|---|---|
| Escala | Completa-22 histórica con C=1 y L2 por bloque frente a Completa-22 con doble L2 y C=1 | Cambio observado al modificar la escala, con la variabilidad entre ajustes ya documentada |
| Selección de C | Completa-22 doble L2 con C=1 frente a doble L2 con C elegido internamente | Ganancia o pérdida del procedimiento de selección |
| Aporte de clásicos | Completa-22 menos Preentrenados-16, ambas con doble L2 y C elegido en cada alternativa | Aporte incremental bajo igual presupuesto de ajuste |
| Control de C | Repetir la comparación de 22 frente a 16 fijando C=1 en ambas | Comprueba si la conclusión depende del ajuste de C |

C regula la penalización por errores en la SVM. Cambiar la escala de entrada con C fijo cambia la regularización efectiva. Con bloques unitarios la segunda normalización reescala todo el vector y preserva su dirección. No introduce por sí misma información adicional. C no es un parámetro de ResMLP.

## 2. Selección y evaluación

- Cabeza de la extensión principal del estudio de familias: SVM lineal de cuML en GPU, pesos de clase equilibrados. Mantener las representaciones congeladas. Ajustar la SVD de N-gramas dentro de cada división de entrenamiento.
- C en {0,01, 0,1, 1, 10, 100}. Elegir por el mayor macro-F1 medio de cuatro pliegues internos de entrenamiento para cada alternativa y partición externa. En empate exacto preferir el menor C. Conservar las curvas y señalar selecciones en los extremos. Es el mejor C de la rejilla en validación, no un óptimo universal.
- Glaucoma y toxoplasmosis ocular conservan las particiones 1.4 de cinco pliegues externos por semilla (42, 123, 2026). Agrupación por archivo, sin garantía de independencia entre pacientes. El análisis es retrospectivo.
- DeepDRiD conserva intacto el resultado publicado de A a C. Para nuevas variantes usar A para selección interna agrupada por paciente y B como validación exploratoria independiente de esa selección. Declarar el cambio de partición, no comparar B contra puntuaciones históricas de C ni combinar ambos. A contiene 1.200 imágenes y B 400 de 100 pacientes.
- Informar las diferencias pareadas por partición antes de redondear. Resumir primero por colección. La tabla de todas las familias es descriptiva. Elegir después una familia con la mayor puntuación de prueba y presentar esa misma cifra como rendimiento de una nueva regla de selección introduciría sesgo.

## 3. Concatenaciones

| Grupo operativo de la Tabla 1 | Bloques | Dimensión externa |
|---|---|---:|
| Clásicos | LBP, LBP-rot, Gabor, GLCM, HOG, N-gramas RGB con SVD | 2.220 |
| CNN | VGG16, ResNet-50 y 101, DenseNet-121, EfficientNet-B0, ConvNeXt V2-T | 11.264 |
| Transformers del grupo de la Tabla 1 | ViT-B/16, DeiT-S, Swin-T, EVA-02 B | 2.688 |
| Autosupervisados o multimodales | DINOv2-S, B y L, MAE-B, SigLIP-B y BEiTv2-B | 4.480 |
| Preentrenados-16 | Unión de los tres grupos de redes | 18.432 |
| Completa-22 | Clásicos y Preentrenados-16 | 20.652 |

Los grupos son disjuntos por convenio del paper. Las categorías mezclan arquitectura y tipo de preentrenamiento. Una red autosupervisada puede tener arquitectura transformer. Las diferencias observadas no aíslan causalmente la arquitectura. Un rendimiento bajo de Clásicos-6 por separado no demuestra que esos seis bloques sean redundantes al añadirlos.

## 4. RETFound y el artículo del profesor

[Zhou et al., Nature 622, 156–163 (2023)](https://doi.org/10.1038/s41586-023-06555-x) desarrollaron modelos distintos para fotografías de fondo de ojo (CFP) y tomografía de coherencia óptica (OCT). Usaron primero imágenes naturales y luego preentrenamiento autosupervisado retiniano. La cifra conjunta de 1,6 millones abarca 904.170 fotografías y 736.442 imágenes OCT. Véanse la [Figura 2 y los métodos](https://pmc.ncbi.nlm.nih.gov/articles/PMC10550819/).

| Aspecto | Zhou et al. | Extensión del proyecto |
|---|---|---|
| Adaptación | Ajuste fino con etiquetas en las tareas posteriores | Extractor congelado y la misma SVM para todos los vectores |
| Retinopatía | AUROC de 0,943 en APTOS-2019, 0,822 en IDRiD y 0,884 en MESSIDOR-2 en evaluación interna | DeepDRiD binaria con grados 0 frente a 1–4 |
| Métricas | AUROC y análisis de precisión–recobrado | Exactitud, macro-F1, métricas por clase y matrices de confusión |
| Interpretación | Rendimiento de modelos adaptados a esas cohortes | Utilidad de las representaciones para este protocolo |

IDRiD y DeepDRiD son datasets distintos. Comparar directamente 0,943 de AUROC con un porcentaje de exactitud sería incorrecto. La comparación cuantitativa propia exige los mismos datos y clasificador. El antecedente científico se discute como contexto.

Usar el [código oficial](https://github.com/rmaphoh/RETFound) y [RETFound_mae_natureCFP](https://huggingface.co/YukunZhou/RETFound_mae_natureCFP). Congelar los pesos, modo evaluación, obtener un vector de 1.024 componentes antes de la cabeza. Comparar RETFound individual con DINOv2-B y DINOv2-L. El segundo iguala la dimensión, aunque las recetas de preentrenamiento siguen siendo distintas. La comparación no atribuye causalmente las diferencias al dominio de preentrenamiento.

| Pregunta | Diferencia en puntos porcentuales |
|---|---|
| ¿Qué extractor individual conviene? | RETFound menos DINOv2, por tamaño |
| ¿Aporta RETFound a las redes generales? | Preentrenados-17 (19.456 dimensiones) menos Preentrenados-16 |
| ¿Aporta RETFound a la biblioteca completa? | Completa-23 (21.676 dimensiones) menos Completa-22 |
| ¿Siguen aportando los clásicos tras incluir RETFound? | Completa-23 menos Preentrenados-17 |

## 5. Resultados por clase

Presentar una matriz por colección, clasificador y alternativa. Filas de clase real, columnas de predicción. Dar recuentos y porcentajes normalizados por fila, soporte, precisión, sensibilidad, especificidad uno contra el resto y F1. Conservar etiquetas mixtas en toxoplasmosis. Distinguir las clases clínicas de los grupos de descriptores.

En validación repetida, cada imagen aparece en prueba una vez por semilla. Indicar el denominador de predicciones y el de imágenes únicas. El macro-F1 calculado desde una matriz agrupada puede diferir de la media de macro-F1 por pliegue. Conservar esta última para contrastar con el artículo. Las predicciones de reajustes se informan como análisis de sensibilidad y no como reconstrucción exacta de predicciones originales ausentes. En DeepDRiD cuatro fotografías de un paciente no son cuatro pacientes independientes.
