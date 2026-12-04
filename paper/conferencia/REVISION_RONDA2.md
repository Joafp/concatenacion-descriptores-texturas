# Segunda revisión minuciosa del paper de conferencia (03-12-2026)

**Manuscrito:** `paper/conferencia/main.tex`, después de las correcciones de `REVISION_PANEL.md` y `REVISION_INDEPENDIENTE.md`.

## Qué se verificó

1. **Tabla de validación interna (Tabla II en el PDF):**
   - Las medias por descriptor de la Sección V-A salen de `datos/validacion_interna_por_descriptor.csv`: 21 bloques × 6 datasets × 2 cabezas, con 47 condiciones por cabeza.
   - Coinciden DINOv2-L 89,2; BEiTv2-B 88,8; SigLIP-B y DINOv2-B 88,2; EVA-02 B 88,0; SigLIP-B con ResMLP 89,6; MAE-B 73,0 y 78,4; CNN entre 79 y 86; GLCM 10,4 y LBP 35,8.
2. **Individual frente a Completa-22 (Tabla IV):**
   - Las 48 celdas, las medias, las Δ y los valores p coinciden con `datos/individual_vs_completa22.csv` y `datos/wilcoxon_completa_vs_individual.csv`.
3. **Recuentos por condición**, recalculados desde `paper/articulo/borrador_profesor/generated/primary22_beitv2_source_rows.csv`:
   - SVM: 33 victorias, 2 empates y 12 derrotas.
   - ResMLP: 29 victorias, 1 empate y 17 derrotas.
   - KTH-TIPS2-b con SVM: la concatenación gana solo en las particiones 1 y 3.
4. **Elección del Individual:**
   - SigLIP-B: 15 de 15 en FMD con cada cabeza y 18 de 20 en DTD.
   - DINOv2-L: CUReT y Outex con SVM.
   - Soil: principalmente EVA-02 B y SigLIP-B.
   - KTH con ResMLP: cuatro bloques distintos.
   - Outex con ResMLP: N-gramas.
5. **Costo (Tabla V):**
   - Las dimensiones y los tiempos de ajuste coinciden.
   - La relación de 20 a 81 veces sale de 20.652/1.024 y 20.652/256.
   - La latencia de Completa-22, entre 1,55 y 1,82 s, coincide con el panel de la revista (1.551,34 a 1.823,24 ms, RTX 4060).
6. **Método, contra el código:**
   - GLCM: 256 niveles, distancias 1–3 y 4 ángulos, 18 dimensiones. Con 256 niveles, el contraste puede valer cientos.
   - ResMLP: 256 unidades, 3 bloques, dropout 0,1, 100 épocas, paciencia 10 y lotes de 256.
7. **Compilación:** sin advertencias, sin citas ni referencias indefinidas, 43 claves presentes en `references.bib`, 6 páginas.

## Hallazgos y correcciones aplicadas

| Id | Severidad | Hallazgo | Corrección |
|---|---|---|---|
| C1 | MAYOR (error factual) | Las Conclusiones decían que SigLIP-B y DINOv2-L fueron los descriptores elegidos con más frecuencia. Los datos dicen SigLIP-B 61 de 94, EVA-02 B 12, DINOv2-L 7 y BEiTv2-B 6. Además, EVA-02 B no está en la familia autosupervisada de la Tabla I. | Conclusiones reescritas: «SigLIP-B (61 de 94), seguido de EVA-02 B y DINOv2-L». En Resultados se agregó el recuento total. |
| C2 | MENOR | Tabla IV: en la fila Media con SVM, 94,73 − 92,81 = 1,92, pero la tabla dice +1,93, porque la Δ se calcula sin redondear. | Título de la tabla: «calculada antes de redondear». |
| C3 | MENOR | La palabra clave salía en inglés («Index Terms») en un paper en español. | `\IEEEkeywordsname` = «Palabras clave». |
| C4 | MENOR | Bibliografía: «international Conference…» (VGG16, ViT) y «kaggle dataset» salían en minúscula. | Campos `note` protegidos con llaves. |
| C5 | MENOR | Tabla II: las columnas «KTH» y «Outex» no estaban definidas en el título. | Se agregó «KTH: KTH-TIPS2-b; Outex: TC 00013». |
| C6 | MENOR | Limitaciones: se decía que solo las particiones de FMD, Soil y DTD comparten imágenes. También las comparten las de CUReT y KTH-TIPS2-b (el entrenamiento de una es el test de otra). | «Las particiones de un mismo dataset comparten imágenes». |
| C7 | Trazabilidad | Los recuentos de elección y de victorias no tenían un CSV en `datos/`. | Nuevo `datos/eleccion_individual_por_condicion.csv` (94 filas: bloque elegido, dimensión y exactitud y macro-F1 de ambas opciones). |

