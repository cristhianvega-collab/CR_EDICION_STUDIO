# Seguridad de CR_EDICIÒN Studio

## Reportar un problema
No publiques detalles de una vulnerabilidad sin corregir en Issues públicos. Envía una descripción privada al propietario del repositorio desde la opción **Report a vulnerability** de GitHub Security Advisories, cuando esté habilitada. Incluye versión afectada, pasos mínimos de reproducción e impacto. No adjuntes material privado de terceros.

## Modelo de amenazas
CR_EDICIÒN procesa medios localmente por defecto. El modo IA y la conversión remota son servicios opcionales. El navegador envía solo el texto y metadatos necesarios al planificador, fotogramas reducidos al analizador visual cuando el usuario lo solicita y el archivo final al conversor únicamente tras consentimiento explícito.

## Controles incluidos
- IA remota desactivada por defecto mediante `AI_ENABLED=false`; cuotas globales por proceso y límites por IP.
- Las claves de proveedor permanecen en variables del servidor; nunca en HTML, JavaScript, `version.json` ni en el repositorio.
- Validación de origen, límites de peticiones, límites de tamaño, límites de concurrencia y tiempos máximos.
- Planes de IA restringidos a un esquema, listas permitidas y clips que ya existen en el proyecto. La aplicación exige una acción humana para aplicar los cambios.
- FFmpeg recibe argumentos como una lista, no mediante shell; usa directorios temporales aleatorios, límites de tamaño/duración/concurrencia y verificación posterior de códecs.
- Contenedores sin usuario root, filesystem de solo lectura, capacidades descartadas y sin privilegios adicionales.
- Encabezados CSP, X-Frame-Options, nosniff, referrer y permisos en el proxy de despliegue.
- CodeQL, actualizaciones de GitHub Actions/Docker por Dependabot y comprobaciones en CI.
- Los logs del backend no deben incluir prompts, fotogramas, transcripciones, nombres de archivos ni contenido multimedia.

## Límites importantes
Los presupuestos diarios por defecto son 500 planes, 150 análisis de escenas, 100 transcripciones y 80 conversiones por proceso; pueden reducirse en `.env`. Son contadores en memoria, se reinician al reiniciar el servidor y no son una facturación ni una cuota por usuario.

Estos controles reducen el riesgo; ningún software puede garantizar que nadie lo corrompa. Para servicio público se necesitan HTTPS, protección anti-bots, autenticación, cuotas persistentes por cuenta, monitor de coste, copias de seguridad, alertas y reglas de protección de rama. El rate limit incluido en memoria se reinicia al reiniciar el servidor y no sustituye Redis/una base de datos en una instalación con varias réplicas.

## Reglas para publicar
- Nunca subir `.env`, claves, archivos de usuarios o medios de prueba privados.
- Habilitar protección de `main`: exigir CI y CodeQL, impedir force-push y borrado, exigir revisión antes de integrar.
- Publicar releases desde tags firmados y conservar los hashes SHA-256.
- Revisar las alertas de Dependabot y CodeQL antes de publicar.


## Controles adicionales de la versión 7.0.0

- La imagen Nginx copia solo recursos estáticos explícitos mediante `server/Dockerfile.web`. No se monta la raíz del repositorio en el contenedor web.
- La API verifica que `ffmpeg` y `ffprobe` existan antes de anunciar exportación MP4.
- `ffprobe` tiene timeout y un límite de salida JSON. El servidor rechaza archivos sin video o fuera de duración antes de transcodificar.
- La salida MP4 tiene tamaño máximo, y el contenedor limita CPU, memoria, concurrencia, sistema de archivos y capacidades Linux.
- La conversión valida al final tanto H.264 como AAC, incluso si el archivo fuente no tenía una pista de audio.

Estos controles no sustituyen autenticación de usuarios, cuotas persistentes, controles antifraude, gestión de incidentes ni un pentest externo. La clave de API no debe habilitarse en un backend público sin esos controles.
