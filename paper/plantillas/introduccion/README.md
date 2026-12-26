# Resumen e introducción de artículos experimentales

Versión 2.1 · Criterio del proyecto a partir de la reunión del 18 de diciembre de 2026

El feedback del profesor guía la redacción. El [ejemplo de Entropy](https://doi.org/10.3390/e21030244) integra antecedentes, inconvenientes y métricas antes de presentar su propuesta. Adoptamos esa secuencia y adaptamos los encabezados a nuestra investigación. La guía editorial de la sede rige el formato.

## Resumen

1. Primera oración. Identificar el problema de evaluación. Explicar qué puede ocultar la métrica o qué comparación resulta ambigua.
2. Segunda oración. Dar una motivación independiente. Explicar qué decisión depende de resolver ese problema.
3. Tercera oración. Formular la propuesta con el mismo método y comparador que el título.
4. Resultados. Nombrar las bases y los clasificadores. Comparar con el descriptor individual y con otra forma de concatenar cuando haya resultados comparables. Identificar diferencias en puntos porcentuales, empates y excepciones. Distinguir resultados de prueba de puntuaciones de validación. Si una referencia usa datos, clases o particiones diferentes, discutirla cualitativamente y señalar la comparación pendiente.
5. Última oración. Responder a la pregunta con el alcance real de la evidencia.

## Introducción con antecedentes integrados

Seguir el orden siguiente en prosa continua. No crear una sección independiente de trabajos relacionados.

1. Contexto. Precisar tarea, unidad de análisis y señales pertinentes.
2. Problema. Explicar por qué la decisión es difícil y cómo afecta la referencia elegida.
3. Métodos existentes. Para cada antecedente cercano, explicar qué hizo, en qué datos y qué parte de nuestra pregunta deja abierta. No convertir diferencias de propósito en defectos.
4. Métricas. Explicar con un ejemplo qué mide cada una, qué puede ocultar y por qué se necesitan ambas.
5. Objetivo y propuesta. Si el título plantea una pregunta, expresar el objetivo de forma declarativa en la introducción. Concretar qué comparación aporta el estudio respecto de los trabajos citados. Evitar reclamar prioridad sin una búsqueda exhaustiva. Separar la comparación principal de los controles secundarios.
6. Contribuciones. Enumerar solo aportes que se puedan localizar en los resultados, siguiendo su orden.
7. Organización. Terminar con un párrafo que remita a las secciones reales mediante etiquetas automáticas.

## Comprobación en el artículo médico

| Aporte | Evidencia | Alcance |
|---|---|---|
| Rendimiento y frecuencia de selección de 22 descriptores | Sección 3.1 y Tabla 3 | Validación interna |
| Individual, GFS y Completa-22 | Sección 3.2 y Tabla 4 | Prueba pareada. GFS es una referencia secundaria descriptiva |
| Dimensión y proyección inicial | Sección 3.3 y Tabla 5 | Tamaño de entrada y pesos, sin inferir latencia |

La Sección 4 trata las limitaciones y la repetición de ajustes. La Sección 5 responde a la pregunta e identifica trabajo futuro. GFS evalúa adiciones a un subconjunto. Top-k utiliza un orden individual y se reserva para otro estudio. Mantener la distinción entre clasificación de imágenes y evaluación en pacientes nuevos.

## Qué observamos en publicaciones cercanas

Muestra dirigida de seis introducciones completas. Elegimos cinco estudios de fondo de ojo por la tarea y uno de texturas por su relación con la concatenación y la dimensión. Para cada artículo examinamos desde el encabezado de introducción hasta la siguiente sección principal. Es una comparación de recursos de escritura, no una revisión sistemática ni una evaluación de la calidad clínica.

| Artículo y fuente | Cómo conduce al lector hasta el objetivo | Cierre observado |
|---|---|---|
| [Glaucoma y fotografías de fondo de ojo, PLOS ONE, 2018](https://doi.org/10.1371/journal.pone.0207982) | Pasa de los antecedentes a la modalidad de imagen y a los métodos que se comparan. | Secuencia de comparadores en prosa. |
| [Clasificación ocular con rasgos híbridos, Diagnostics, 2023](https://doi.org/10.3390/diagnostics13101706) | Parte de la tarea y motiva la combinación de características clásicas y profundas. | Cuatro aportes en viñetas. |
| [Fusión de características en retinopatía, Diagnostics, 2023](https://doi.org/10.3390/diagnostics13172783) | Desarrolla el problema de graduación y presenta los métodos híbridos. | Tres aportes y recorrido por las secciones 2 a 6. |
| [Selección híbrida para degeneración macular, Scientific Reports, 2025](https://doi.org/10.1038/s41598-025-16586-1) | Conecta las limitaciones de las representaciones con la arquitectura propuesta. | Cuatro puntos numerados que resumen el trabajo. |
| [Preprocesamiento y fusión en retinopatía, Scientific Reports, 2025](https://doi.org/10.1038/s41598-025-31339-w) | Separa los efectos del preprocesamiento y de la combinación de rasgos. | Objetivos y dos preguntas de investigación explícitas. |
| [AsTexNet, Applied Sciences, 2026](https://doi.org/10.3390/app16125743) | Vincula la redundancia y la dimensión con una propuesta de representación compacta. | Aportes en viñetas, distinción frente a alternativas y organización. |

La comparación de seis artículos aporta ejemplos de estilo. Para este proyecto prevalece la estructura integrada indicada por el profesor. Antes de entregar, comprobar que el título, la tercera oración, la tabla principal y la conclusión describen la misma comparación, y que el recorrido final de la introducción coincide con los encabezados del PDF.
