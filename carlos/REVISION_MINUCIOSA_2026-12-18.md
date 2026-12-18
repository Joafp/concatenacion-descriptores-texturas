# Revisión minuciosa del artículo de revista (versión de Joaquín del 18-12-2026)

**Manuscrito:** `carlos/main.tex`, commit `f9bdedd`, 28 páginas
**Título:** *Concatenación Top-k de descriptores para clasificar texturas: uso directo y activación por margen*
**Revista objetivo:** Pattern Recognition (Elsevier)
**Cómo se hizo:** leí el manuscrito completo, recalculé a mano las medias y los totales de las tablas, y crucé la composición de los cuartetos (`carlos/retirada/condiciones.csv`) y el código de extracción (`src/01_extract_features.py`). La revisión combina cinco miradas: editor, metodología, dominio, perspectiva aplicada y abogado del diablo. No modifiqué el manuscrito.

---

## Decisión simulada: **Revisión mayor**

El trabajo es serio, transparente y está muy verificado. Ningún revisor encontraría números inventados. Lo que lo frena es otra cosa:

1. Tal como está, **no se puede enviar a Pattern Recognition**: está en español, sin *highlights* y sin la declaración de uso de IA.
2. **El aporte está mal delimitado.** La compuerta por margen es una técnica conocida, y el resumen omite la mitad de lo que prometen el título y la introducción.
3. **Faltan la línea base y la curva costo-exactitud** que un revisor pediría primero.
4. **El diseño estadístico (n = 6) no puede alcanzar significación** y el texto no lo dice explícitamente.
5. **Dos hechos de los datos no aparecen en el paper** y un revisor atento los encontraría:
   - los cuartetos son casi siempre variantes de DINOv2 y nunca incluyen descriptores clásicos;
   - el *pooler* de ViT-B/16 no está preentrenado.

---

## Fortalezas reales (para defenderlas en la respuesta a revisores)

- **El diseño pareado es elegante.** La cascada y la ruta directa comparten el clasificador final, así que solo pueden discrepar en las salidas tempranas. Eso permite contar exactamente cuántos aciertos gana y pierde cada una (Tabla de cambios de acierto, 1.176 correcciones y 472 pérdidas).
- **La latencia está medida de extremo a extremo** sobre las mismas imágenes en ambas rutas, no solo proyectada. Además, la medición (73,29 %) concuerda con la proyección (75,0 %).
- **La honestidad sobre las decisiones tomadas con datos de prueba es poco común:** la elección de k = 4, la tolerancia de 1 pp y el umbral de 100 ms. Esto protege mucho frente a un revisor metodológico.
- **La trazabilidad es excepcional:** las 6.607.576 puntuaciones reproducidas, los controles de normalización y la reproducción de RGB Pixel N-grams en Outex.
- **El análisis de errores de KTH es bueno.** El algodón de la muestra b explica 81 de los 100 errores algodón→lino, y es un hallazgo publicable en sí.

---

## Problemas MAYORES (ordenados por prioridad)

### M1. Requisitos de envío que hoy bloquean (CRÍTICO para enviar)

| Qué falta | Dónde | Propuesta |
|---|---|---|
| **El idioma.** Pattern Recognition solo publica en inglés. Joaquín movió `main_en.tex` a `carlos/historico/`, así que la versión en inglés quedó **desactualizada** respecto de esta. | Todo el manuscrito | Traducir el `main.tex` actual cuando se congele el contenido, no antes. |
| **Los *highlights*.** Elsevier pide de 3 a 5 viñetas de 85 caracteres como máximo cada una. | No existen | Redactarlos al final; propuesta en el Anexo A. |
| **La declaración de IA generativa.** Elsevier exige la *Declaration of generative AI and AI-assisted technologies in the writing process*. El paper de conferencia la tiene; este no. | Sección «Declaraciones» (línea 1225) | Agregar el párrafo estándar de Elsevier. |
| **La declaración de conflicto de intereses** en el formato de Elsevier. | Línea 1227 | Ya está en el texto; falta presentarla con el formato de Elsevier. |

### M2. El aporte está mal delimitado y el resumen no coincide con el título

