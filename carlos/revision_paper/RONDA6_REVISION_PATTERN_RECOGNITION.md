# Ronda 6: revisión simulada para Pattern Recognition

Fecha: 2026-11-28 · Para: Carlos y Joaquín, antes de la reunión del 30-11.

- **Qué se revisó:** `main_en.tex`, la versión de envío, comparada con
  `main.tex`. Se partió del commit `21c025f`, con el apéndice de análisis por
  clase.
- **Cómo:** con la skill `academic-paper-reviewer` en modo *full*. Los cinco
  revisores (editor, metodología, dominio, perspectiva y abogado del diablo) y
  la síntesis editorial se corrieron en línea, en una sola sesión.
- **Limitaciones de esta revisión:**
  - Carlos no estaba, así que el panel no se confirmó y se usó la
    configuración por defecto.
  - Los cinco revisores son el mismo modelo, de modo que sus errores pueden
    estar correlacionados.
  - Es una revisión simulada; no reemplaza la del profesor.

## Actualización 28-11 (tarde): M1, M2 y M4 resueltos con los datos del repo

Lo revisé sin correr nada y sin depender de Joaquín.

- **M4, umbral.** La diferencia es real y está bien descrita en el paper: el
  panel escala con `margin < threshold` (`src/frozen_ensemble_route.py:27`) y
  E1 con `<=` (`scripts/run_top4_fixed_e1_e2.py:74` y `:170`). Con umbrales
  continuos no cambia resultados. **No requiere cambios.**
- **M1, Individual frente a k = 1.** Hay tres causas:
  1. Individual elige entre **22** bloques, incluido RGB N-gramas + SVD
     (`best_individual` en `ngram22_beitv2/nested_fold_results.csv`). El
     barrido usa 21 bloques. Con ResMLP en Outex, Individual elige justamente
     `rgb_ngram_svd`, y eso explica 94,85 frente a 92,21.
  2. En KTH, Individual viene del archivo con la reserva de agrupación
     interna. Con SVM es el único dataset donde difieren.
  3. **ResMLP no es determinista entre corridas.** Con el mismo bloque y la
     misma partición, dos corridas difieren hasta 0,50 pp en FMD, 0,53 pp en
     DTD y 1,75 pp en Soil (condición 123_2). Además, el ranking interno
     cambia el primer bloque en 8 de las 15 condiciones de Soil.
- **M2, estático frente a online.**
  - **Top-4 con ResMLP en Outex y KTH.** Las dos corridas usan **los mismos
    cuatro bloques**. Las predicciones online coinciden al 100 % con las
    cabezas propias del panel (`prediction_agreement_vs_archive = 1.0`). La
    diferencia con la tabla estática viene de haber entrenado las cabezas
    ResMLP por separado, que es la misma causa 3 de M1.
  - **Completa-22 con SVM en Outex.** Con las características guardadas, el
    panel reproduce 96,62 %. Al reextraer en línea baja a 95,74 %
    (concordancia del 98,1 %), lo que corresponde a la reserva de las matrices
    históricas de ViT y DeiT.
- **Cambios en el paper** (ES y EN):
  - la definición de Individual (los 22 bloques, en una corrida aparte);
  - un párrafo de limitaciones con las tres explicaciones y la advertencia de
    que las diferencias de pocas décimas entre modelos ResMLP entrenados por
    separado deben leerse con cuidado.

  Con eso **M3 queda declarado como limitación**. Correr semillas de ResMLP
  sigue siendo opcional.
- **D1, la cita de Soil. Resuelto (28-11, noche).** Los metadatos Croissant
  del dataset en Kaggle (JSON público) confirman: versión 1, publicada el
  12-06-2025, licencia CC BY-NC-SA 4.0. Piden citar a Sheth et al., *Eng. Appl.
  Artif. Intell.* 158 (2025) 111425, doi:10.1016/j.engappai.2025.111425. Se
  agregó `sheth2025soil` junto a `ai4alab2025soil` en las dos versiones, con la
  aclaración de que se excluyen las imágenes generadas con CycleGAN. Para que
  la versión en inglés siga en 34 páginas, se resumió la frase de trazabilidad
  del apéndice en Disponibilidad de datos (ahora remite a los archivos
  `e1_*.csv`).

## 1. Decisión simulada: revisión mayor

**El paper es sólido en trazabilidad, honestidad estadística y claridad.** El
riesgo editorial está en otra parte:
- el ahorro principal (−75 %) es **proyectado**;
- la única latencia medida es de **otra política**, que además pierde
  accuracy en KTH-TIPS2-b;
