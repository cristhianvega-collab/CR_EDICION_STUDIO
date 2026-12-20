#!/usr/bin/env python3
"""Static security checks for CR_EDICION Studio. This is a guardrail, not a penetration test."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)

index = (ROOT / 'index.html').read_text(encoding='utf-8')
server = (ROOT / 'server/server.js').read_text(encoding='utf-8')
nginx = (ROOT / 'server/nginx.conf').read_text(encoding='utf-8')
docker = (ROOT / 'server/Dockerfile').read_text(encoding='utf-8')
web_docker = (ROOT / 'server/Dockerfile.web').read_text(encoding='utf-8')
compose = (ROOT / 'docker-compose.yml').read_text(encoding='utf-8')
gitignore = (ROOT / '.gitignore').read_text(encoding='utf-8')
env_example = (ROOT / '.env.example').read_text(encoding='utf-8')

require('OPENAI_API_KEY' not in index, 'La clave del proveedor aparece en el frontend.')
require(not re.search(r'\bsk-[A-Za-z0-9_-]{20,}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b', index + server + env_example), 'Se detectó una posible clave incrustada.')
require("process.env.OPENAI_API_KEY" in server, 'La clave no se lee desde el entorno del servidor.')
require('AI_ENABLED' in server and 'AI_ENABLED=false' in env_example, 'La IA no está desactivada de forma predeterminada.')
require('store: false' in server, 'La petición de Responses no establece store:false.')
require('requestOriginAllowed(req)' in server, 'No existe comprobación de origen para los endpoints.')
require('globalDailyLimit' in server and 'rateLimit' in server, 'Faltan límites de uso por IP/presupuesto de proceso.')
require('AbortSignal.timeout' in server, 'Las llamadas externas no tienen timeout.')
require("spawn(command, args" in server and 'shell: true' not in server, 'La ejecución de procesos debe evitar shell.')
require("'libx264'" in server and "'-c:a','aac'" in server and 'ffprobe' in server, 'Falta codificación/verificación H.264/AAC.')
require('mkdtemp' in server and 'fsp.rm(dir' in server, 'Falta el ciclo de limpieza de temporales.')
require('USER node' in docker, 'El contenedor API no se ejecuta como usuario no privilegiado.')
require('read_only: true' in compose and 'no-new-privileges:true' in compose, 'El compose debe restringir el contenedor.')
require('nginxinc/nginx-unprivileged' in web_docker and 'USER' not in web_docker, 'La imagen web debe partir de Nginx no privilegiado.')
require('./:/usr/share/nginx/html' not in compose and '.:/usr/share/nginx/html' not in compose, 'Nginx no debe montar el repositorio completo.')
require('MAX_EXPORT_OUTPUT_BYTES' in server and 'PROBE_TIMEOUT_MS' in server, 'Faltan límites de salida y timeout de ffprobe.')
require('boundedEnvNumber' in server and 'EXPORT_TIMEOUT_MS' in server, 'Las variables de límites deben normalizarse y acotarse.')
require('MAX_EXPORT_CONCURRENCY = boundedEnvNumber' in server, 'La concurrencia de FFmpeg debe limitarse explícitamente.')
require('sourceDuration > MAX_EXPORT_SECONDS' in server, 'La duración debe validarse antes de transcodificar.')
require("Content-Security-Policy" in nginx and "frame-ancestors 'none'" in nginx, 'Faltan cabeceras CSP/frame-ancestors.')
require('md|markdown|yml|yaml' in nginx, 'Nginx debe denegar documentos internos y archivos de configuración.')
require('limit_req_zone' in nginx and 'limit_conn' in nginx, 'Nginx carece de límites de solicitudes/conexiones.')
require('.env' in gitignore and '!.env.example' in gitignore, '.gitignore no excluye secretos de entorno.')
require(not (ROOT / '.env').exists(), 'Existe un .env local: no lo empaquetes ni publiques.')
require((ROOT / '.github/workflows/codeql.yml').exists(), 'Falta CodeQL.')
require((ROOT / '.github/dependabot.yml').exists(), 'Falta Dependabot.')
require((ROOT / 'SECURITY.md').exists(), 'Falta SECURITY.md.')

if errors:
    print('AUDITORÍA ESTÁTICA FALLIDA:')
    for error in errors:
        print(' - ' + error)
    sys.exit(1)

print('AUDITORÍA ESTÁTICA CORRECTA: secretos, feature-gate, validación, límites, contenedores y cabeceras.')
print('Aviso: esta comprobación no sustituye pruebas de penetración, autenticación ni revisión humana.')
