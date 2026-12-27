# Concatenación adaptativa Top-k de descriptores y activación por margen en la clasificación de texturas


Tesis de grado de Carlos Ayala y Joaquín Delgado, Facultad Politécnica de la
Universidad Nacional de Asunción. Tutor: Prof. José Vázquez.

## Artículo para revisión y envío

**[Leer el artículo actual de texturas · 12 páginas](carlos/articulo_breve.pdf)** · [Fuente de la edición breve](carlos/articulo_breve.tex)

[Consultar el informe ampliado anterior · 36 páginas](carlos/main_topk_margen.pdf) · [Fuente de la versión ampliada](carlos/main.tex)

El artículo actual se centra en seis conjuntos de texturas. El informe anterior conserva la extensión ocular, las réplicas y la auditoría de extracción para consulta separada. Las fuentes comparten la bibliografía y las figuras. Los cambios de texto en una edición no se propagan automáticamente a la otra.

[Resultados y verificación](docs/topk_adaptativo/README.md) · [Curvas de validación](docs/topk_adaptativo/curvas_medias.csv)

La validación anidada selecciona el tamaño de la concatenación entre 22 descriptores. El margen decide si cada imagen requiere la representación conjunta. La sección 4 distingue los resultados de prueba de los pilotos cronometrados y los controles históricos.

### Compilar y empaquetar la edición breve

    cd carlos
    pdflatex -halt-on-error articulo_breve.tex
    bibtex articulo_breve
    pdflatex -halt-on-error articulo_breve.tex
    pdflatex -halt-on-error articulo_breve.tex
    cd ..
    python3 scripts/package_topk_journal.py --breve articulo_breve.zip

### Compilar y empaquetar la versión ampliada

    cd carlos
    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex
    cp main.pdf main_topk_margen.pdf
    cd ..
    python3 scripts/package_topk_journal.py articulo.zip

## Antecedentes del estudio de texturas

La [tesis](paper/tesis.pdf) conserva su [propia fuente](paper/tesis.tex).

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

El protocolo principal del artículo comprende 27 condiciones de texturas con SVM. Cada pliegue interno vuelve a estimar el orden de los 22 bloques, incluidos los n-gramas RGB con SVD. El menor tamaño que maximiza el macro-F1 interno determina la entrada del clasificador conjunto. El margen se configura en entrenamiento. El estudio compara uso directo, activación por margen y activación aleatoria a igual número de consultas.

La [Tabla 1 y sus datos](docs/topk_adaptativo/estatica_medias.csv) comparan los controles estáticos y el uso directo adaptativo sobre las mismas 27 particiones. Top-g toma los primeros g descriptores, donde g es el tamaño elegido por GFS. Top-k adaptativo determina el tamaño por validación interna. El tamaño fijo de cuatro bloques se eligió con datos de prueba y ya no forma parte del artículo. Los archivos de verificación lo conservan como registro.

Con el mismo peso por conjunto, Completa-22 alcanzó el 94,83 % de exactitud y Top-k directo el 94,86 % con 10,90 bloques de media. La cascada alcanzó el 94,72 % con 3,08 bloques. Las diferencias son descriptivas. La latencia se midió en una sesión con 64 pares por partición.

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
| FMD | 1.000 | 10 | 5 pliegues agrupados, semilla 42 |
| CUReT | 5.612 | 61 | dos mitades complementarias de 46 condiciones |
| Outex_TC_00013 color | 1.360 | 68 | 680 entrenamiento / 680 test oficiales |
| Soil Original | 1.140 | 7 | 5 pliegues agrupados, semilla 42 |
| KTH-TIPS2-b | 4.752 | 11 | cuatro particiones por muestra física |
El barrido histórico de 47 condiciones de texturas añade las semillas 123 y 2026 en FMD y Soil.

### Artículo médico independiente

[Leer el PDF de 12 páginas](paper/medicina/main.pdf) · [Fuente LaTeX](paper/medicina/main.tex) · [Datos y verificación](paper/medicina/README.md)

Este borrador en formato Springer LNCS compara el mejor descriptor individual elegido por validación interna con la concatenación de los 22 descriptores. Incluye tres colecciones de fondo de ojo, dos clasificadores y 62 condiciones. La separación por paciente solo se verificó en DeepDRiD.

### Colecciones de la extensión ocular

| Colección | Muestras | Clases | Protocolo externo |
|---|---:|---:|---|
| Glaucoma | 1.536 | 3 | 3 semillas × 5 pliegues por clasificador |
| Toxoplasmosis ocular | 411 | 4 | 3 semillas × 5 pliegues por clasificador |
| DeepDRiD | 2.000 | 2 | prueba C de 400 imágenes de 100 pacientes |

Las 62 condiciones oculares usan SVM y ResMLP. Solo DeepDRiD tiene separación verificada por paciente.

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

La matriz histórica contiene 94 condiciones externas (47 por clasificador) y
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

El artículo analiza 27 particiones de texturas y 1.728 pares cronometrados. El archivo de verificación conserva las 89 condiciones del estudio ampliado, incluidas las 62 de la extensión separada. La campaña se cerró sin un control RGB adicional ni nuevas sesiones de latencia. Se conservan las discrepancias de fidelidad y no se estima la variación entre sesiones. El material publicado permite verificar los agregados. El depósito inmutable sigue pendiente.

El panel histórico de 94 condiciones y la evaluación de E1/E2 en 27 particiones conservan sus propios protocolos y limitaciones. La revisión del manuscrito no constituye aprobación universitaria.
