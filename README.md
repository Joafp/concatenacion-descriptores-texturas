# Concatenación Top-k de descriptores para clasificar texturas: comparación del uso directo y la activación por margen

Tesis de grado de Carlos Ayala y Joaquín Delgado, Facultad Politécnica de la
Universidad Nacional de Asunción. Tutor: Prof. José Vázquez.

## Revisión compartida del 17 de diciembre de 2026

| Documento | Lectura | Fuente |
|---|---|---|
| Artículo de revista en español | [PDF](carlos/main_topk_margen.pdf) | [LaTeX](carlos/main.tex) |
| Artículo de revista en inglés | [PDF](carlos/main_topk_margen_en.pdf) | [LaTeX](carlos/main_en.tex) |
| Tesis | [PDF](paper/tesis.pdf) | [LaTeX](paper/tesis.tex) |
| Artículo de conferencia LNCS, edición separada | [PDF](paper/conferencia/main.pdf) | [LaTeX](paper/conferencia/main.tex) |

Para colaborar, crear una rama desde la última versión de `main`. Compilar desde el directorio de cada fuente con pdfLaTeX para la tesis y el artículo en español, y XeLaTeX para el artículo en inglés. Ejecutar BibTeX tras la primera pasada y repetir dos veces el motor elegido.

La [revisión científica y guía de defensa](docs/revision_20261217/README.md) analiza los errores pareados y la latencia de las consultas más lentas. Al retirar un conjunto por vez, el ahorro medio varió entre 72,79 % y 74,20 %. La diferencia de exactitud cambió de signo.

La [campaña RGB independiente](docs/revision_20261216/campana27/contraste.csv) cubrió 27 condiciones y 31.984 pares. Con igual peso por conjunto, la media bajó de 244,95 a 65,43 ms (73,29 %). La exactitud pasó de 0,944449 a 0,944426. La [auditoría de reanudación](docs/revision_20261216/campana27/auditoria_reanudacion.json) separa Soil reconstruido y CUReT histórico.

La [reproducción de E1 desde RGB por lotes](revision_20261216/replica_rgb/README.md) verificó las 6.607.576 puntuaciones de las 127 cabezas SVM en las 27 condiciones. Coincidieron todas las clases y decisiones de activación. En Soil, la semilla efectiva 4010049491 reprodujo los 1.140 vectores de ViT-B/16. Se conservaron las SVM originales. Esta auditoría amplía la [comprobación desde matrices](revision_20261216/origen_e1/README.md). La latencia física corresponde a la campaña independiente.

Para revisar las citas, consultar la [auditoría bibliográfica](docs/revision_20261216/bibliografia/AUDITORIA.md).

Los primeros [controles de fidelidad desde RGB](revision_20261216/fidelidad_rgb.md) detallan el efecto del tamaño de lote en DTD y los límites de la recuperación de ViT en Soil. Los scripts requieren los artefactos locales. Los protocolos completos y los vectores de control se conservan en el registro local.

La [reconstrucción del entorno de julio](revision_20261216/entorno_julio/README.md) documenta el comando original de Soil, los controles con el token CLS y la comparación de dos entornos para DTD.

## Pregunta de investigación

¿Qué compromiso de calidad y dimensión ofrece concatenar los primeros k
descriptores de un ranking interno, y qué cambia al activar esa misma
concatenación mediante el margen de un clasificador base?

El trabajo trata cada extractor como un bloque completo. Compara, sin consultar
el test durante la selección:

1. el mejor descriptor individual;
2. la concatenación completa de los 22 descriptores;
3. Greedy Forward Selection (GFS);
4. la mejor selección restringida a una familia representacional;
5. la concatenación de los `k` descriptores individualmente más fuertes,
   usando el mismo `k` de GFS.

La métrica principal de reporte es **accuracy**; macro-F1, precisión y recall
macro son complementarias. Los rankings y la selección histórica de ruta
conservan su criterio macro-F1 OOF. La elección de Top-4 y el cambio de métrica
son exploratorios, posteriores a observar resultados del benchmark.

La tesis vigente está en [paper/tesis.pdf](paper/tesis.pdf), con fuente
[paper/tesis.tex](paper/tesis.tex). El cierre E1/E2 contiene 27 condiciones en
seis datasets. La revisión ARS aprobada incorpora variación de diferencias,
sensibilidades, recetas de comparadores y límites del OOF; no ejecuta modelos
nuevos. [Estado y próximos pasos](docs/fsc_tex/APLICACION_ARS_TESIS_2026-11-15.md).

## Inicio rápido (clonar y verificar)

```bash
git clone https://github.com/Joafp/concatenacion-descriptores-texturas.git
cd concatenacion-descriptores-texturas
bash scripts/setup_env.sh          # o: bash scripts/setup_env.sh --cpu
.venv-confirmatory/bin/python -m pytest experiments/ -q
```

Debe reportar **32 passed**. Eso valida el protocolo y el análisis sin
necesidad de datasets ni GPU.