- **El problema del resumen.** El título y la introducción (líneas 151–153) plantean dos decisiones: *qué* combinar (Top-k frente a GFS) y *cuándo* calcular (la cascada). El resumen (línea 134) solo habla de la cascada. No menciona Top-k frente a GFS, ni la concatenación completa, ni que la evidencia sobre la selección es «menos concluyente».
- **Lo que diría el editor.** «Un *gating* por margen entre las dos mayores puntuaciones es *margin sampling* o una cascada IDK estándar. ¿Cuál es la novedad?» El texto cita bien a `wang2018idk`, pero nunca dice qué aporta este trabajo que no esté ya en esa literatura.
- **Propuesta:**
  - Cerrar la introducción con una lista de **2 o 3 aportes concretos y verificables**. Por ejemplo:
    1. una evaluación pareada en la que ambas rutas comparten clasificador, de modo que la diferencia de exactitud se descompone exactamente en correcciones y pérdidas;
    2. una latencia medida de extremo a extremo en 27 condiciones y 6 conjuntos;
    3. la evidencia de que el ranking individual de descriptores congelados no supera a GFS una vez corregido el protocolo de KTH.
  - Agregar al resumen una oración sobre la selección (Top-k frente a GFS) o, si no, sacar «Top-k» del foco del título.

### M3. Faltan la línea base de costo y la curva costo-exactitud

- **No está medido el tiempo de la primera etapa sola.** Ese modelo acierta el 92,34 % (línea 424) y es el punto de referencia natural, pero solo se cronometran la ruta directa y la cascada.
- **El único cuantil elegido queda en el borde de la grilla.** La validación eligió **q = 0,25 en las 27 de 27 condiciones** (línea 374), que es el valor más bajo de la grilla {0,25; 0,50; 0,75}. Cuando el óptimo cae siempre en el borde, el revisor sospecha que la grilla es demasiado gruesa: con q = 0,10 la cascada podría ahorrar más con igual exactitud. Además, la variante con ensamble usa otra grilla, {0,10; 0,25; 0,50} (línea 895), y la diferencia no se justifica.
- **Propuesta, sin experimentos nuevos.** Con las puntuaciones almacenadas de E1 se puede calcular, para q de 0,05 a 0,95, la exactitud y el **costo proyectado**. Con eso se arma una **figura de frontera costo-exactitud** con cinco puntos marcados: la primera etapa sola, la cascada elegida, Top-4 directo, Individual y Completa-22. Es la figura que más convence en un paper de cascadas. La latencia medida puede quedar solo en el punto elegido.

### M4. Con 6 conjuntos, la estadística no puede dar significación, y el texto no lo dice

- **El límite matemático.** Con n = 6 pares, el menor valor p bilateral exacto de Wilcoxon es 2/64 = 0,03125. Con Holm sobre 4 contrastes, **el menor p ajustado posible es 0,125**. Es decir, el p = 0,125 del resumen es **el mejor resultado que el diseño puede producir**, no un resultado «casi significativo».
- **Por qué importa decirlo.** Así como está, un lector entiende «no hay evidencia». En realidad el margen ganó al azar en **las 27 de 27 condiciones** y en los 6 de 6 conjuntos.
- **Propuesta:**
  - Decirlo en una oración, en Métodos y en el resumen. Por ejemplo: «con seis conjuntos, el menor valor p ajustado alcanzable es 0,125».
  - Agregar un contraste natural para este diseño: **la prueba de aleatorización por condición**. El control aleatorio *es* una permutación, así que ya existe su distribución nula exacta (hipergeométrica). Basta con informar en cuántas condiciones el margen supera a los 100 sorteos, y con qué p empírico. Hay que aclarar que las particiones comparten imágenes, así que las condiciones no son independientes.

### M5. Hay decisiones tomadas con datos de prueba; hay que decir cuáles conclusiones afectan

