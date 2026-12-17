from pathlib import Path
import csv
D=Path(__file__).resolve().parent
with (D/'sensibilidad.csv').open() as f:rows=list(csv.DictReader(f))
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 430" role="img" aria-label="Sensibilidad al retirar un conjunto"><rect width="940" height="430" fill="#f8fafc"/><g font-family="Arial, sans-serif" fill="#13293d">']
def txt(x,y,t,size=15,w=400,align="start"):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{align}">{t}</text>')
txt(28,36,'¿Cuánto depende el resultado de cada conjunto?',24,700)
txt(28,62,'Campaña RGB independiente · Se omite un conjunto por vez y se equiponderan los restantes.')
txt(28,106,'Conjunto omitido',15,700);txt(218,106,'Reducción de latencia (%)',15,700);txt(586,106,'Cambio de exactitud (pp)',15,700)
for i,r in enumerate(rows):
 y=139+36*i
 if not i:s.append('<rect x="16" y="116" width="907" height="34" rx="5" fill="#dbeafe"/>')
 name={'None':'Ninguno','Outex13Official1360':'Outex','KTHTIPS2b':'KTH-TIPS2b','SoilOriginal':'Soil'}.get(r['excluded'],r['excluded'])
 txt(28,y,name,15,700 if not i else 400)
 for key,x,lo,hi,v,dec in [('reduction',220,72.5,74.5,73.289694,2),('delta_pp',590,-.03,.06,0,4)]:
  val=float(r[key]);px=x+230*(val-lo)/(hi-lo);ref=x+230*(v-lo)/(hi-lo)
  color='#00695c' if val>=0 else '#b54813'
  s.append(f'<path d="M{x} {y-5}h230" stroke="#bacad6"/><path d="M{ref} {y-20}v33" stroke="#536b7d" stroke-dasharray="3 3"/><circle cx="{px}" cy="{y-5}" r="5" fill="{color}"/>')
  txt(x+310,y,f'{val:.{dec}f}'.replace('.',','),15,600,'end')
txt(28,398,'Líneas punteadas = ahorro del panel completo y cambio nulo de exactitud. Cambio = margen menos directa.',14)
s.append('</g></svg>')
(D/'sensibilidad.svg').write_text('\n'.join(s))