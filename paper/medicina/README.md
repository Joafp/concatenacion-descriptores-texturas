# Concatenación de descriptores en fotografías de fondo de ojo

Borrador en español con la clase Springer LNCS de la plantilla suministrada. El archivo raíz para Overleaf es main.tex. El compilador es pdfLaTeX con BibTeX. El texto conserva la autoría, la afiliación y las declaraciones de financiamiento y conflictos del modelo de referencia, pendientes de confirmación por los autores antes del envío.

## Compilación y control

    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex
    python3 -B datos/verificar.py

## Evidencia

La Tabla 3 usa validacion_interna_por_descriptor.csv, derivada de validacion_condiciones.csv. Los resultados originales por partición se conservan en condiciones.csv. Las tablas 4 y 5 proceden de resumen.csv. Los cocientes usan la dimensión media sin redondeo. La Tabla 6 contrasta el ajuste original con la repetición de glaucoma y toxoplasmosis. Los ajustes de sensibilidad se encuentran en repeticion_condiciones.csv y sensibilidad.csv. Los valores de las métricas en los archivos se expresan en escala 0 a 1. Las diferencias de las tablas se calculan antes del redondeo.

Los datos de origen corresponden a med_metodologia_1_4_20261220_v1, deepdrid_regular_20261222_v1 y la auditoría transversal del 22 de diciembre. Las repeticiones corresponden a controles_repro_20261222_v1. El verificador opera sobre los archivos agregados, sin entrenar clasificadores ni acceder a fotografías o etiquetas de prueba. Las dos claves internas de BEiTv2-B identifican la representación final de 768 dimensiones. El nombre del conjunto HVDGlaucoma corresponde a glaucoma, OcularToxoplasmosis a toxoplasmosis y DeepDRiD a retinopatía diabética binaria.

La separación por paciente se verificó solo en DeepDRiD. La evaluación de glaucoma y toxoplasmosis es retrospectiva. Las condiciones repetidas comparten imágenes. El artículo discute las diferencias entre archivos y ajustes independientes. No se estima utilidad clínica.

El cierre del 23 de diciembre confirmó los 120 ajustes independientes de Individual y Completa-22 para glaucoma y toxoplasmosis. Cambió al menos una métrica en 7 de los 60 ajustes individuales y en 37 de los 60 completos. Las diferencias de la Tabla 6 se calculan con las medias sin redondear. La prueba de DeepDRiD se mantiene sin una segunda evaluación.