- hay **diferencias sin explicar** entre tablas y figuras con ResMLP.

Ninguno de esos puntos invalida los resultados, pero un revisor de Pattern
Recognition los va a pedir.

**Fortalezas que reconocería un revisor:**
- **Comparación pareada clara.** La tabla de cambios de acierto separa
  correcciones, aciertos perdidos y aciertos conservados.
- **Control aleatorio bien hecho**, con la misma cantidad de escaladas.
- **Decisiones post hoc declaradas:** k = 4, el margen de no inferioridad y
  la prioridad de la accuracy.
- **Reproducibilidad muy por encima de lo habitual:** script de verificación,
  hashes y un commit archivado.
- **Comparación bibliográfica prudente,** con el protocolo de cada artículo.

| Dimensión | Puntaje (0–100) | Motivo |
|---|---:|---|
| Rigor metodológico | 68 | Bien declarado, pero tiene k post hoc, seis unidades y ResMLP con una sola corrida |
| Originalidad | 55 | Las cascadas por confianza y la adquisición de rasgos ya existen; el aporte es la evaluación pareada |
| Claridad | 82 | Prosa precisa y tablas autoexplicativas |
| Reproducibilidad | 88 | Verificación automática y datos archivados |
| Relevancia | 58 | Depende de que el ahorro se mida |

## 2. Hallazgos por revisor

Estados posibles:
- **Aplicado:** ya está corregido en ambas versiones.
- **Joaquín:** necesita sus datos o una explicación.
- **Decidir:** se resuelve en la reunión.

### Editor (encaje y contribución)

| # | Severidad | Hallazgo | Propuesta | Estado |
|---|---|---|---|---|
| E1 | Mayor | El aporte práctico depende de un ahorro proyectado. El panel mide el margen con ensamble, no la cascada Top-4 de E1. | (a) Medir E1 en línea (pendiente 1). (b) Si no, presentar el aporte en la introducción y la conclusión como un **método de evaluación pareada** de cuándo adquirir bloques, no como un sistema más rápido. El texto ya va en esa línea; se puede reforzar. | Decidir |
| E2 | Menor | La carta no mencionaba las métricas nuevas. | Se agregaron la DE entre condiciones, kappa, las matrices de confusión y los ejemplos. | Aplicado |

### Revisor 1: metodología y estadística

**M1 (mayor). Individual no coincide con el primer punto del barrido (k = 1).**

| Cabeza | Dónde difiere | Individual | k = 1 |
|---|---|---:|---:|
| SVM | Solo KTH | 94,15 % | 93,60 % |
| ResMLP | Outex (la mayor) | 94,85 % | 92,21 % |
| ResMLP | KTH | 90,99 % | 93,24 % |

- Con SVM coinciden en cinco datasets.
- Con ResMLP difieren en los seis.

Un lector lo nota: la Tabla 2 dice que, con ResMLP en Outex, Individual le
gana a Top-4. En cambio, la figura de curvas por dataset muestra k = 1 1,5
puntos por debajo de Top-4.
- **Propuesta:** explicar la causa en una frase (¿otro ranking, otra corrida,
  el archivo de KTH con reserva?).
- **Estado:** Joaquín.
- **Fuentes:** `static_accuracy_*.csv` y `per_dataset_curves.csv` de
  `thesis_accuracy_primary_20261115_v3/`.

**M2 (mayor). Top-4 y Completa-22 cambian entre la tabla estática y el panel
online.**

| Dónde | Tabla estática | Panel online |
|---|---:|---:|
| Top-4 ResMLP, Outex | 93,68 | 92,94 |
| Top-4 ResMLP, KTH | 95,96 | 95,58 |
| Completa-22 SVM, Outex | 96,62 | 95,74 |

El texto solo explica Soil con SVM (ViT-B/16).
- **Propuesta:** una frase de conciliación. Las causas candidatas son las
  matrices históricas de ViT y DeiT en Outex y el reentrenamiento de ResMLP.
- **Estado:** Joaquín.

**M3 (mayor). ResMLP se entrenó una sola vez por condición, y la parada
temprana mira la pérdida de *entrenamiento*.** M1 sugiere que la variación
entre corridas puede ser del orden de las diferencias informadas, como el
+0,32 pp de Top-4 frente a Completa-22 con ResMLP.
- **Propuesta:** informar semillas (pendiente 11) o declararlo como
  limitación.
- **Estado:** Decidir.

**M4 (menor). Reglas distintas en el umbral.** La regla del panel escala con
m < τ y la de E1 con m ≤ τ.
- **Propuesta:** confirmar si es una diferencia real de implementación o un
  error de tipeo.