- **Lo que se eligió mirando prueba:** k = 4, la tolerancia de 1 pp, la referencia de 100 ms y la elección de Outex para el reajuste.
- **El dato clave ya está en el paper, pero escondido** en la línea 338: al elegir k por validación interna, el macro-F1 baja de 0,9178 a **0,9130 (−0,48 pp)**. Ese efecto es **mayor que casi todas las diferencias que se discuten**. Por ejemplo, Top-4 frente a Completa-22 es −0,31 pp, y la cascada frente a la ruta directa, −0,002 pp.
- **Matiz que conviene escribir, porque juega a favor:**
  - Las comparaciones **cascada frente a directo** y **margen frente a azar** no dependen de esa elección, porque ambas rutas usan el mismo k.
  - Lo que sí queda afectado es **Top-4 frente a Individual y frente a Completa-22**.
- **Propuesta:** un párrafo de limitaciones que separe explícitamente las conclusiones robustas (la cascada) de las condicionadas (el tamaño 4).

### M6. Los cuartetos no son lo que la introducción hace esperar (hallazgo de los datos)

Crucé `carlos/retirada/condiciones.csv` con las 27 condiciones de E1:

| Descriptor | En cuántos de los 27 cuartetos aparece |
|---|---|
| DINOv2-B | 22 |
| DINOv2-L | 22 |
| EVA-02 B | 21 |
| SigLIP-B | 21 |
| BEiTv2-B | 10 |
| DINOv2-S | 4 |
| ConvNeXt V2-T | 3 |
| ViT-B/16 | 3 |
| Swin-T | 2 |
| **Cualquier descriptor clásico** (LBP, Gabor, GLCM, HOG, n-gramas) | **0** |

**Qué se ve en la tabla:**

- **Hay mucha redundancia.** En 22 de los 27 cuartetos aparecen juntos DINOv2-B y DINOv2-L. En 4 cuartetos hay **tres variantes de DINOv2**: CUReT en ambos pliegues, Outex y el pliegue 3 de KTH. El cuarteto de Outex es DINOv2-L, BEiTv2-B, DINOv2-S y DINOv2-B.
- **La introducción motiva con algo que nunca se usa.** Empieza con LBP y Gabor (línea 147), pero **ningún descriptor clásico entra jamás en el Top-4**.
- **El lector nunca sabe qué es el Top-4.** El texto no lo dice en ninguna parte.

**Propuestas:**

1. Agregar al texto principal una **tabla corta con la composición típica del cuarteto**, por conjunto.
2. Convertir la redundancia en un **resultado**: el ranking individual elige variantes de la misma familia, lo cual explica por qué GFS empata y por qué anular un bloque cuesta poco. Esto conecta con `kohavi1997wrappers` y con el CKA que ya usan en el ensamble por diversidad.
3. Reformular la motivación: los clásicos son candidatos que **nunca se seleccionan**, y eso también es un hallazgo.
4. Agregar los **tiempos de extracción por descriptor**, los $C_j$ de la Ecuación 3. Sin ellos no se entiende por qué Soil ahorra menos ni por qué la primera etapa es SigLIP.

### M7. El *pooler* de ViT-B/16 no está preentrenado (problema de reproducibilidad)

- **Qué hace el código.** `src/01_extract_features.py:345` carga `AutoModel.from_pretrained("google/vit-base-patch16-224")` y, en la línea 360, usa `pooler_output`.
- **Por qué eso es un problema.** Ese checkpoint es de clasificación y **no trae pesos del pooler**. Transformers inicializa al azar esa capa densa más tanh cada vez que se carga el modelo. Por eso hubo que buscar la semilla en Soil (Apéndice J, líneas 988–990).
- **Lo que dice el paper y lo que falta.** La Tabla de extractores aprendidos dice «pooler/CLS», como si fuera una salida preentrenada. El paper solo menciona el problema en Soil, pero **afecta a ViT-B/16 en todos los conjuntos**. ViT-B/16 entra en 3 cuartetos: el pliegue 0 de CUReT y los pliegues 1 y 4 de Soil.
- **A verificar:** si DeiT-S (`facebook/deit-small-patch16-224`) tiene el mismo problema, porque también figura como «pooler/CLS». SigLIP y MAE probablemente no, pero conviene confirmarlo.
- **Propuesta, sin experimentos nuevos:**
  - En la tabla, describir la salida como «CLS seguido de una proyección densa con inicialización aleatoria y tanh (pooler no preentrenado)».
  - Agregar una oración en limitaciones.

  Un revisor que conozca Hugging Face lo detecta en segundos al ver «pooler».

