# Historial de cambios

## 7.0.0 — 19 de diciembre de 2026

- Backend opcional Node.js 22 para IA real mediante OpenAI Responses API y salida estructurada. Modelo predeterminado `gpt-6-luna`, configurable desde el servidor.
- Plan de edición en lenguaje natural con cambios de clips, títulos, proporción, resolución, FPS y mezcla de audio. Vista de propuesta y confirmación humana antes de aplicarla.
- Comprensión visual experimental de escenas: hasta ocho fotogramas JPEG reducidos, muestreados desde el montaje, enviados bajo consentimiento explícito.
- Memoria local por preferencias aceptadas/aplicadas y recuperación por similitud léxica. No realiza entrenamiento automático ni cambia los pesos del modelo.
- Transcripción remota opcional; devuelve texto sin sincronización palabra a palabra ni generación de subtítulos temporizados.
- Conversión de entrega MP4 mediante FFmpeg con H.264, AAC, 48 kHz, faststart y verificación con ffprobe. Se crea pista AAC silenciosa cuando no existe audio de origen.
- Vista previa adaptativa: menor resolución interna en hardware modesto; render final recupera la resolución elegida.
- Exportación progresiva: en navegadores con OPFS, los fragmentos de MediaRecorder se escriben a almacenamiento privado en vez de acumularse todos en RAM; File System Access permite guardar directamente a disco. Se mantiene fallback tradicional para navegadores incompatibles.
- Validación defensiva: límites de configuración del servidor se normalizan y acotan aunque las variables de entorno estén mal configuradas.
- Seguridad: límites por origen/IP, presupuestos diarios en memoria, límites de carga y concurrencia, validación de planes, contenedores restringidos, Nginx no privilegiado, CSP, CodeQL y Dependabot.
- Actualizaciones de privacidad, instalación, guías del backend y pruebas de humo.

## 6.5.0

- Copiloto local, montaje automático, diagnóstico, detector experimental de escenas y mezcla inteligente de audio.
- Paquete PWA y flujos de publicación iniciales.
