"""Lee el tipo de cambio oficial publicado en la portada del BCB y lo guarda en tc.json.
Lo ejecuta GitHub automáticamente (ver .github/workflows/tc.yml). Si algo falla, no toca tc.json."""
import json, re, sys, urllib.request
from datetime import datetime, timedelta, timezone

req = urllib.request.Request('https://www.bcb.gob.bo/', headers={'User-Agent': 'Mozilla/5.0 (compatible; BaruVentas-TC)'})
html = urllib.request.urlopen(req, timeout=30).read().decode('utf8', 'replace')
i = html.find('bcb-kpi2-card is-tc-oficial')
if i < 0:
    sys.exit('No se encontró el tipo de cambio oficial en la página del BCB')
blk = html[i:i + 4000]
v = re.search(r'bcb-tco-num">\s*([\d.,]+)\s*<', blk)
d = re.search(r'datetime="(\d{4}-\d{2}-\d{2})"', blk)
if not v:
    sys.exit('No se pudo leer el valor')
valor = float(v.group(1).replace('.', '').replace(',', '.'))
if not 5 < valor < 50:
    sys.exit('Valor fuera de rango: %s' % valor)
hoy = (datetime.now(timezone.utc) - timedelta(hours=4)).strftime('%Y-%m-%d')
dato = {'valor': valor, 'fecha': d.group(1) if d else hoy, 'consultado': hoy, 'fuente': 'https://www.bcb.gob.bo/'}
open('tc.json', 'w', encoding='utf8', newline='\n').write(json.dumps(dato, ensure_ascii=False) + '\n')
print(dato)
