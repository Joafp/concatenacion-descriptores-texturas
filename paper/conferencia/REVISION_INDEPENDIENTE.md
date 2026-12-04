# Revisión independiente del artículo de conferencia

Archivo revisado: `main.tex` (IEEEtran, español). Panel simulado con el skill `academic-paper-reviewer`: metodología y estadística, dominio de clasificación de texturas, costo práctico y abogado del diablo. No se leyó `REVISION_PANEL.md`.

Estado final: compila sin errores, sin referencias ni citas indefinidas, **6 páginas** (la columna derecha de la página 6 queda con espacio libre). Se borraron `.aux`, `.log`, `.blg` y `.out`. No se hizo commit.

## 1. Hallazgos principales del panel

| # | Severidad | Revisor | Hallazgo | Estado |
|---|---|---|---|---|
| H1 | Mayor | Abogado del diablo | La Discusión afirmaba que "el beneficio de concatenar no requiere la biblioteca entera, sino una parte bien elegida". El artículo no evalúa subconjuntos, así que los datos no lo respaldan. | Corregido: queda como hipótesis. |
| H2 | Mayor | Abogado del diablo / estadística | La conclusión "si solo importa la exactitud, concatenar ayuda en promedio" choca con p = 0,094 y 0,31 con n = 6. Faltaba aclarar que un p alto no demuestra equivalencia. | Corregido en el resumen, en Métricas, en la Discusión y en las Conclusiones. |
| H3 | Mayor | Dominio | Clasificación de modelos incorrecta. EVA-02 B figuraba como "transformer supervisado", pero el checkpoint usado es `eva02_base_patch14_224.mim_in22k` (solo preentrenamiento por imagen enmascarada, sin ajuste fino supervisado; verificado en `scripts/benchmark_kth_top4_components.py`). BEiTv2-B, en la familia "autosupervisada", usa `in1k_ft_in22k_in1k`, con ajuste fino supervisado. | Corregido en el texto de Metodología y matizado en Resultados. La Tabla I mantiene las familias (ver sección 4). |
| H4 | Mayor | Metodología | "Parada temprana" sin criterio. En el manuscrito de revista, el criterio es la pérdida de entrenamiento con paciencia de 10 épocas, sin conjunto de validación. Un revisor lo preguntaría. | Corregido. |
| H5 | Media | Estadística | La ganancia de Outex con SVM (+5,59, la mayor) sale de una sola partición. CUReT tiene dos. Ambas medias pesan igual que las demás. | Corregido: aclarado en Resultados, Discusión y Limitaciones. |
| H6 | Media | Estadística | En KTH-TIPS2-b con SVM, la media sube 1,94 puntos, pero Completa-22 gana solo en 2 de las 4 particiones (verificado en `primary22_beitv2_source_rows.csv`). | Agregado en Resultados. |
| H7 | Media | Abogado del diablo | "El descriptor elegido coincide con los líderes de la Tabla II" es exagerado: en KTH-TIPS2-b con ResMLP se eligieron cuatro descriptores distintos en cuatro particiones (Swin-T, BEiTv2-B, DINOv2-S, ViT-B/16), y en Outex con ResMLP se eligió N-gramas, que no figura en la tabla. | Corregido ("suele coincidir" y se nombran las dos excepciones). |
| H8 | Media | Dominio | La explicación de GLCM decía que dividir por la norma hace dominar a las propiedades de mayor escala. Es la falta de estandarización por coordenada lo que las hace dominar; la norma L2 conserva las proporciones. | Corregido. |
| H9 | Media | Costo | El costo de entrenamiento no favorece al Individual: elegirlo exige extraer y evaluar los 22 descriptores. La ventaja aparece solo en inferencia. | Agregado en la sección de Costo. |
| H10 | Media | Dominio / abogado del diablo | La norma por bloque da a los seis bloques clásicos, muy débiles, 6/22 de la norma al cuadrado del vector. Esto es relevante para la caída en FMD. | Agregado en la Discusión. |
| H11 | Menor | Metodología | Faltaban dos salvedades: (a) ResMLP no es determinista, así que las diferencias de décimas (CUReT +0,20, Outex −0,29) son frágiles; (b) no se verificó si los corpus de preentrenamiento incluyen imágenes de estos datasets. Ambas ya figuran en el manuscrito de revista. | Agregado en Limitaciones, sin cifras nuevas. |
| H12 | Menor | Estadística | La contribución 2 decía "pruebas exactas por dataset", pero la prueba usa los datasets como bloques. La contribución 3 hablaba de "latencia de extracción", pero lo medido es la latencia de inferencia, y solo de Completa-22. | Corregido. |
| H13 | Menor | Costo | "Entre 20 y 80 veces": 20.652/256 = 80,7, así que el valor correcto es 81. Además, "veces menos" es confuso en español. | Corregido a "entre 20 y 81 veces más" en los cuatro lugares. |

