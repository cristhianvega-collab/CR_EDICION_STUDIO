#!/usr/bin/env python3
"""Package the prepared public site as a single downloadable ZIP."""
from pathlib import Path
import argparse, zipfile
p=argparse.ArgumentParser();p.add_argument('--site',default='site');p.add_argument('--output',default='CR_EDICION_STUDIO.zip');a=p.parse_args()
root=Path(__file__).resolve().parents[1];site=(root/a.site).resolve();out=(root/a.output).resolve()
if not (site/'index.html').is_file(): raise SystemExit('Ejecuta primero prepare_site.py y asegúrate de que site/index.html exista.')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    base=Path('CR_EDICION_STUDIO')
    for f in sorted(site.rglob('*')):
        if f.is_file(): z.write(f,base/f.relative_to(site))
print(f'Paquete creado: {out} ({out.stat().st_size} bytes)')