Para reejecutar el protocolo experimental completo (datos + embeddings +
condiciones), seguí [`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md) y
[`docs/DATASETS.md`](docs/DATASETS.md).

## Alcance experimental vigente

| Dataset del análisis principal | Muestras | Clases | Protocolo externo |
|---|---:|---:|---|
| DTD | 5.640 | 47 | 10 splits oficiales |
| FMD | 1.000 | 10 | 3 semillas × 5 folds agrupados |
| CUReT | 5.612 | 61 | dos mitades complementarias de 46 condiciones |
| Outex_TC_00013 color | 1.360 | 68 | 680 entrenamiento / 680 test oficiales |
| Soil Original | 1.140 | 7 | 3 semillas × 5 folds agrupados |
| KTH-TIPS2-b | 4.752 | 11 | cuatro particiones por muestra física |

VisTex Reference-12 se conserva como análisis auxiliar; no entra en los contrastes principales.

## Descriptores

- Clásicos y conteos: LBP, LBP-rot, Gabor, GLCM, HOG y RGB N-gramas + SVD.
- CNN: VGG16, ResNet-50, ResNet-101, DenseNet-121, EfficientNet-B0 y ConvNeXt V2-T.
- Transformers: ViT-B/16, DeiT-S, Swin-T y EVA-02 base.
- Autosupervisados o multimodales: DINOv2 small, base y large, MAE base, SigLIP base y BEiTv2-B.

La concatenación completa suma 20.652 dimensiones. Los backbones permanecen
congelados y cada bloque se normaliza por muestra antes de concatenarse.

## Protocolo histórico de selección (resumen)

- Clasificadores: SVM lineal y ResMLP.
- Selección interna: cuatro folds estratificados y agrupados.
- Evaluación: test externo una sola vez por condición y método.
- GFS: máximo ocho bloques; tolerancia 0,001 durante dos pasos.
- Control: 100 subconjuntos aleatorios del mismo `k`; control top-k.

Ejemplo de una condición:

```bash
.venv-confirmatory/bin/python src/run_confirmatory_nested.py \
  --dataset DTD --classifier svm --seed 42 --fold 0 \
  --official-split 1 --n-jobs 2
```

Outex oficial:

```bash
bash scripts/run_extension_protocol.sh Outex13Official1360
```

Análisis:

```bash
.venv-confirmatory/bin/python src/analyze_confirmatory_results.py \
  --output results/confirmatory
```

## Organización del repositorio

```text
src/                 código experimental (extracción, GFS, análisis, n-gramas)
scripts/             orquestación (setup_env, protocolos, tablas)
experiments/         tests automatizados del protocolo
results/confirmatory/  resúmenes, manifiestos y evidencia principal
results/extensions/  Outex, Soil, VisTex
paper/tesis.tex      fuente canónica de la tesis vigente
paper/articulo/      artículo y materiales históricos
docs/                datasets, reproducibilidad, traza SCI2S
.tools/nonparametric/  CONTROLTEST y MULTIPLETEST (Java)
archive/             nota sobre artefactos locales (no versionados)
```

No se versionan: `data/`, `embeddings*/`, entornos `.venv*`, logs/checkpoints
y respaldos en `archive/local/`. Detalle en `.gitignore`.

## Resultados históricos de macro-F1 (lectura complementaria)

La matriz principal contiene 94 condiciones externas (47 por clasificador) y
470 resultados. Friedman, Iman--Davenport y Quade detectan diferencias globales
entre estrategias con SVM y ResMLP; Friedman alineado no rechaza. Tras Holm,
GFS supera a Individual con ResMLP; ningún par es significativo con SVM.
Completa no supera significativamente a Individual en la comparación bilateral
exacta por dataset. Las cifras, CSV de procedencia y salidas de SCI2S se generan
con `scripts/build_primary22_beitv2_paper.py`; ver
[`docs/REPRODUCIBILITY.md`](docs/REPRODUCIBILITY.md).

## Entorno

- Python **3.12** + `requirements.txt` fijado a las versiones del entorno de desarrollo.
- PyTorch se instala desde el índice CUDA 12.6 (o CPU con `--cpu`).
- Tests no paramétricos: Java 17+ y `.tools/nonparametric/` — ver
  [`docs/PASO_A_PASO_SOFTWARE.md`](docs/PASO_A_PASO_SOFTWARE.md).

## Estado

Panel local 94/94 y cierre E1/E2 27/27 auditados. Las reservas de procedencia,
fidelidad y no convergencia permanecen identificadas; cerrar cobertura no las
elimina. La revisión editorial aplicada no constituye aprobación universitaria.
Latencia online de las nuevas políticas y el control específico Top-4 más
N-gramas siguen pendientes. No repetir paneles cerrados ni fallos científicos
para recuperar un porcentaje. Todavía falta depositar una versión archivada
e inmutable. Los runtimes efectivos se identifican por manifiesto; la sección
de entorno anterior corresponde al protocolo histórico.
