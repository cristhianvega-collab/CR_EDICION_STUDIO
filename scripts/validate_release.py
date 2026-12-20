#!/usr/bin/env python3
"""Validate the public web shell and required backend/security files."""
from __future__ import annotations
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

class IdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids: list[str] = []
        self.routes: list[str] = []
        self.resources: list[str] = []
    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if 'id' in attributes:
            self.ids.append(attributes['id'])
        if 'data-open-route' in attributes:
            self.routes.append(attributes['data-open-route'])
        for key in ('src', 'href'):
            value = attributes.get(key, '')
            if value and not value.startswith(('data:', 'https:', 'http:', 'mailto:', 'tel:', '#', 'javascript:')):
                self.resources.append(value.split('#', 1)[0].split('?', 1)[0])

html = (ROOT / 'index.html').read_text(encoding='utf-8')
version = json.loads((ROOT / 'version.json').read_text(encoding='utf-8'))
manifest = json.loads((ROOT / 'manifest.webmanifest').read_text(encoding='utf-8'))

if version.get('app') != 'CR_EDICIÒN': errors.append('version.json app inválido')
if version.get('version') != '7.0.0': errors.append('La versión de version.json no es 7.0.0')
if "const APP_VERSION='7.0.0'" not in html: errors.append('APP_VERSION no coincide')
if '<title>CR_EDICIÒN Studio 7.0.0' not in html: errors.append('Título de página no coincide')
if 'STUDIO 7.0 · IA HÍBRIDA' not in html: errors.append('La etiqueta visual no coincide con la versión actual')
if 'publicDownloadBtn' not in html: errors.append('Falta el botón de descarga pública')
if 'installPwaBtn' not in html: errors.append('Falta el botón de instalación PWA')
if 'aiCloudConsent' not in html or 'applyCloudPlan' not in html: errors.append('Falta el modo de IA remota con confirmación humana')
if 'aiCloudScenesBtn' not in html or 'captureCloudFrames' not in html: errors.append('Falta el análisis visual de escenas')
if 'aiCloudTranscribeBtn' not in html or 'transcribeSelectedCloud' not in html: errors.append('Falta la transcripción remota')
if 'mp4ServerConsent' not in html or "'/export/mp4'" not in html: errors.append('Falta la conversión remota a MP4')
if 'previewScale' not in html: errors.append('Falta el modo de vista previa ligera')
if 'navigator.storage?.getDirectory' not in html or 'showSaveFilePicker' not in html: errors.append('Falta la escritura progresiva/guardado directo cuando el navegador lo soporta')
if 'Borrar memoria IA' not in html: errors.append('Falta el control de borrado de memoria')
if 'OPENAI_API_KEY' in html: errors.append('Se encontró el nombre de la clave en el frontend')

parser = IdParser(); parser.feed(html)
for key, count in Counter(parser.ids).items():
    if count > 1: errors.append(f'ID duplicado: {key} ({count})')
routes = {'media','titles','effects','transitions','assistant','audio','color','motion','preview','timeline','project','export'}
if set(parser.routes) != routes: errors.append(f'Accesos directos incorrectos: {sorted(set(parser.routes))}')
for resource in parser.resources:
    if not resource: continue
    if resource.startswith('./'): resource = resource[2:]
    if not (ROOT / resource).exists(): errors.append(f'Recurso local no encontrado: {resource}')

required = [
    'service-worker.js', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png',
    'assets/cr-edicion-emblema.webp', 'editor.html', 'portal.html', 'privacidad.html',
    'server/server.js', 'server/Dockerfile', 'server/Dockerfile.web', 'server/nginx.conf', 'docker-compose.yml', '.dockerignore', 'CHECKLIST_PUBLICACION.txt', 'PRUEBAS_FINAL.txt', 'LEEME.txt',
    '.env.example', '.gitignore', 'SECURITY.md', 'CONTRIBUTING.md', 'INSTALAR_BACKEND.txt',
    '.github/workflows/codeql.yml', '.github/dependabot.yml', 'scripts/security_audit.py', 'scripts/test_backend_smoke.py'
]
for name in required:
    if not (ROOT / name).is_file(): errors.append(f'Falta archivo requerido: {name}')

sw = (ROOT / 'service-worker.js').read_text(encoding='utf-8')
if 'cr-edicion-shell-7.0.0' not in sw: errors.append('Cache version incorrecta')
if './privacidad.html' not in sw: errors.append('El aviso de privacidad no forma parte del shell offline')
if manifest.get('start_url') != './index.html#inicio': errors.append('start_url PWA incorrecta')
if 'editor.html' in html or 'portal.html' in html: errors.append('index.html no debe depender de documentos HTML externos')

# Inline scripts must remain syntactically valid.
scripts = re.findall(r'<script\b([^>]*)>(.*?)</script>', html, re.I | re.S)
inline = [body for attrs, body in scripts if 'src=' not in attrs.lower() and body.strip()]
node = shutil.which('node')
if node:
    for i, body in enumerate(inline):
        with tempfile.NamedTemporaryFile('w', suffix='.js', encoding='utf-8', delete=False) as file:
            file.write(body)
            tmp = Path(file.name)
        result = subprocess.run([node, '--check', str(tmp)], capture_output=True, text=True)
        tmp.unlink(missing_ok=True)
        if result.returncode: errors.append(f'JavaScript inline {i}: {result.stderr.strip()}')
    result = subprocess.run([node, '--check', str(ROOT / 'server/server.js')], capture_output=True, text=True)
    if result.returncode: errors.append(f'Backend JavaScript: {result.stderr.strip()}')
else:
    errors.append('Node.js no está instalado; no se pudo verificar JavaScript.')

for file, route in [('editor.html', '#media'), ('portal.html', '#inicio')]:
    text = (ROOT / file).read_text(encoding='utf-8')
    if './index.html' + route not in text: errors.append(f'{file} no redirige a index.html{route}')

# Prevent backend implementation and secrets from entering the GitHub Pages site.
prepare = (ROOT / 'scripts/prepare_site.py').read_text(encoding='utf-8')
if 'server/server.js' in prepare or 'DIRS = ["icons", "assets"]' not in prepare:
    errors.append('La preparación de GitHub Pages debe publicar solo el frontend estático.')

compose = (ROOT / 'docker-compose.yml').read_text(encoding='utf-8')
web_dockerfile = (ROOT / 'server/Dockerfile.web').read_text(encoding='utf-8')
if './:/usr/share/nginx/html' in compose or '.:/usr/share/nginx/html' in compose:
    errors.append('Nginx no debe montar la raíz completa del repositorio.')
if 'server/nginx.conf' not in web_dockerfile or 'index.html' not in web_dockerfile:
    errors.append('La imagen web debe copiar una lista controlada de recursos estáticos.')
if 'MAX_EXPORT_OUTPUT_BYTES' not in (ROOT / 'server/server.js').read_text(encoding='utf-8'):
    errors.append('Falta límite para el archivo MP4 de salida.')

if errors:
    print('VALIDACIÓN FALLIDA:')
    for error in errors: print(' - ' + error)
    sys.exit(1)

print('VALIDACIÓN CORRECTA: versión, rutas, recursos, PWA, API, consentimiento, exportación, seguridad y JavaScript.')
