# Concatenación de descriptores en fotografías de fondo de ojo

Borrador en español con la clase Springer LNCS de la plantilla suministrada. El archivo raíz para Overleaf es main.tex. El compilador es pdfLaTeX con BibTeX. El texto conserva la autoría, la afiliación y las declaraciones de financiamiento y conflictos del modelo de referencia, pendientes de confirmación por los autores antes del envío.

## Compilación y control

    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error suplemento_matrices.tex
    pdflatex -halt-on-error suplemento_matrices.tex
    python3 -B datos/verificar.py

## Evidencia

La Tabla 3 usa validacion_interna_por_descriptor.csv, derivada de validacion_condiciones.csv. Los resultados originales por partición se conservan en condiciones.csv. Las tablas 4 y 5 proceden de resumen.csv. Los cocientes usan la dimensión media sin redondeo. La Tabla 6 contrasta el ajuste original con la repetición de glaucoma y toxoplasmosis. Los ajustes de sensibilidad se encuentran en repeticion_condiciones.csv y sensibilidad.csv. Los valores de las métricas en los archivos se expresan en escala 0 a 1. Las diferencias de las tablas se calculan antes del redondeo.

Los datos de origen corresponden a med_metodologia_1_4_20261220_v1, deepdrid_regular_20261222_v1 y la auditoría transversal del 22 de diciembre. Las repeticiones corresponden a controles_repro_20261222_v1. El verificador opera sobre los archivos agregados, sin entrenar clasificadores ni acceder a fotografías o etiquetas de prueba. Las dos claves internas de BEiTv2-B identifican la representación final de 768 dimensiones. El nombre del conjunto HVDGlaucoma corresponde a glaucoma, OcularToxoplasmosis a toxoplasmosis y DeepDRiD a retinopatía diabética binaria.

La separación por paciente se verificó solo en DeepDRiD. La evaluación de glaucoma y toxoplasmosis es retrospectiva. Las condiciones repetidas comparten imágenes. El artículo discute las diferencias entre archivos y ajustes independientes. No se estima utilidad clínica.

El cierre del 23 de diciembre confirmó los 120 ajustes independientes de Individual y Completa-22 para glaucoma y toxoplasmosis. Cambió al menos una métrica en 7 de los 60 ajustes individuales y en 37 de los 60 completos. Las diferencias de la Tabla 6 se calculan con las medias sin redondear. La prueba de DeepDRiD se mantiene sin una segunda evaluación.

## Material complementario de la revisión

Los resultados principales se mantienen. Para comprobar los análisis descriptivos adicionales ejecutar desde la raíz del proyecto, con Python 3.10 o superior y sin dependencias externas,

    python3 -B datos/verificar_robustez.py

El programa coteja robustez.csv con condiciones.csv. Cada diferencia se expresa en puntos porcentuales, con el signo de Completa-22 menos Individual. Cada semilla resume cinco pliegues. Los recuentos se calculan sobre los 15 pares originales. La consola muestra además la media entre las dos colecciones restantes al omitir cada colección. Los análisis son posteriores a la evaluación original.

El archivo extractores.csv describe la implementación de referencia y los identificadores de configuración. Las rutas remiten al repositorio experimental, no incluido en este ZIP. No se certifican los hashes históricos de los pesos ni una reconstrucción exacta desde imágenes. En N-gramas la dimensión nominal de validacion_interna_por_descriptor.csv se refiere al ajuste externo. La SVD truncada aleatoria usa cinco iteraciones y un máximo de 256 componentes, limitado por el número de filas de entrenamiento menos uno.

centros.csv contiene los recuentos agregados por hospital y clase a partir de Ocular_manifest.csv de med_metodologia_1_4_20261220_v1/inputs. La clase mixta se conserva separada. Las 15 particiones de prueba contenían imágenes de ambos centros. Los manifiestos individuales quedan fuera del paquete.

## Comparador descriptivo adicional

La Tabla 4 incorpora la selección secuencial hacia delante (GFS) calculada en las mismas particiones archivadas. La comparación principal y la prueba de Wilcoxon siguen correspondiendo a Completa-22 frente a Individual. GFS es un control descriptivo incorporado al redactar esta versión. No es una replicación de los métodos publicados por los autores citados.

    python3 -B datos/verificar_gfs.py

El verificador identifica las fuentes de gfs.csv y calcula las medias por colección. gfs_repeticion.csv procede de controles_repro_20261222_v1/csv/medical_static_verified.csv, método gfs, y cubre únicamente glaucoma y toxoplasmosis. Las condiciones de DeepDRiD no se volvieron a evaluar.

## Análisis posteriores

Tras el cierre del artículo se añadieron contrastes exploratorios con la misma SVM. No sustituyen la Tabla 4. DeepDRiD usa A para elegir $C$ y B para describir; Set-C no se reabre.

    python3 -B datos/verificar_posteriores.py

`familias_l2bloque.csv` conserva la normalización del artículo y elige $C$ en validación interna. `familias_doble_l2.csv` añade L2 al vector concatenado. `familias_sin_l2.csv` omite la normalización. `retfound.csv` compara RETFound congelado con DINOv2 y con las concatenaciones 17 y 23. Las cifras de DeepDRiD B están en `deepdrid_b_familias.json` y `deepdrid_b_retfound.json`.

La Tabla de familias y la Tabla de RETFound proceden de reajustes distintos. En glaucoma, Completa-22 obtuvo 85,96\,\% en la primera y 86,24\,\% en la segunda. El suplemento `suplemento_matrices.pdf` reúne las matrices de confusión y las métricas por clase. Los agregados están en `suplemento/datos`.

    python3 -B datos/verificar_cierre.py

El verificador coteja las medias de cada corrida, los totales de las matrices, las métricas por clase y los recuentos de C en el borde de la rejilla. No lee predicciones individuales ni Set-C.
