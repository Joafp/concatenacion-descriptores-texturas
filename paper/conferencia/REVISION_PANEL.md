# Revisión simulada del paper de conferencia (borrador del 02-12-2026)

**Manuscrito:** `paper/conferencia/main.tex` (antes en `carlos/conferencia_concat/`), «¿Conviene concatenar descriptores de textura?». IEEE, dos columnas, 6 páginas, en español.

**Panel:**
- Editor de una conferencia IEEE regional de visión por computadora;
- R1: metodología y estadística en aprendizaje automático;
- R2: clasificación de texturas;
- R3: sistemas embebidos y costo de inferencia;
- Abogado del diablo (AD).

Los cinco paneles corren sobre el mismo modelo, así que sus errores pueden estar correlacionados.

## Decisión: revisión menor

El trabajo responde una pregunta concreta con un protocolo cuidadoso:
- la elección del Individual usa solo el entrenamiento;
- la normalización es la misma para ambas opciones;
- las pruebas son exactas por dataset.

Las cifras coinciden con los CSV de `datos/`. No hay problemas CRÍTICOS. Hay que corregir dos problemas MAYORES de interpretación y uno de diseño que conviene declarar.

## Hallazgos

| Id | Revisor | Severidad | Hallazgo | Corrección propuesta |
|---|---|---|---|---|
| M1 | R1 | MAYOR | La SVM usa C = 1 fijo en ambas opciones. Con la norma por bloque, el vector de Completa-22 tiene norma √22 y el del Individual, norma 1. Con C fijo, la regularización efectiva no es la misma en las dos opciones. Parte de la diferencia puede deberse a eso y no a la información adicional. | Declararlo en Clasificadores y en Limitaciones: los hiperparámetros son fijos y no se ajustaron por dimensión ni por escala. |
| AD1 | AD | MAYOR | Las Conclusiones dicen «concatenar todo no es la mejor opción por defecto». Pero los datos favorecen a Completa-22 en exactitud: 5 de 6 datasets y 33 de 47 condiciones con SVM. La frase depende del costo, no de la calidad. | Reformular: si solo importa la exactitud, concatenar ayuda en promedio; si importa el costo, la ganancia no compensa de forma obvia. |
| AD2 | AD / R1 | MENOR | La explicación de la pérdida en FMD (los bloques débiles agregan ruido) es especulativa. | Ya está marcada como posible. Agregar que no se probó. |
| R1-2 | R1 | MENOR | Se hacen cuatro pruebas (2 clasificadores × 2 métricas) sin corrección por multiplicidad. | Aclarar que ninguna alcanza 0,05 ni siquiera sin corregir, así que la corrección no cambia la conclusión. |
| R1-3 | R1 | MENOR | No se dice el hardware de los tiempos de ajuste. | Decir que son tiempos registrados en la misma corrida de cada condición, solo descriptivos. |
| R3-1 | R3 | MENOR | Falta la latencia del Individual, que es la mitad de la comparación de costo. | Ya está en Limitaciones. Para la versión final, medirla con el mismo panel si hay tiempo. |
| R2-1 | R2 | MENOR | La tabla por descriptor viene de la validación interna y no del test. | Está declarado en el texto y en el título de la tabla. Sin cambios. |
| E1 | Editor | Política | La Tabla IV repite cifras del manuscrito enviado a la revista (Individual y Completa-22). | No es un cambio del paper: declararlo a la conferencia y a la revista según sus políticas de publicación previa. Consultar al tutor. |

## Lo que el panel valora

- **Línea base honesta:** el Individual se elige con validación interna, no mirando el test.
- **Comparación justa:** la normalización y el protocolo son idénticos para las dos opciones.
- **Conclusión prudente:** se informa que no hay significación con seis datasets, sin forzar un resultado.
- **Normalización:** la discusión explica el bajo desempeño de los descriptores clásicos, aunque como hipótesis no probada.

## Plan de corrección (aplicado en el mismo día)

1. M1: agregar la frase en Clasificadores y en Limitaciones.
2. AD1: reformular el cierre de las Conclusiones.
3. R1-2 y R1-3: precisar la sección de métricas y la de costo.
4. AD2: agregar «no se probó» a la explicación de FMD.
