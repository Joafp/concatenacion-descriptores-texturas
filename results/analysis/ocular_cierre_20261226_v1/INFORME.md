# Cierre de auditoría ocular, 26 de diciembre de 2026

No se reentrenó. No se reabrió DeepDRiD Set-C. Las fuentes selladas no se modificaron.

## Reajustes

Completa-22 y Preentrenados-16 se contrastaron entre `ocular_c_originalnorm_v1` y `ocular_retfound_svm_v1`. Coinciden particiones, orden de bloques, L2 por bloque, rejilla de C, semillas y solver declarado. En glaucoma, Completa-22 obtuvo 85,96 % en la corrida de familias y 86,24 % en la corrida RETFound. Las predicciones diferían en las 15 particiones, también con el mismo C. El artículo conserva ambas cifras en tablas separadas y no elige la más alta. El paper original permanece en 85,91 %.

## Matrices

Los agregados y las figuras están en `tablas/` y `figuras/`. El suplemento del manuscrito usa esos recuentos. No se publican predicciones individuales.

## Extremos de C

Ver `AUDITORIA_C.md`. Un valor en el borde de `{0,01; 0,1; 1; 10; 100}` no es un óptimo global. DeepDRiD A→B sigue siendo exploratorio.