### M8. El texto principal está sobrecargado de auditoría

- **Ejemplos del problema:**
  - en el cuerpo del artículo aparecen detalles como «pliegue 3, fila 4365, la clase pasó de 36 a 8» (línea 956), el coseno de 0,999, las versiones de Transformers y las «2^32 semillas»;
  - la Sección 5.6, «Reproducción de las puntuaciones por lotes», está dentro de los Resultados;
  - hay 14 apéndices.
- **Por qué importa.** Para Pattern Recognition, ese material va en un **suplemento**, porque diluye la historia.
- **Falsa precisión.** Cifras como «94,4449 %» y «−0,0023 pp» con cuatro decimales sugieren una precisión que la medición no tiene. Conviene escribir, por ejemplo, «−0,002 pp (diferencia neta de 0 aciertos con igual peso por imagen: 167 correcciones y 152 pérdidas)».
- **Propuesta:**
  - Que el artículo cuente: problema → método → selección → cascada (exactitud, tiempo, cambios) → errores → limitaciones.
  - Mover a un *Supplementary Material* los apéndices de mediciones iniciales, reproducción, controles de normalización, adaptaciones locales, retirada de bloques y ensamble.

### M9. Se selecciona con una métrica y se informa con otra

- **El problema.** La selección usa macro-F1 (línea 258) y la métrica principal informada es la exactitud.
- **Dónde importa más.** En Soil, con clases desbalanceadas, la exactitud es 92,98 % y el macro-F1, 89,06 %. Un revisor preguntará por qué se optimiza una métrica y se informa otra.
- **Propuesta:** justificarlo en una oración, o hacer del macro-F1 la métrica principal. Los datos ya están en las tablas.
- **Detalle relacionado.** ResMLP restaura su mejor estado según la **pérdida de entrenamiento** (línea 256), no según una de validación, así que en la práctica no hay parada temprana. Hay que justificarlo o declararlo.

### M10. Hasta dónde vale la medición de tiempo

- **Las condiciones de medición:** lote de 1, una RTX 4060, dos hilos de CPU y los cuatro modelos **cargados en memoria**.
- **Lo que hay que agregar en limitaciones o discusión:**
  - **La cascada no ahorra memoria:** necesita los cuatro extractores residentes.
  - **Con inferencia por lotes**, la segunda etapa procesa subconjuntos de tamaño variable, y el ahorro de rendimiento puede ser distinto. El propio piloto de KTH (línea 998) muestra que con lotes la cascada fue más lenta en 2 de 4 subconjuntos.
  - **El escenario donde el resultado aplica** es la clasificación en línea, imagen por imagen.

---

## El abogado del diablo: el contraargumento más fuerte

> «El ahorro del 73 % es casi aritmético: si el 79 % de las imágenes sale con un solo extractor de cuatro, la cuenta da cerca de 75 %, y eso es exactamente lo que proyectaron. La pregunta científica real no es si ahorra tiempo, sino si mantiene la exactitud. Eso se cumple **porque la primera etapa ya es muy buena**: SigLIP solo acierta el 92,3 %, y en los márgenes altos casi no se equivoca. El trabajo no muestra que una cascada sea mejor que simplemente usar **el mejor modelo individual** (92,81 % en la evaluación estática), que es mucho más barato y no está cronometrado. Además, que el margen le gane al azar es casi tautológico: cualquier medida de incertidumbre le gana al azar. La comparación informativa es frente al puntaje máximo y la entropía (E2), y ahí el margen **no** es significativamente mejor (p ajustado de 1,0 y 0,84). Por lo tanto, el resultado es sobre la compuerta por incertidumbre en general, no sobre el margen en particular.»

**Cómo responderlo:**

1. Agregar la frontera de M3, con Individual cronometrado o al menos proyectado.
2. Escribir «compuerta por incertidumbre (margen)» en lugar de atribuirle el mérito al margen.
3. Decir explícitamente que E2 se evaluó de forma retrospectiva, ordenando por el lote de prueba, lo cual **favorece** al puntaje máximo y a la entropía. Aun así, el margen no pierde.

