"""Genera la edición de lectura a partir de main.tex y main.aux (tras compilar el artículo completo)."""
from pathlib import Path
import re
s=Path('main.tex').read_text()
aux=Path('main.aux').read_text()
body,ext=s.split(r'\appendix'+'\n',1)
labels={k:(n,p) for k,n,p in re.findall(r'\\newlabel\{([^}]+)\}\{\{([^{}]*)\}\{(\d+)\}',aux)}
external=set(re.findall(r'\\label\{([^}]+)\}',ext))
url='https://github.com/Joafp/concatenacion-descriptores-texturas/blob/main/carlos/main_topk_margen.pdf'
def link(m):
    key=m[1]
    if key not in external:return m[0]
    num,page=labels[key]
    return r'\href{'+url+r'\#page='+page+r'}{\textcolor{figteal}{'+num+'}}'
body=re.sub(r'\\ref\{([^}]+)\}',link,body)
body=body.replace('Versión para revisión con el tutor, 18 de diciembre de 2026.',r'Edición de lectura, 18 de diciembre de 2026. Las referencias en verde remiten a la \href{'+url+r'}{versión con apéndices}.')
body+=r'''\clearpage
\section*{Datos, código y material complementario}
La \href{'''+url+r'''}{versión completa} incluye los apéndices A a M. Las páginas 15 a 18 detallan los descriptores y las métricas por condición. Las páginas 18 a 22 documentan el ensamble, las mediciones iniciales y la reproducción por lotes. Las páginas 22 a 24 comparan protocolos y adaptaciones locales. Las páginas 25 a 27 desglosan los errores por margen y la retirada de descriptores.

El \href{https://github.com/Joafp/concatenacion-descriptores-texturas/tree/main/carlos/revision_tablas}{código de verificación} permite recalcular los contrastes de E1 y los promedios de tiempo y exactitud de la campaña por imagen a partir de registros archivados. Para repetir la inferencia se necesitan las imágenes, los pesos de los modelos y el entorno de ejecución.

'''
body+=ext[ext.index(r'\section*{Declaraciones}'):]
Path('lectura.tex').write_text(body)
