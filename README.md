# CR_EDICIÒN Studio 7.0.0

Editor audiovisual web en español. El modo local sigue funcionando sin cuenta ni servicio remoto. La IA real y el render de entrega MP4 son servicios opcionales que el propietario instala y configura por separado.

## Usar el editor local

1. Extrae el ZIP y abre `index.html` en Chrome o Edge.
2. Importa medios y añádelos a la línea de tiempo.
3. Utiliza el copiloto local sin conexión.
4. Guarda proyectos como archivo JSON; conserva y vuelve a vincular los medios originales cuando cambies de equipo.

La vista previa reduce automáticamente su resolución interna si detecta un equipo modesto. Durante la exportación, los navegadores compatibles escriben fragmentos progresivamente en almacenamiento privado del navegador y permiten guardar directamente en disco; si no lo admiten, se usa una descarga tradicional que puede ocupar más RAM. El render sigue ocurriendo en tiempo real, por lo que proyectos largos requieren espacio y tiempo. Para equipos modestos se recomienda 720p y 30 FPS.

## Activar el backend, IA real y MP4 H.264 + AAC

Requisitos: Docker Engine/Desktop con Docker Compose v2, conexión a internet y una clave de API válida del proveedor. El backend usa Node.js 22 y FFmpeg en contenedores separados; no hay dependencias npm externas en tiempo de ejecución.

1. Copia `.env.example` como `.env`.
2. Edita `.env` en el servidor y pega `OPENAI_API_KEY` allí. Nunca la copies en `index.html`, JavaScript, GitHub Issues ni mensajes públicos.
3. Define `APP_PUBLIC_ORIGIN` y `ALLOWED_ORIGINS` con el origen exacto que alojará el editor (sin ruta final). Para el uso local, usa `http://localhost:8080` y `http://127.0.0.1:8080`.
4. Cuando hayas revisado autenticación, protección antiabuso y presupuesto, cambia `AI_ENABLED=true`. Por defecto la IA está desactivada.
5. Inicia desde esta carpeta: `docker compose up --build -d`.
6. Abre `http://localhost:8080`, entra en Copiloto, activa el consentimiento y pulsa **Comprobar conexión**. El endpoint predeterminado es `/api`.
7. En Exportar, marca la opción de conversión remota solo cuando desees enviar la copia final al servidor. El backend vuelve a codificar y verifica que el archivo contenga H.264 y AAC.

El servidor necesita almacenamiento temporal suficiente: límite inicial de subida 512 MB, duración máxima 2 horas, una conversión simultánea por defecto, 2 hilos FFmpeg y 2 GB de `/tmp` en el compose. El archivo de origen tiene un máximo inicial de 512 MB, la salida 1 GB y la duración 2 horas; `ffprobe` inspecciona el video y rechaza duración/formato inválidos antes de codificar. Ajusta estos límites en `.env` de acuerdo con tu hardware y proveedor. No aumentes límites sin memoria/espacio suficientes.

### Qué hace la IA y qué aprende

- Usa la API Responses con `gpt-6-luna` como modelo predeterminado (editable en `OPENAI_MODEL`). El servidor valida la salida JSON y solo permite modificar IDs de clips existentes, valores de listas permitidas y títulos con longitud limitada.
- Las instrucciones de texto se convierten en una propuesta de edición. Nada cambia en la línea de tiempo hasta pulsar **Revisar y aplicar plan**.
- El analizador visual extrae como máximo ocho fotogramas JPEG de 480 × 270. No transmite el video completo al analizador de escenas. Solo se envían tras marcar consentimiento y pulsar el botón.
- La transcripción manda el archivo escogido al proveedor y limita el tamaño a 24 MiB. El resultado actual es texto sin marcas temporales precisas. No equivale todavía a subtítulos sincronizados.
- La memoria guarda en `localStorage` ejemplos de planes aceptados o aplicados y recupera ejemplos con palabras similares para dar contexto a futuras solicitudes. No modifica ni entrena el modelo base. Puedes borrarla desde el panel.

La IA remota usa el servicio de OpenAI y puede generar costes. Consulta las tarifas y límites actuales del proveedor antes de habilitarla para visitantes. La clave y las cuotas globales pertenecen al administrador.

## Publicar en GitHub Pages y Releases

1. Crea un repositorio público vacío `cristhianvega-collab/CR_EDICION_STUDIO`.
2. Sube la raíz completa del paquete de repositorio, incluida `.github`.
3. En Settings → Pages selecciona GitHub Actions.
4. El workflow de validación debe pasar; después el workflow de Pages publica la interfaz estática.
5. Para crear el ZIP de descarga, crea un tag `v7.0.0`; el workflow de Release adjunta `CR_EDICION_STUDIO.zip`.

GitHub Pages sirve solo el frontend estático. No ejecuta Node.js, OpenAI ni FFmpeg. Para activar la IA y conversión MP4 a todos los visitantes debes desplegar el backend Docker en una máquina/servicio con HTTPS, fijar `ALLOWED_ORIGINS` al dominio de Pages y poner la URL `https://tu-api.example/api` en el panel del copiloto. Revisa CORS y CSP de tu alojamiento. No introduzcas la clave en la web.

## Seguridad y operación pública

Incluye límites por dirección IP, presupuestos diarios por proceso, tamaños máximos de entrada/salida, límite de duración y concurrencia, validación de origen, planes JSON restringidos, FFmpeg con argumentos sin shell, timeout de ffprobe/FFmpeg, temporales privados, Nginx no privilegiado, filesystem de solo lectura, CodeQL y Dependabot. La imagen web Docker copia una lista permitida de archivos estáticos; no monta el repositorio completo ni expone las carpetas de backend, scripts o CI.

Antes de abrir el backend con clave a todo el público faltan controles operativos que requieren infraestructura: autenticación real por usuario, CAPTCHA/anti-bot, cuotas persistentes por cuenta, medición de gasto del proveedor, alertas, backups y protección de rama. Los contadores incluidos son en memoria; se reinician al reiniciar el proceso y no se comparten entre réplicas. El despliegue Docker se describe y se revisa estáticamente, pero debe ejecutarse en un host Docker real antes de abrirlo al público. No se puede garantizar que ningún atacante corrompa un software.

## Validaciones

```bash
node --check server/server.js
python scripts/validate_release.py
python scripts/security_audit.py
python scripts/test_backend_smoke.py
```

`PRUEBAS_FINAL.txt` documenta qué se ejecutó y qué sigue pendiente. `SECURITY.md` y `PRIVACIDAD_Y_LIMITES.txt` describen los controles y el tratamiento de datos.
