#!/usr/bin/env python3
"""Backend smoke/integration tests. AI routes use a deterministic OpenAI test double; MP4 uses real FFmpeg."""
from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which('node')
if not NODE:
    raise SystemExit('Se necesita Node.js para la prueba de humo.')


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return int(sock.getsockname()[1])


def start_server(ai_enabled: bool, mock_openai: bool = False):
    port = free_port()
    origin = f'http://127.0.0.1:{port}'
    env = os.environ.copy()
    env.update({
        'API_PORT': str(port), 'APP_PUBLIC_ORIGIN': origin, 'ALLOWED_ORIGINS': origin,
        'AI_ENABLED': 'true' if ai_enabled else 'false', 'OPENAI_API_KEY': 'test-key' if mock_openai else '',
        'TRUST_PROXY': 'false', 'MAX_EXPORT_BYTES': str(20 * 1024 * 1024),
        'MAX_EXPORT_SECONDS': '30', 'MAX_EXPORT_CONCURRENCY': '1',
        'EXPORT_TIMEOUT_MS': '90000', 'REQUEST_TIMEOUT_MS': '20000'
    })
    if mock_openai:
        env['NODE_OPTIONS'] = (env.get('NODE_OPTIONS', '') + f' --require={ROOT / "scripts/mock_openai_fetch.cjs"}').strip()
    proc = subprocess.Popen([NODE, str(ROOT / 'server/server.js')], cwd=ROOT, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def request(path: str, method='GET', data: bytes | None = None, content_type=None, origin_header=origin):
        headers = {}
        if origin_header:
            headers['Origin'] = origin_header
        if content_type:
            headers['Content-Type'] = content_type
        req = urllib.request.Request(origin + path, data=data, headers=headers, method=method)
        try:
            return urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as error:
            return error

    for _ in range(80):
        if proc.poll() is not None:
            out, err = proc.communicate(timeout=1)
            raise RuntimeError(f'El backend terminó al iniciar. stdout={out[-500:]} stderr={err[-1000:]}')
        try:
            response = request('/api/health')
            if response.status == 200:
                return proc, origin, request, response
        except (OSError, TimeoutError):
            pass
        time.sleep(.2)
    proc.terminate()
    raise RuntimeError('El endpoint de salud no respondió a tiempo.')


def stop_server(proc):
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


# 1. Secure defaults, CORS, method and preflight tests.
proc, origin, request, health = start_server(ai_enabled=False)
try:
    info = json.loads(health.read())
    assert info.get('ok') is True and info.get('version') == '7.0.0'
    assert info.get('aiAvailable') is False, 'La IA debe permanecer desactivada por defecto.'
    assert health.headers.get('Access-Control-Allow-Origin') == origin
    assert info.get('mp4ExportAvailable') == bool(shutil.which('ffmpeg') and shutil.which('ffprobe'))
    print('OK: health, estado seguro por defecto, FFmpeg + ffprobe y CORS')

    preflight = urllib.request.Request(origin + '/api/ai/plan', method='OPTIONS', headers={
        'Origin': origin, 'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'content-type'
    })
    preflight_response = urllib.request.urlopen(preflight, timeout=10)
    assert preflight_response.status == 204 and preflight_response.read() == b''
    assert preflight_response.headers.get('Access-Control-Allow-Origin') == origin
    print('OK: preflight OPTIONS 204')

    denied_origin = request('/api/ai/plan', 'POST', b'{"prompt":"test"}', 'application/json', 'https://malicioso.invalid')
    assert denied_origin.status == 403
    wrong_method = request('/api/ai/plan', 'GET')
    assert wrong_method.status == 405
    disabled = request('/api/ai/plan', 'POST', b'{"prompt":"test"}', 'application/json')
    assert disabled.status == 503
    print('OK: origen no autorizado, método incorrecto e IA apagada rechazados')

    if shutil.which('ffmpeg') and shutil.which('ffprobe'):
        with tempfile.TemporaryDirectory(prefix='cr-edicion-smoke-') as temp:
            source = Path(temp) / 'sample_no_audio.mp4'
            cmd = [shutil.which('ffmpeg'), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi',
                   '-i', 'color=c=blue:s=160x90:r=24:d=1', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                   '-movflags', '+faststart', str(source)]
            subprocess.run(cmd, check=True, timeout=45)
            converted = request('/api/export/mp4', 'POST', source.read_bytes(), 'video/mp4')
            if converted.status != 200:
                raise RuntimeError('Conversión MP4 falló: ' + converted.read().decode('utf-8', 'replace')[:300])
            assert converted.headers.get('Content-Type') == 'video/mp4'
            assert converted.headers.get('X-CR-Video-Codecs') == 'h264,aac'
            target = Path(temp) / 'target.mp4'
            target.write_bytes(converted.read())
            probe = subprocess.run([shutil.which('ffprobe'), '-v', 'error', '-show_entries',
                                    'stream=codec_type,codec_name', '-of', 'json', str(target)],
                                   capture_output=True, text=True, check=True, timeout=20)
            streams = json.loads(probe.stdout)['streams']
            codecs = {(s['codec_type'], s['codec_name']) for s in streams}
            assert ('video', 'h264') in codecs and ('audio', 'aac') in codecs, codecs
            print('OK: MP4 real H.264 + AAC, incluida pista AAC silenciosa sin audio original')
    else:
        print('AVISO: ffmpeg/ffprobe no están instalados; prueba real MP4 omitida.')
finally:
    stop_server(proc)

# 2. The production integration is exercised with a local deterministic OpenAI test double.
proc, origin, request, health = start_server(ai_enabled=True, mock_openai=True)
try:
    info = json.loads(health.read())
    assert info.get('aiAvailable') is True and info.get('transcriptionAvailable') is True
    assert info.get('model') == 'gpt-6-luna'
    print('OK: IA activada en entorno de prueba mediante proveedor simulado')

    project = {
        'name': 'Prueba de integración', 'aspect': '16:9', 'resolution': 1080, 'fps': 30, 'duration': 2,
        'clips': [{'clip_id': 'clip_test', 'type': 'video', 'track': 'video', 'name': 'clip',
                   'start': 0, 'duration': 2, 'effect': 'none', 'animation': 'none', 'transition': 'none', 'volume': 1}]
    }
    plan_body = json.dumps({'prompt': 'Crea un video vertical dinámico y añade un título.', 'project': project,
                            'memory': [{'prompt': 'videos deportivos', 'outcome': 'applied', 'style': 'dinámico'}]}).encode()
    plan_response = request('/api/ai/plan', 'POST', plan_body, 'application/json')
    if plan_response.status != 200:
        raise RuntimeError('Ruta de plan falló: ' + plan_response.read().decode('utf-8', 'replace')[:500])
    plan = json.loads(plan_response.read())['plan']
    assert plan['clip_updates'][0]['clip_id'] == 'clip_test'
    assert plan['project']['aspect'] == '9:16'
    assert plan['titles'][0]['text'] == 'Una historia nueva'
    print('OK: instrucciones en lenguaje natural → plan estructurado y validado')

    frames_body = json.dumps({'goal': 'Analiza continuidad y composición.', 'project': project, 'frames': [
        {'clip_id': 'clip_test', 'clip_name': 'clip', 'timeline_time': 0.5, 'source_time': 0.5,
         'image_data': 'data:image/jpeg;base64,/9j/2Q=='}
    ]}).encode()
    scenes_response = request('/api/ai/scenes', 'POST', frames_body, 'application/json')
    if scenes_response.status != 200:
        raise RuntimeError('Ruta de escenas falló: ' + scenes_response.read().decode('utf-8', 'replace')[:500])
    scenes = json.loads(scenes_response.read())['analysis']
    assert scenes['scenes'][0]['clip_id'] == 'clip_test'
    assert 'fondo azul' in scenes['overview']
    print('OK: análisis visual de fotogramas con respuesta estructurada')

    audio_body = json.dumps({'audio_base64': 'YQ==', 'mime': 'audio/mpeg', 'filename': 'test.mp3'}).encode()
    transcript_response = request('/api/ai/transcribe', 'POST', audio_body, 'application/json')
    if transcript_response.status != 200:
        raise RuntimeError('Ruta de transcripción falló: ' + transcript_response.read().decode('utf-8', 'replace')[:500])
    transcript = json.loads(transcript_response.read())['transcript']
    assert 'Transcripción simulada' in transcript['text']
    print('OK: ruta de transcripción con proveedor simulado')
finally:
    stop_server(proc)

print('PRUEBAS DE HUMO COMPLETADAS.')
