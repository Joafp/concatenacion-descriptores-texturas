# Ronda 7: revisión minuciosa (texto, números y formato)

Fecha: 2026-11-28 (tarde) · Para: Carlos y Joaquín, antes de la reunión del 30-11.

- **Qué se revisó:** `main_en.tex` (versión de envío a Pattern Recognition),
  línea por línea, a partir del commit `a3d7325`. Los cambios de fondo se
  replicaron en `main.tex` (español).
- **Cómo:** en loop, con las skills `academic-paper-reviewer` (revisión) y
  `academic-paper` (modo revisión):
  1. lectura completa;
  2. verificación de cada cifra contra los CSV/TXT del repo;
  3. aplicación de los arreglos claros;
  4. compilación;
  5. relectura del diff (re-revisión);
  6. segunda compilación y control visual del PDF.
- **Límites:**
  - Carlos no estaba, así que el panel no se confirmó.
  - Todos los "revisores" son el mismo modelo.
  - No se corrió ningún experimento: todo sale de archivos que ya están en
    el repo.
  - **Nada está commiteado.** Los cambios quedan en el working tree para que
    los revisen.

## Actualización 29-11: correos y trazabilidad

- **Correos institucionales corregidos** (ES y EN): `ayalabicho018@fpuna.edu.py` (Carlos) y `joad.d@fpuna.edu.py` (Joaquín). Los borradores archivados (`main_actual_*`, `main_previo.tex`, `paper/articulo/`) conservan los viejos.
- **La trazabilidad sale del paper.** Las rutas internas (`results/analysis/..._v3/`, columnas como `b_top4_acierta_cascada_falla`) se leían como documentación interna y ocupaban casi una página del inglés.
  - Ahora *Data and code availability* es un párrafo corto: snapshot congelado, guía de datos y script de verificación.
  - En español se eliminó el apéndice «Trazabilidad» y queda el mismo párrafo.
  - El mapa tabla → archivo, con la numeración EN y ES, pasó a [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md#source-of-each-table-and-figure). Se verificó que todas las rutas existen en el commit congelado `97e4a8a`.
  - Se corrigió de paso la ruta de la curva interna, que está separada por dataset: `results/exploratory/k_sweep/<dataset>/k_sweep_inner.csv`.
- **Páginas:** el inglés baja de 35 a **34**, así que recuperamos una página de margen. El español queda en 22.

## 1. Decisión simulada: sigue en revisión mayor

El motivo de fondo no cambió desde la ronda 6:
- el ahorro del 75 % es **proyectado**;
- la única latencia medida es de otra política.

Esta ronda encontró y corrigió **problemas de completitud y precisión** que
un revisor de Pattern Recognition sí marcaría:
- resultados anunciados pero no reportados;
- parámetros sin definir;
- una afirmación del resumen incompleta;
- formatos numéricos mezclados.

| Dimensión | R6 | R7 | Motivo del cambio |
|---|---:|---:|---|
| Rigor metodológico | 68 | 70 | Pruebas estadísticas declaradas en un solo lugar y familia de Holm completa |
| Originalidad | 55 | 55 | Sin cambios |
| Claridad | 82 | 85 | β y λ definidos, E2/E5 presentados, GFS definido, sin calcos del español |
| Reproducibilidad | 88 | 90 | Parámetros del panel y de N-gramas reproducibles desde el texto |
| Relevancia | 58 | 58 | Sigue dependiendo de medir E1 en línea |

## 2. Hallazgos aplicados (ES y EN, salvo que se indique)

**Mayores**

| # | Hallazgo | Arreglo | Fuente verificada |
|---|---|---|---|
| R7-1 | **Familia de Holm incompleta.** El texto decía que Holm se aplicaba a tres comparaciones (Top-4 directo, cascada restringida a ResNet-50 y Completa-22), pero solo reportaba una. Un revisor pide las otras dos. | Dos filas nuevas en la Tabla 5: vs. ResNet-50, +0,20 pp, p = 0,1562, p_Holm = 0,4688; vs. Completa-22, **−0,37 pp**, p = 0,8438, p_Holm = 1,0000. Texto: «ninguna de las tres diferencias es significativa». | `carlos/analisis_paper/e1_contrastes.txt` |
| R7-2 | **β y λ sin definir** en §3.3 («λ = 0,25, β = 8» sin fórmula). | Se definieron:<br>- sorteo sin reposición con probabilidad ∝ (n − r + 1)^β;<br>- la diversidad ordena por macro-F1 interno reescalado a [0, 1], menos λ por la CKA lineal media con los bloques ya sorteados. | `src/run_diversity_lottery.py:59-78`, `src/run_weighted_lottery_selection.py:61-66` |
| R7-3 | **El cuantil elegido no se decía.** El apéndice de E2 asume q = 0,25 sin que el texto lo haya establecido. | «La selección eligió una cascada con q = 0,25 en las 27 condiciones.» | `selection_pretest.json` de las 27 condiciones (todas cascada y q = 0,25) |
| R7-4 | **Resumen incompleto:** decía «pérdidas de accuracy en KTH-TIPS2-b», pero el margen con ensamble también pierde en FMD (−0,46 y −0,40) y en DTD con SVM (−0,17); la media con SVM baja 0,27. | «las mayores pérdidas de accuracy en KTH-TIPS2-b (cerca de 1,5 puntos)». | Tabla 6 |
| R7-5 | **Métodos estadísticos dispersos.** El IC [−0,17; +0,19] no decía cómo se calculó. | Un párrafo en Protocolo:<br>- pruebas exactas (Wilcoxon, Friedman, McNemar);<br>- Holm por familia;<br>- intervalos y cotas con t de Student de 5 gl. | `e1_no_inferioridad.txt` (IC con t, 5 gl) |

**Menores**

| # | Hallazgo | Arreglo |
|---|---|---|
| R7-6 | E2 y E5 aparecían sin presentarse; la Tabla 1 solo nombra E1 y E4. | Una frase para cada uno en Protocolo. |
| R7-7 | La familia de Holm de E2 no decía su tamaño. | «nueve comparaciones (tres pares de compuertas en tres cuantiles)», según `e2_statistics.csv`. |
| R7-8 | Cita equivocada en la primera frase: «banco de filtros orientados» se citaba con Haralick (GLCM). | Se agregó «estadísticas de coocurrencia» y la cita de Jain y Farrokhnia (Gabor). |
| R7-9 | En el Apéndice A, cinco backbones de la biblioteca no tenían cita: VGG16, EfficientNet-B0, EVA-02, MAE y BEiTv2. | Se citaron. Las entradas ya estaban en `references.bib`; se revisaron autores, venue, año y DOI. |
| R7-10 | La fila de N-gramas («RGB quantization by 12; 8,192 bins») era ambigua. | Ahora dice: valores RGB divididos por 12, códigos llevados por hash a 8.192 bins y SVD ajustada con entrenamiento (`src/rgb_ngram_descriptor.py`, `run_rgb_ngram_outex13_official.py:27`). |
| R7-11 | GFS se mencionaba sin definirlo. | «agrega en cada paso el bloque que más mejora el macro-F1 interno». |
| R7-12 | El operador ∥ de la Ec. 1 no estaba definido. | Definido. |
| R7-13 | No se decía que cada cabeza tiene su propio ranking (las dimensiones de Top-4 difieren: 3.144 con SVM y 3.170 con ResMLP). | «Cada condición y cada cabeza tienen su propio ranking.» |
| R7-14 | **Solo EN.** Formatos mezclados: las Tablas 2, 6 y A.3 usaban proporciones (0,8703) y el resto porcentajes. | Todo en porcentaje, con «(%)» en los títulos. Se revisó cada conversión celda por celda. |
| R7-15 | **Solo EN.** Calcos del español: «reservation» (×3), «matrices are historical», «Its input audit» (antecedente ambiguo), «profiles combine sessions». | «caveat»; «feature matrices come from an earlier extraction run»; «The input audit prepared for that run»; «come from different measurement sessions». |
| R7-16 | **Solo EN.** «ten official tests». | «ten official splits». La cita de FMD se movió junto a FMD. |
| R7-17 | «pp» no estaba definido. | Se definió en el primer uso. |
| R7-18 | Las Tablas 5 y 7 tenían columnas justificadas con huecos grandes. | Alineación a la izquierda (`array`). |
| R7-19 | **Solo EN.** Detalles de formato. | - Separadores de keywords.<br>- Δ de la Tabla B.2 en modo matemático.<br>- Frase duplicada en el Apéndice C.<br>- Pie de la Fig. 1 redundante.<br>- «RGB» en el pie de la Fig. 3. |
| R7-20 | **Solo EN.** Disponibilidad de datos no indicaba la fuente de la Tabla 5. | Se agregaron `e1_contrastes.txt` y `e1_no_inferioridad.txt` (ambos existen en el commit congelado `97e4a8a`). |

**Páginas (EN).** Con las cinco referencias nuevas y el texto agregado, el PDF
subió a 37 páginas. Se volvió a **35**, que es el máximo de la guía, sin
recortar contenido:
- parámetros de flotantes más permisivos;
- se quitaron tres `\FloatBarrier` que dejaban páginas casi vacías (después
  de la Tabla 7 y al final de los Apéndices A y C);
- la Tabla A.1 en `\small`.

**Ojo:** ahora **no queda margen**. Cualquier agregado (por ejemplo, el
párrafo de contribuciones de §4) obliga a recortar en otro lado.

## 3. Verificado, sin cambios (todo coincide)

- **Totales de la Tabla 4:** 6.963 / 1.327 / 1.176 / 472 / 168.
- **Δ por dataset desde la Tabla 4:**
  - DTD: (157 − 141) / 18.800 = +0,085;
  - CUReT: −4 / 5.612;
  - Soil: +2 / 1.140;
  - KTH: +4 / 4.752.
- **Identidades:** 1.176 − 472 = 704 y 168 − 151 = 17.
- **Outex:** −2 = 1 acierto preservado − 3 correcciones omitidas.
- **Medias de las tablas:** todas las columnas de las Tablas 3, 6, B.1, B.2 y
  C.1, y de E5 (94,89).
- **Conteos:**
  - Top-4 supera a Individual en 11 de 12 comparaciones;
  - cada ensamble mejora en 9 de 12 (FMD ×2 y KTH con SVM no mejoran);
  - Outex: +2,35 y +2,94 pp con +85,66 y +73,76 ms.
- **Llamadas:**
  - panel: 36.264 imágenes × 2 cabezas × 5 políticas = 362.640;
  - E1: 31.984 predicciones.
- **Sensibilidad sin un dataset:** −0,019 sin Soil y +0,075 sin Outex.
- **p95 de Soil:** 117,6 → 136,7 y 128,4 → 145,4 (`latencia_p95_reunida.csv`).
- **E2:**
  - el margen supera al puntaje máximo por 0,204 pp y a la entropía por
    0,474 pp, calculado con los valores sin redondear;
  - el puntaje máximo da 94,25 en los dos modos (94,2543 y 94,2485), así que
    es legítimo.
- **LBP-rot:** el intervalo `[0,10]` es correcto, porque el último bin de
  `np.histogram` es cerrado.
- **Dimensiones:** suman 20.652; Top-4 usa el 15,2 % con SVM.

## 4. Preguntas para Joaquín (no se pueden resolver desde el repo)

| # | Pregunta | Por qué importa |
|---|---|---|
| J1 | ¿Por qué en KTH-TIPS2-b la primera etapa solo puede ser ResNet-50 o BEiTv2-B? ¿Es por el preprocesamiento de SigLIP? | Un revisor lo va a preguntar, y alcanza con media frase. |
| J2 | ¿Qué es la «additional DTD observation» de 9.400 llamadas (una partición × 5 políticas)? | El paper la menciona sin explicarla. |
| J3 | ¿Qué CPU, RAM y versiones de PyTorch, CUDA y scikit-learn usó el panel? | La clasificación corre en CPU, así que la latencia depende de ella. Pattern Recognition suele pedirlo. |
| J4 | Completa-22 con SVM difiere entre la tabla estática y el panel por 0,03 a 0,06 pp en DTD, FMD, KTH y Soil. ¿Es la reextracción de ViT-B/16 y DeiT-S? | Hoy solo se explica Outex. |
| J5 | ¿Por qué RGB N-gramas + SVD queda fuera del ranking de 21 bloques? | El paper no da el motivo. |

## 5. Para decidir en la reunión (con texto listo)

**1. Resumen (DA2 y DA3 de la ronda 6).** Agregarlo no cambia la paginación,
porque la página 1 tiene espacio.

> At matched escalation counts, the margin did not differ significantly from
> maximum-score or entropy gates. Against all 22 blocks, the SVM
> noninferiority bound (−1.80 points) exceeds the one-point margin.

**2. Párrafo de contribuciones en la Introducción (E1 de la ronda 6).**
Ocupa cerca de 1/3 de página, así que hay que compensar.

> This paper makes three contributions. First, it separates two decisions
> that descriptor-fusion systems usually make together: how many blocks to
> concatenate and which images need them. Second, with the representation
> fixed, it decomposes the accuracy difference between direct and
> conditional use into corrections and overwritten correct decisions, and
> isolates the gate's contribution with a matched-count randomized control.
> Third, it reports projected extraction cost for the exact cascade and
> measured single-image latency, including tail latency, for a related
> margin-gated ensemble.

**3. Declaración de IA (obligatoria en Elsevier).** Hoy no está en el PDF, a
pedido de Joaquín. Texto estándar de Elsevier, completado con el registro de
`REVISION_PARA_REVISTA.md`:

> During the preparation of this work the authors used OpenAI Codex and
> Claude (Anthropic) in order to edit and translate the text, prepare LaTeX
> and figure code, and check reported counts against archived files. After
> using these tools, the authors reviewed and edited the content as needed
> and take full responsibility for the content of the publication.

**4. Etiquetas E1, E2, E4 y E5, sin E3.** Un revisor puede preguntar por E3.
Las opciones son:
- renumerar solo en el paper, aunque eso rompe la correspondencia con las
  carpetas del repo;
- agregar «labels follow the experiment log».

**5. Pendientes que vienen de la ronda 6:**
- la frase sobre memoria (P1): la cascada sigue necesitando los cuatro
  extractores residentes;
- la licencia de las fotos de KTH-TIPS2-b (D4);
- la frase de posicionamiento frente a Neshov (D2);
- CUReT en gris (D3).

## 6. Estado de los archivos

- **Modificados:**
  - `carlos/main_en.tex` y `carlos/main.tex`;
  - `carlos/main_topk_margen_en.pdf` (35 páginas) y
    `carlos/main_topk_margen.pdf` (23 páginas, antes 22).
- **Compilación:** las dos versiones compilan sin errores, sin referencias
  rotas y sin avisos de BibTeX (EN con XeLaTeX y Times New Roman, ES con
  pdfLaTeX y la clase CAS).
- **Sin commit ni push.** Antes de commitear, hacer `git pull origin main`.
- **Overleaf:** no se tocó. `overleaf_topk_margen.zip` y el paquete de
  revista siguen como estaban; hay que regenerarlos si se aprueban los
  cambios.