---

## Problemas menores

| # | Dónde | Problema | Propuesta |
|---|---|---|---|
| m1 | Tabla `tab:top4`, media de Completa-22 con SVM | Con los valores redondeados, la media da **94,74**; la tabla dice 94,73. | Si se calculó antes de redondear, decirlo en el epígrafe, como ya hacen en otras tablas. |
| m2 | Tabla `tab:e4-datasets`, media «Margen» | Con los valores redondeados da **94,25**; la tabla dice 94,24. | Igual que m1. |
| m3 | Soil: Tabla `tab:rgb-independiente` frente a `tab:e1-macro` | La ruta directa tiene la misma exactitud (92,89) pero distinto macro-F1 (88,90 frente a 88,76). | Explicar que se debe al reajuste de los pliegues 1 y 4. |
| m4 | Línea 535 frente a línea 996 | Hay dos rangos de «retirar un conjunto»: (−0,0227; +0,0561) y (−0,019; +0,075). | Indicar que uno viene de la campaña por imagen y el otro de E1. |
| m5 | `tab:contrastes-margen`, fila «Margen vs. Completa-22», Δ = −0,37 | Con la Tabla `tab:top4` daría −0,27, porque esa tabla usa 47 condiciones. | Aclarar en el epígrafe que aquí se usan las 27 condiciones de la semilla 42. |
| m6 | Línea 374 frente a la Ecuación 3 | La proporción escalada en prueba (21,1 %) es sistemáticamente menor que q (25 %). Probablemente se debe a que el modelo final, entrenado con todo el entrenamiento, da márgenes más grandes. | Agregar esa oración: es una observación valiosa y explica el ahorro extra. |
| m7 | Ecuación 1 | `\mathop{\Vert}` para concatenar es una notación poco habitual. | Usar $[\,\cdot\,;\cdot\,]$ o $\bigoplus$ y definirlo. |
| m8 | Figura 1 | El ejemplo es LBP + ResNet, pero los cuartetos reales son SigLIP, DINOv2 y EVA-02. | Usar un ejemplo real. |
| m9 | «Campaña independiente» (varios lugares) | La palabra «independiente» sugiere datos nuevos. El texto lo aclara (línea 296), pero confunde igual. | Llamarla «campaña de medición por imagen». |
| m10 | Disponibilidad de datos (líneas 1219–1223) | Algunos enlaces apuntan a `tree/main`, que cambia con el tiempo. Hay cuatro *commits* distintos y rutas con la carpeta «carlos». | Fijar todo a un solo *commit* o, mejor, a un DOI de Zenodo. |
| m11 | Tabla `tab:publicados-otro` | HiPerViT es un *preprint* mezclado con resultados publicados. | Está marcado; considerar sacarlo o moverlo a una nota. |
| m12 | Trabajos relacionados (línea 163) | Faltan cascadas de modelos ya entrenados con umbral de confianza. | Ver el Anexo B; verificar antes de citar. |
| m13 | Línea 1197 | Outex se eligió para el reajuste porque Top-k y GFS diferían allí, o sea, en forma *post hoc*. | Ya lo dicen; basta con llamarlo «estudio de caso». |
| m14 | Resumen | «La medición reutilizó las particiones y requirió reajustar dos clasificadores en Soil» es demasiado detalle para un resumen. | Reemplazar por el hallazgo de la selección (ver M2). |
| m15 | Tabla `tab:protocolo` | La fila «Panel con margen y ensamble» introduce una variante que solo vive en el apéndice. | Moverla o anotar que es un control. |

---

## Cifras que verifiqué y cierran

Recalculé con los valores impresos y todas estas cuentas son correctas:

- **Tabla `tab:cascada`:** las seis medias (94,44; 94,46; 21,1; 468,3; 117,1) y el ahorro proyectado de 75,0 %.
- **Tabla `tab:rgb-independiente`:**
  - 31.984 pares;
  - medias de 244,95 y 65,43 ms y ahorro de 73,29 %;
  - ahorros por fila (DTD 71,83; Soil 59,26);
  - macro-F1 de 93,69 y 93,70.
