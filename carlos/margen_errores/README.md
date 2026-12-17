# Margen y errores de clasificación · Apéndice L

Desde la raíz del repositorio, con Python 3.10 o posterior y las aserciones habilitadas, ejecutar

```sh
python3 carlos/margen_errores/margen.py
python3 carlos/margen_errores/dtd.py
```

## E1 y la regla de activación

El primer programa usa las puntuaciones archivadas en las 27 carpetas identificadas por e1_conditions.csv y verifica su correspondencia con [las predicciones de E1](../analisis_paper/e1_por_imagen.csv). Reproduce [el control de azar](azar.csv) y [los recuentos por cuarto de margen](cuartiles.csv). Cada condición tiene su propia escala de puntuaciones. Se ordena por diferencia entre las dos mayores puntuaciones de la etapa inicial y, en caso de empate, por posición. Los cortes son las partes enteras de n/4, n/2 y 3n/4. La Tabla 24 divide el total de errores por el total de observaciones de cada grupo y conjunto.

Los cuartiles son un análisis posterior y no intervienen en la decisión de ruta. La proporción de activaciones en prueba resulta de un umbral interno. El control aleatorio usa retrospectivamente esa cantidad de consultas. El cálculo de su esperanza sustituye la incertidumbre del sorteo por una cantidad determinista para cada condición. La incertidumbre por selección de conjuntos y particiones permanece. La exactitud del margen superó la esperanza en las 27 condiciones. En Outex, las 135 consultas estuvieron en Q1. En Q2, la primera etapa cometió tres errores y el cuarteto habría cometido uno. Q3 y Q4 no presentan errores. El saldo de Q1 coincide con el de las 135 consultas.

## DTD en la medición independiente

El segundo programa coteja [las observaciones de prueba](dtd_predicciones.csv) con el manifiesto canónico y genera [los recuentos por clase](dtd_clases.csv). La opción `--archivo /ruta/a/independiente_rgb_20261216_v1` regenera las observaciones desde las llamadas locales comprobando el SHA-256 por condición. La fila identifica una imagen del manifiesto y el pliegue interno del archivo se numera desde cero. El pliegue 0 corresponde a la primera partición oficial. Las diez particiones comparten imágenes. Las 18.800 observaciones representan 5.530 archivos distintos por SHA-256. Las 346 decisiones discordantes corresponden a 221 archivos y no son 346 observaciones independientes.

La Figura 8 utiliza la primera discrepancia registrada de cada tipo en el pliegue 0. La corrección corresponde a la posición 113, el acierto perdido a la 104 y el cambio entre dos errores a la 1591. Las imágenes se conservan sin recortar ni alterar. Las etiquetas se tomaron del [manifiesto de DTD](../../results/analysis/hytex_dtd_external_queue_20261102_v1/canonical_manifest.csv). Fuente de las imágenes y etiquetas [Describable Textures Dataset](https://www.robots.ox.ac.uk/~vgg/data/dtd/). Los ejemplos ilustran resultados y no permiten atribuir causalidad a un atributo visual.

## Decisiones de revisión

- El barrido exploratorio de tamaños ya cubre de uno a cinco bloques y hasta 21. Se incorporaron al texto los valores intermedios de [la curva archivada](../../results/analysis/thesis_accuracy_primary_20261115_v3/curves.csv). El tamaño se eligió con información de prueba.
- E2 ya incluye puntaje máximo y entropía con igual presupuesto. La comparación requiere el lote completo de prueba. El umbral del margen puede aplicarse por imagen.
- Antes de sostener que un descriptor específico explica la ganancia, habría que retirarlo o sustituirlo manteniendo fijas las particiones y el entrenamiento. Para confirmar el tamaño y la tolerancia de exactitud conviene validar el procedimiento anidado en datos nuevos. Estos análisis no se han presentado como experimentos ejecutados.