Puntos fuertes que reconoce el panel: el Individual se elige sin mirar el test, con la misma normalización y las mismas cabezas que Completa-22; la prueba de Wilcoxon es exacta, informa el p mínimo posible y no presenta los recuentos por condición como inferencia; y el sesgo de regularización de la SVM (norma √22 frente a 1) ya estaba declarado.

## 2. Verificación de cifras

Se revisaron todas las cifras del resumen, el texto y las Tablas I, III, IV y V contra los CSV de `datos/`. También se revisaron los recuentos de victorias y empates, la identidad del Individual y la latencia contra las fuentes originales. Los p de Wilcoxon se recalcularon a mano a partir de los rangos: 3/64·2 = 0,094; 10/64·2 = 0,3125; 14/64·2 = 0,4375. Las medias de validación interna por descriptor se recalcularon con awk.

**Cifra errónea encontrada (1):**

| Lugar | Antes | CSV | Después |
|---|---|---|---|
| Tabla V, CUReT, SVM, ajuste del Individual | 8,0 s | 7,946 s | **7,9** |

**Imprecisiones de redondeo o formulación (no son errores de datos):**

| Lugar | Antes | Después |
|---|---|---|
| Resumen, Costo, Discusión, Conclusiones | "entre 20 y 80 veces" | "entre 20 y 81 veces" (20.652/256 = 80,7) |

**Cifras comprobadas y correctas:** todas las de la Tabla IV (exactitud, macro-F1, Δ, medias y p); dimensiones y tiempos de la Tabla V, salvo el anterior; 33/47 con 2 empates (SVM) y 29/47 con 1 empate (ResMLP); medias de validación interna (89,2; 88,8; 88,2; 88,0; 89,6; 73,0; 10,4; 35,8; 54,7); rango de las CNN (79 a 86 %); valores puntuales (78,3; 92,2; 3,4; 47,0; 89,4); latencia de 1,55 a 1,82 s (`online_means.csv`, Completa-22: de 1551 a 1823 ms); tamaños de los datasets (`DATA_AVAILABILITY.md`); sumas de dimensiones de la Tabla I (2.220 + 11.264 + 2.688 + 4.480 = 20.652); 47 condiciones; identidad del Individual (`individual_identity.tex`). La negrita de la tabla generada coincide con el máximo de cada columna.

Cifras nuevas introducidas en el texto, todas derivadas de los CSV: 78,4 % (MAE-B con ResMLP), 2,1 % (azar con 47 clases), "2 de 4 particiones" en KTH con SVM y "6 de 22 unidades de norma al cuadrado".

## 3. Cambios en `main.tex` (antes → después)