## Cambio pedido por el coautor (03-12-2026)

El paper ya no menciona tiempos de ejecución ni latencias; queda solo con las métricas principales.
- **Tabla V:** se quitaron los tiempos de ajuste. Ahora la tabla da solo la dimensión media del Individual.
- **Subsección «Costo de concatenar»:** pasó a llamarse «Dimensión de la concatenación». Se quitaron los segundos, la CPU y la GPU, y el panel de latencia con la RTX 4060.
- **Introducción:** la tercera contribución ahora dice «dimensión y número de extractores».
- **Discusión:** se quitó «alarga el ajuste».
- **Limitaciones:** se quitaron las dos frases sobre los tiempos y la latencia del Individual.
- La comparación de dimensión (20 a 81 veces) y la necesidad de ejecutar los 22 extractores se mantienen.

## Revisión de las tablas contra el formato IEEE (03-12-2026)

**Ancho.** Medido con el ancho real de cada caja:

| Tabla | Ancho | Disponible |
|---|---|---|
| I | 234 pt | 252 pt (una columna) |
| II | 314 pt | 516 pt (dos columnas) |
| III | 223 pt | 252 pt (una columna) |
| IV | 336 pt | 516 pt (dos columnas) |
| V | 117 pt | 252 pt (una columna) |

No hay cajas desbordadas en el log.

**Formato IEEE:**
- Título arriba de la tabla, numeración romana y versalitas, que IEEEtran aplica solo.
- Sin líneas verticales (booktabs).
- Coma decimal coherente con el texto en español.

**Correcciones:**
- Los títulos decían «Cuadro» (el valor por defecto de babel en español) y el texto decía «Tabla». Se agregó la opción `es-tabla` a babel.
- La Tabla II estaba en `\scriptsize` (7 pt). Pasó a `\footnotesize` (8 pt), el tamaño mínimo recomendado para tablas IEEE, y sigue cabiendo con margen.

**Sin cambios:** el sombreado azul de la Tabla II. IEEE acepta color en la versión electrónica, y en gris sigue siendo legible porque los valores están escritos.

## Cambio a la plantilla Springer LNCS (04-12-2026)

Carlos pidió usar la plantilla «LaTeX2e Proceedings Templates» de Springer (`llncs.cls` v2.21 y `splncs04.bst`). Esto reemplaza el formato IEEE de las secciones anteriores; la versión IEEE queda en el historial de git (commit 8091097).

**Clase y textos:**
- `\documentclass[runningheads]{llncs}`, con autores en `\author`/`\institute`/`\email`, `\titlerunning` y `\authorrunning`.
- Nombres de la clase en español: Resumen, Palabras clave, Tabla, Referencias, Agradecimientos y Conflicto de intereses.

**Bloques finales:** Agradecimientos, Disponibilidad de datos, Uso de IA y Conflicto de intereses van ahora dentro del entorno `credits`, como en la muestra de Springer.

**Tablas (una sola columna, ancho de texto 12,2 cm = 346 pt):**
- Todas pasaron de `table*` a `table`.
- La de validación interna (Tabla 3) y la de Individual frente a Completa-22 (Tabla 4) se pusieron en `\scriptsize` para caber en el ancho, sin desbordes en el log.
- Se movieron a sus secciones de Resultados para que la numeración siga el orden de las citas: 1 biblioteca, 2 datasets, 3 validación, 4 Individual frente a Completa-22, 5 dimensión.

**Fuentes:** se agregó `lmodern`. Antes el PDF tenía fuentes Type 3 (mapa de bits); ahora las 23 son Type 1 vectoriales, como pide Springer.

**Bibliografía:**
- Estilo `splncs04`, que ordena alfabéticamente.
- `xurl` permite cortar la URL larga de Kaggle sin estirar los espacios.
- Se quitó la URL duplicada de DenseNet, que ya tiene DOI.

**Resultado:** 12 páginas con referencias y resumen de 215 palabras (Springer pide de 150 a 250).

## Sin cambios: decisiones de los autores

- **Taxonomía de la Tabla I.** EVA-02 B (preentrenamiento con imagen enmascarada, sin ajuste supervisado) figura entre los transformers supervisados. BEiTv2-B (con ajuste fino supervisado) figura entre los autosupervisados. El texto lo aclara. Reagruparlos es opcional.
- **Solapamiento con la revista.** La Tabla IV repite las cifras de Individual y Completa-22 del manuscrito de Pattern Recognition. Hay que declararlo según las políticas de ambas sedes.
- **Conferencia.** Faltan el nombre, el límite de páginas y si la revisión es doble ciego. Si es doble ciego, hay que quitar los autores, los correos, el agradecimiento y el enlace al repositorio.
- **Autoría del tutor.** Hoy figura en Agradecimientos.