- **Estado:** Joaquín.

**M5 (menor). El p95 se citaba con la Tabla del panel, que no lo muestra.**
- **Propuesta:** aclarar que se calcula sobre las llamadas reunidas y no
  figura en la tabla.
- **Estado:** Aplicado.

**M6 (menor). E1 usa solo la semilla 42 en FMD y Soil.**
- **Propuesta:** pendiente 11, o dejarlo declarado.
- **Estado:** Decidir.

**Bien resuelto:**
- la elección post hoc de k, el margen de no inferioridad y las seis unidades
  están declarados;
- la tabla de reglas de k da una alternativa interna;
- el diagnóstico E2 aclara que usa el conteo de test.

### Revisor 2: dominio (texturas)

**D1 (mayor). El dataset Soil no tenía cita.**
- **Arreglo:** se agregó `ai4alab2025soil` (Kaggle, AI4A Lab,
  *Comprehensive Soil Classification Datasets*, versión 1) en ambas
  versiones.
- **Confirmado el 28-11 con los metadatos de Kaggle:**
  - año 2025 (versión 1 publicada el 12-06-2025), licencia CC BY-NC-SA 4.0;
  - el artículo que piden citar es Sheth et al., *Eng. Appl. Artif. Intell.*
    158 (2025) 111425. Se agregó como `sheth2025soil`.
- **Estado:** Resuelto.

**D2 (menor). Posicionamiento frente al estado del arte.**

| Dataset | Protocolo | Neshov (BEiTv2) | Nuestro Top-4 SVM |
|---|---|---:|---:|
| DTD | particiones oficiales | 82,0 | 87,03 |
| KTH | cuatro particiones | 96,8 | 95,75 |

Una frase descriptiva ubicaría al lector sin afirmar superioridad.
- **Estado:** Decidir. Joaquín evitó esa comparación a propósito.

**D3 (menor). CUReT en gris, con 61 clases y 92 condiciones, no es la versión
más usada.**
- **Propuesta:** justificarlo en media frase.
- **Estado:** Decidir.

**D4 (menor). Derechos de las imágenes.** La figura de ejemplos muestra fotos
de KTH-TIPS2-b. Joaquín reemplazó la imagen de DTD por un dibujo por este
motivo. KTH-TIPS se distribuye para investigación con cita.
- **Propuesta:** confirmar la licencia antes del envío.
- **Estado:** Decidir.

**D5. Citas.** Las 38 claves (ahora 39) compilan sin avisos. Los DOI de los
trabajos comparados coinciden con el manifiesto de lectura de los 20
artículos. No se encontraron citas huérfanas ni entradas sin usar entre las
citadas.

### Revisor 3: perspectiva (inferencia eficiente y despliegue)

| # | Severidad | Hallazgo | Propuesta | Estado |
|---|---|---|---|---|
| P1 | Menor | La cascada igual necesita los cuatro extractores residentes en memoria: ahorra cómputo, no memoria. | Agregar una frase en la discusión. | Decidir (fácil) |
| P2 | Menor | El costo proyectado no incluye clasificar ni decidir la ruta, y el procesamiento por lotes podría cambiarlo. | Ya está declarado. | — |
| P3 | Menor | Un usuario querría saber cómo elegir q o el presupuesto. | Opcional: una frase práctica en la conclusión. | Decidir |

### Abogado del diablo

**El contraargumento más fuerte.** Las tres afirmaciones del paper son más
débiles de lo que parecen juntas:
- **Top-4 frente a Completa-22.** Top-4 «casi iguala» a Completa-22, pero con
  SVM la no inferioridad *falla* (cota de −1,80 pp) y Outex pierde 3,68 pp.
- **La cascada frente a Top-4 directo.** La cascada empata con Top-4 directo,
  pero es un resultado nulo con seis unidades y un margen de no inferioridad
  elegido después de ver los datos.
- **El ahorro.** El 75 % es una proyección por componente. La política que sí
  se midió es otra y pierde 1,6 pp en KTH-TIPS2-b.

El único contraste significativo es contra elegir al azar, una línea de base
débil. Frente a otras medidas de incertidumbre (puntaje máximo y entropía),
el margen no se distingue (p de Holm de 1,0 y 0,84). Un lector escéptico
concluiría que el paper confirma algo esperable (escalar los casos dudosos
ayuda más que escalar al azar) y deja abierta la pregunta práctica (cuánto se
ahorra de verdad).

