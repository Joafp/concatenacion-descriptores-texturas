# Verificación de la bibliografía, referencia por referencia (03-12-2026)

## Cómo se verificó

- **Con DOI (31 referencias):** se consultó cada DOI en Crossref y se comparó título, autores, revista o congreso, volumen, número, páginas y año con `references.bib`.
- **Sin DOI (8 referencias):** se buscaron en la web en las fuentes oficiales (arXiv, OpenReview, JMLR, PMLR y la página de KTH) o se tomaron de verificaciones anteriores (Kaggle, ronda 6).
- **Uso de cada cita:** se comprobó que el trabajo citado respalde la frase donde aparece. Para HyTexNet, Neshov et al. y Chang et al. se usaron los PDF locales (`carlos/1-s2.0-S095070512600225X-main.pdf`, `electronics-14-04779.pdf` y `carlos/1-s2.0-S0957417423026027-main.pdf`).

## Errores encontrados y corregidos

| Referencia | Problema | Corrección |
|---|---|---|
| KTH-TIPS2 (`mallikarjuna2005kth`) | La publicación no existe: «KTH-TIPS and KTH-TIPS2: Two databases…», Swedish Symposium on Image Analysis, 2005. Faltaba además un autor. | Se reemplazó por la guía oficial: P. Mallikarjuna, A. Tavakoli Targhi, M. Fritz, E. Hayman, B. Caputo y J.-O. Eklundh, *The KTH-TIPS2 database*, CVAP, KTH, 2006 (verificada en el PDF de la página de KTH). La clave nueva es `mallikarjuna2006kth`. |
| Mäenpää y Pietikäinen 2004 | El DOI 10.1016/j.patcog.2004.03.001 corresponde a otro artículo (Mueller et al., pp. 1619–1628). | DOI correcto: 10.1016/j.patcog.2003.11.011. |
| Swin Transformer (ICCV 2021) | Las páginas 10012–10022 son las de la versión de acceso abierto de CVF y no coinciden con las de su DOI (IEEE). | 9992–10002, las de IEEE. |
| MAE (CVPR 2022) | Mismo caso: 16000–16009 son las de CVF. | 15979–15988, las de IEEE. |
| HOG (CVPR 2005) | Faltaba el volumen. | vol. 1. |
| Liu et al. 2019 (IJCV) | Faltaba el número. | no. 1. |
| Varma y Zisserman 2003 | Tenía un enlace a un PDF personal en lugar del DOI. | DOI 10.1109/CVPR.2003.1211534. |

Las mismas correcciones se aplicaron a `carlos/references.bib`, el paper de la revista en EN y ES.

## Referencias verificadas sin problemas

Ojala et al. 2002 (LBP); Haralick 1979; Jain y Farrokhnia 1991; Cimpoi et al. 2016; Scabini et al. 2025; DINOv2 (TMLR 2024, OpenReview a68SUt6zFt); SigLIP; Zhang et al. 2007; Puig et al. 2010; Khan et al. 2015; Neshov et al. 2025; HyTexNet 2026; Chang et al. 2024; DeepLumina 2022; RGB N-gramas 2023; VGG (ICLR 2015); ResNet; DenseNet; EfficientNet (PMLR 97); ConvNeXt V2; ViT (ICLR 2021); DeiT (PMLR 139); EVA-02; BEiT v2 (arXiv 2208.06366); ResMLP (TPAMI 2023); DTD; FMD; Sheth et al. 2025; Kaggle AI4A Lab; Outex (ICPR 2002); RADAM; Demšar 2006 (JMLR 7, 1–30).

## Uso de las citas en el texto

Cada cita respalda su frase:
- Neshov et al. agregan características de varias capas de un mismo backbone.
- HyTexNet combina una codificación local por percentiles con DenseNet-121.
- Chang et al. fusionan LBP multiescala con contornos de CellNN.
- Puig et al. seleccionan características de textura independientes de la aplicación.
- Demšar recomienda Wilcoxon por dataset para comparar dos clasificadores.
- ResMLP se cita solo para aclarar que la cabeza del paper no es ese modelo.

## Segunda verificación (03-12-2026)

**Comparación automática con Crossref (31 referencias con DOI).** Para cada referencia se compararon el título, la lista completa de apellidos, el volumen, el número y las páginas. Todo coincide, salvo dos casos:
- **Zhang et al. 2007:** el apellido «Marszałek» estaba escrito sin la «ł». Corregido en los dos `.bib`.
- **DeepLumina:** Crossref da las páginas 1–16 y el `.bib` usa el número de artículo 9510987. Las dos formas son válidas en Hindawi.

**Referencias sin DOI, confirmadas en fuentes oficiales:**
- VGG: arXiv 1409.1556, ICLR 2015.
- EfficientNet: PMLR 97:6105–6114.
- ViT: ICLR 2021, OpenReview YicbFdNTTy.
- DeiT: PMLR 139:10347–10357.
- DINOv2: TMLR 2024.
- BEiT v2: arXiv 2208.06366.
- Demšar: JMLR 7:1–30.
- KTH-TIPS2: guía de usuario de KTH, 2006.
- Kaggle AI4A Lab: siete clases de suelo, CC BY-NC-SA 4.0.

**Uso de las citas en el texto:**
- **SigLIP** se citaba como respaldo de que las representaciones recientes rinden bien en texturas, pero su paper no evalúa texturas. Se quitó de esa frase; sigue citado en la descripción de la biblioteca. DINOv2 sí reporta resultados en DTD y Scabini et al. evalúan transformers en texturas, así que esas dos citas respaldan la frase. En el paper de la revista, SigLIP solo se cita en la biblioteca, que es un uso correcto.
- **RADAM** describe KTH-TIPS2-b con cuatro particiones fijas usadas como validación cruzada de cuatro folds (Sección 4.1 de arXiv 2303.04554). En cada fold queda una muestra física para test, igual que en este trabajo.
- **LBP-rot:** el código (`_drlbp` en `src/01_extract_features.py`) concatena histogramas LBP «ror» de la imagen rotada. No es el DRLBP publicado por Mehta y Egiazarian, así que no corresponde citarlo. El texto ahora dice que es una variante propia.

## Título

Se cambió por «Concatenar descriptores clásicos y preentrenados en la clasificación de texturas: ¿mejora al mejor descriptor individual?». El anterior tenía 24 palabras, repetía «descriptores» tres veces y su subtítulo repetía la pregunta.