1. **Resumen.** "las representaciones autosupervisadas y multimodales encabezan la lista" → "las representaciones con preentrenamiento autosupervisado o multimodal ocupan los primeros puestos". Se aclara que el Wilcoxon es sobre la exactitud y se agrega "lo que tampoco demuestra que ambas opciones sean equivalentes". "20 y 80 veces" → "20 y 81 veces ... y ejecutar los 22 extractores en cada imagen".
2. **Introducción, contribuciones.** "pruebas exactas por dataset" → "una prueba exacta que usa cada dataset como bloque". "latencia de extracción" → "latencia de inferencia de la concatenación completa".
3. **Biblioteca.** "Cuatro son transformers supervisados" → ViT, DeiT y Swin supervisados; EVA-02 B con preentrenamiento enmascarado y sin ajuste fino supervisado. Se agrega que BEiTv2-B incluye ajuste fino supervisado en ImageNet. "salida anterior al clasificador o el token de clase" → "... o, según el modelo, la salida agrupada o el token de clase".
4. **Clasificadores.** "con parada temprana" → criterio explícito: pérdida de entrenamiento, paciencia de 10 épocas, restaura el mejor estado y no usa conjunto de validación.
5. **Métricas.** Se agrega que un p alto indica falta de evidencia y no equivalencia.
6. **Resultados, cada descriptor.** Se matiza el primer patrón (se incluye EVA-02 B y se presenta MAE-B como excepción, con su valor en ResMLP). "el mejor es BEiTv2-B" → "el mejor con SVM". "GLCM llega a 3,4 %" → "se queda en 3,4 % ... (azar: 2,1 %)". Se reescribe la frase ambigua de LBP: "la media pasa de 35,8 % a 54,7 %, y en CUReT, de 47,0 % a 89,4 %".
7. **Resultados, Individual frente a Completa-22.** Se agrega que Outex tiene una sola partición y que en KTH-TIPS2-b con SVM Completa-22 gana en 2 de 4 particiones. Se arregla la frase de ResMLP, que no tenía sujeto ("y pierde en FMD"). "coincide con los líderes" → "suele coincidir", con las excepciones de KTH-TIPS2-b y de Outex con ResMLP.
8. **Costo.** "entre 20 y 80 veces menos" → "Completa-22 usa ... entre 20 y 81 veces más". La latencia se aclara "según el dataset y el clasificador". Se agrega que en entrenamiento ambas opciones extraen los 22 descriptores.
9. **Tabla V.** CUReT, SVM, ajuste del Individual: 8,0 → 7,9.
10. **Discusión, ¿vale la pena?** Se agregan "en una sola partición" y "eso no prueba que no exista una diferencia". 80 → 81.
11. **Discusión, descriptor bien elegido.** "SigLIP-B solo supera" (ambiguo) → "por sí solo supera". "lo empeora" → "la reduce". La afirmación sobre subconjuntos se reformula como hipótesis no evaluada.
12. **Discusión, normalización.** "mismo peso total" → "misma norma". Se agrega la contrapartida de 6/22 para los bloques clásicos. Se corrige el mecanismo: la norma conserva las proporciones entre propiedades.
13. **Limitaciones.** Se agregan Outex y CUReT con pocas particiones, la no determinación de ResMLP y el solapamiento de preentrenamiento no auditado. "panel online" → "panel de medición", por coherencia con la sección de Costo.
14. **Conclusiones.** 80 → 81. "fueron los mejores descriptores individuales" → "los elegidos con más frecuencia". "concatenar ayuda en promedio" → "mejoró la media en estos seis datasets, aunque sin evidencia estadística concluyente".

No se agregaron referencias ni experimentos, ni resultados de Top-k o cascadas.

## 4. Problemas detectados y no corregidos (decisión de los autores)

1. **Familias de la Tabla I.** EVA-02 B sigue en "Transformer" y BEiTv2-B en "Autosup./multimodal". Se corrigió el texto, pero mover modelos entre familias cambia los totales por familia (2.688 y 4.480) y la agrupación de la tabla generada. Los autores deben decidir si reagrupan las familias o renombran "Transformer" como "Transformer (supervisado o MIM)".
2. **LBP-rot.** Internamente es el bloque `drlbp` y `references.bib` tiene `mehta2016drlbp`, pero la parametrización del manuscrito de revista (P = 8, R = 1, ocho rotaciones, códigos en [0,10]) no coincide claramente con el DRLBP original y la revista no lo cita. No se agregó la cita para no atribuir algo dudoso.
3. **Agrupación interna en KTH-TIPS2-b.** El manuscrito de revista conserva una salvedad sobre la agrupación interna de algunos controles archivados de KTH-TIPS2-b, que podría afectar la elección del Individual en ese dataset. No se incluyó porque su alcance no está claro con los datos de esta carpeta.
4. **Convergencia de la SVM.** Con d = 20.652 y un máximo de 10.000 iteraciones, no consta si la SVM convergió en Completa-22. Conviene confirmarlo o declararlo.
5. **Hardware del tiempo de ajuste.** No se indica en qué equipo se midió. Solo se indica el de la latencia.
6. **Disponibilidad de datos.** La URL apunta a `main` y la carpeta del paper, hoy `paper/conferencia/` (incluida `datos/`), no está versionada en git. Conviene hacer commit y citar un commit congelado, como hace la revista.
7. **Latencia de DTD con SVM.** El manuscrito de revista señala una pausa nocturna que afecta la media de DTD con SVM en el panel. El valor de Completa-22 (1,61 s) queda dentro del rango informado, así que no se cambió.
8. **Cosmético.** Hay un `Underfull \hbox` en la URL de disponibilidad de datos y el paquete `multirow` no se usa. Ninguno de los dos afecta el resultado.