**La mejor defensa:**
- el desglose pareado por imagen, que es nuevo;
- la honestidad con la que se declaran los límites;
- convertir la pregunta abierta en un pedido concreto: medir E1 en línea.

| # | Severidad | Hallazgo | Propuesta | Estado |
|---|---|---|---|---|
| DA1 | Mayor | El ahorro central no está medido para la política estudiada. | Igual que E1. | Decidir |
| DA2 | Mayor | El resumen destaca la victoria sobre el sorteo y no dice que el margen no se distingue del puntaje máximo ni de la entropía. | Agregar media frase al resumen. | Decidir |
| DA3 | Menor | El resumen da −0,31 pp frente a Completa-22 con SVM sin decir que la no inferioridad falla con SVM. | Agregar la salvedad. | Decidir |
| DA4 | Menor | El highlight del 88,6 % usa conteos reunidos; DTD aporta el 59 % de las llamadas. | Aclarar «en llamadas reunidas» (ya está) o usar la media por dataset. | — |

**Adjudicación:**
- **Ningún hallazgo se calificó como crítico.** Las afirmaciones del resumen y
  de la conclusión ya dicen «proyectado» y declaran los límites, así que no
  hay una afirmación falsa que bloquee el envío.
- **DA1 y DA2 son el principal riesgo editorial.**

## 3. Cambios aplicados en esta ronda (28-11)

En `main.tex` y en `main_en.tex`, salvo que se indique otra cosa.

1. **Apéndice «Análisis por clase y dispersión entre condiciones»:**
   - E1 con media ± DE y kappa;
   - las matrices de confusión de FMD y KTH-TIPS2-b;
   - los ejemplos de algodón y lino.

   Con eso, la versión en inglés pasa de 32 a 34 páginas.
2. **En inglés:** la definición de la cascada restringida a ResNet-50.
3. **Cita de Soil:** `references.bib`, la sección de Protocolo y una entrada
   nueva.
4. **Aclaración del p95** del panel online.
5. **Signos menos** en las tablas de E5 y de rangos por condición.
6. **Carta de presentación:** medidas de validación nuevas.

Los dos manuscritos compilan sin errores, sin referencias rotas y sin avisos
de BibTeX: 21 páginas en español y 34 en inglés.

## 4. Verificaciones hechas (todas coinciden)

- **Tabla de cambios de acierto.** Totales por columna: 6.963, 1.327, 1.176,
  472 y 168. Las ganancias netas, 704 y 17, coinciden con la identidad
  Δ_primera / Δ_directa.
- **Tabla de la cascada.** Las medias de 94,44 y 94,46 coinciden.
  - Wilcoxon bilateral: p = 0,5625 (18 de 64 subconjuntos).
  - IC del 95 %: [−0,17; +0,19].
  - Cota de no inferioridad: −0,13.
- **Friedman exacto.**
  - Con los seis datasets: p = 0,0521 (SVM) y 0,4297 (ResMLP).
  - Sin KTH: p = 0,1242 y 0,5216.
- **Sensibilidad que saca un dataset por vez:** −0,019 sin Soil y +0,075 sin
  Outex.
- **Matrices de confusión.** La fila de algodón da 283/432 = 0,655 de recall,
  100 imágenes a lino (23 %) y 28 a pana (6 %). El recall de FMD es al menos
  0,96 en cada clase.
- **Archivos.** Los archivos que citan los apéndices nuevos existen en el
  commit archivado `97e4a8a`.
- **Highlights:** cuatro, de hasta 84 caracteres.
- **Resumen en inglés:** 177 palabras.

## 5. Para la reunión: decisiones en orden de impacto

1. **E1 en línea (E1 y DA1).** ¿Se mide antes de enviar o queda como trabajo
   futuro, reforzando el encuadre de «evaluación pareada»?
2. **Diferencias con ResMLP (M1, M2 y M3).** Resuelto el 28-11 y explicado en
   las limitaciones. Falta decidir si se corren semillas de ResMLP; es
   opcional.
3. **Resumen (DA2 y DA3).** ¿Agregamos que el margen no se distingue del
   puntaje máximo ni de la entropía, y que la no inferioridad frente a
   Completa-22 falla con SVM?
4. **¿Queda el apéndice de análisis por clase?** Pesa 2 páginas sobre un
   límite de 35.
5. **Cosas menores:** la frase de posicionamiento (D2), CUReT en gris (D3),
   la licencia de KTH (D4), la frase sobre memoria (P1) y la frase de
   DeepLumina B (ver el guion). La cita de Soil (D1) ya está resuelta.