- **Tabla `tab:e1-cambios`:**
  - los cinco totales (6.963; 1.327; 1.176; 472; 168);
  - 88,6 %, 72,9 % y 21,8 %;
  - los saldos de 704 y 17;
  - Outex con +23 y −2.
- **Las 367 discrepancias** se reparten en 167 + 152 + 48, con DTD en +15 (157 − 142).
- **La ganancia de 0,0469 pp** corresponde a 15 de 31.984.
- **Tabla `tab:topk22variable`:**
  - medias de 94,35; 93,90; 94,27 y 94,22;
  - k medio de 4,84 y 4,82;
  - la ventaja de KTH (3,07 → 0,72) y la media de los cuatro pliegues;
  - la ventaja global de 0,45 → 0,06.
- **Tabla `tab:top4`:**
  - 11 de 12 combinaciones;
  - −0,31 y +0,32 pp;
  - Outex con 3,68.
  - Solo la media de Completa-22 con SVM no cierra (ver m1).
- **Holm:** 0,4688 / 1 / 1, y 0,125 con cuatro contrastes.
- **Tabla `tab:panel`:**
  - medias, +3,24, −1,60 y −1,51;
  - nueve de doce para Diversidad y para Tómbola;
  - +85,66 y +73,76 ms.
- **Tabla `tab:anular`:** las cuatro medias y las 108 intervenciones (92 + 9 + 7).
- **Tabla `tab:reajuste`:** concuerda con la fila de Outex de `tab:anular`, con los cambios +2, −6 y +1.
- **Cuartiles de DTD:** 468 errores menos en Q1, coherente con 4.700 observaciones × 9,96 %.
- **Tabla `tab:aproximaciones`:** 655 de 680, 648 de 680, 2.975 de 3.168, 2.980 de 3.168 y 3.134 de 3.168.
- **127 cabezas SVM:** 23 × 4 bases + 4 × 2 bases de KTH + 27 Top-4.
- **Retirar un conjunto:** el rango de ahorro 72,79–74,20 %, recalculado sin Outex y sin Soil.

---

## Hoja de ruta sugerida (por prioridad)

1. **Congelar el contenido.** Resolver M2, M5, M6 y M7 en el texto en español. Son cambios de redacción y una tabla nueva, sin experimentos.
2. **Hacer el análisis desde los datos almacenados** para M3 (frontera q–costo–exactitud) y M4 (aleatorización por condición). Son cálculos sobre lo que ya existe, no extracciones nuevas.
3. **Adelgazar:** mover la auditoría al suplemento (M8) y corregir los menores m1–m15.
4. **Preparar el envío:** traducir al inglés y agregar *highlights*, la declaración de IA y la carta al editor (M1).

---

## Anexo A. Propuesta de *highlights* (borrador, en inglés y de 85 caracteres o menos)

- Margin-gated cascade cuts measured per-image time by 73% across 27 conditions.
- Cascade and direct Top-4 share one classifier, so accuracy changes are exactly paired.
- Uncertainty gating beat random routing in all 27 conditions at equal query budget.
- Individual ranking selects redundant DINOv2 variants; no handcrafted block is chosen.
- Grouping KTH-TIPS2-b by physical sample erases the ranking advantage over GFS.

## Anexo B. Referencias que un revisor podría pedir (verificar antes de citar)

- **X. Wang et al.**, «Wisdom of Committees: An Overlooked Approach to Faster and More Accurate Models», ICLR 2022. Trata cascadas de modelos ya entrenados con umbral de confianza.
- **A. Kag et al.**, «Efficient Edge Inference by Selective Query», ICLR 2023.
- **E. Park et al.**, «Big/little deep neural network for ultra low power inference», CODES+ISSS 2015.
- **T. Scheffer, C. Decomain, S. Wrobel**, «Active hidden Markov models for information extraction», IDA 2001. Es el origen del *margin sampling*, la medida de las dos mayores puntuaciones.

No las verifiqué en Crossref en esta pasada. Si deciden incluirlas, las verifico una por una como hicimos con la bibliografía de la conferencia.
