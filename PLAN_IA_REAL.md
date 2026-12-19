# CR Copiloto — arquitectura real en 7.0.0

## Implementado

### Modelo de lenguaje
- Backend Node.js 22 privado: `server/server.js`.
- API Responses con Structured Outputs y JSON Schema. Modelo predeterminado `gpt-6-luna`, configurable mediante `OPENAI_MODEL`.
- La salida contiene actualizaciones de clips existentes, títulos, aspecto, resolución, FPS y mezcla de audio. El backend filtra IDs que no existen y valida escalas/listas permitidas.
- El navegador presenta una propuesta; la aplicación solo cambia la línea de tiempo cuando el usuario confirma.
- Clave `OPENAI_API_KEY` en secreto de servidor; no se embebe en el cliente. El flag `AI_ENABLED=false` mantiene el servicio desactivado hasta configurarlo conscientemente.

### Comprensión de escenas
- El navegador extrae hasta ocho fotogramas JPEG 480×270 de clips visuales, en posiciones muestreadas.
- El modelo describe elementos visibles, acción, ambiente, composición, calidad, continuidad y texto sugerido.
- Solo se envían fotogramas si el usuario acepta el consentimiento y pulsa la acción.
- No reconoce identidades ni infiere atributos sensibles. No analiza todo el video, la pista sonora ni cada fotograma; la descripción es parcial y puede equivocarse.

### Memoria de preferencias
- Guarda solicitudes cuyos planes fueron aplicados o preferencias guardadas de forma explícita.
- Las muestras quedan en localStorage del dispositivo, con borrado desde el panel.
- Recupera cinco ejemplos por coincidencia léxica con la nueva instrucción y los envía como preferencias aprobadas.
- No se sube memoria en segundo plano ni se reentrena/fine-tunea el modelo base.

### Transcripción
- Endpoint de transcripción con límite de 24 MiB.
- El usuario escoge el medio y aprueba el envío.
- En la versión 7.0.0 devuelve texto, no sincronización exacta por palabra, ni subtítulos temporizados o doblaje.

## Flujo de edición por texto

1. El usuario escribe objetivo, estilo y destino.
2. El frontend envía el resumen del proyecto y preferencias locales aprobadas.
3. El modelo genera JSON sujeto a esquema.
4. El backend revisa límites, enumera valores válidos y descarta IDs desconocidos.
5. El cliente hace una segunda validación y muestra resumen, clips y títulos que cambiarán.
6. El usuario pulsa «Revisar y aplicar plan». Se crea un punto de deshacer antes de aplicar.

## Pendiente para una IA de edición más avanzada

- Análisis temporal denso de escenas en ventanas, con muestreo adaptativo y escenas ancla.
- Alineación de texto a marcas temporales precisas para subtítulos, detección de silencios y separación voz/música.
- Herramientas de corte y recorte con evaluación real de continuidad, energía, diálogo y ritmo.
- Un renderizador con decodificación/encode por segmentos y progreso cancelable, evitando depender de `MediaRecorder` en tiempo real para proyectos largos.
- Banco de pruebas curado y evaluaciones de calidad para cada cambio del prompt/modelo.
- Autenticación por usuario, preferencias cifradas y sincronizadas solo con consentimiento, cuotas persistentes y trazabilidad mínima.

## Principios
- Nunca ejecutar código producido por el modelo.
- Nunca permitir operaciones sobre archivos fuera del proyecto.
- Nunca aplicar un plan sin revisión humana en esta etapa.
- No enviar medios automáticamente.
- Toda operación debe ser reversible o indicar claramente los cambios no reversibles.


## Memoria y mejora progresiva

El aprendizaje actual es aprendizaje por preferencias, no entrenamiento del modelo: cada resultado aplicado o aceptado se guarda en el navegador, se filtra a cinco ejemplos relevantes y se añade al contexto de una futura propuesta. El usuario puede borrar estos datos. Para que el historial se conserve entre equipos y varias sesiones, el siguiente paso es una base de datos por cuenta con autenticación, consentimiento, exportación y borrado; no debe enviarse memoria privada de un usuario a otro.

La comprensión visual está limitada a un máximo de ocho fotogramas reducidos por solicitud. El modelo puede sugerir continuidad y orden a partir de esas muestras, pero no revisa todos los fotogramas ni escucha el audio durante el análisis de escena. La transcripción devuelve texto sin alineación temporal de palabras; los subtítulos sincronizados requieren diarización/timestamps, un editor de subtítulos y una revisión humana.

La generación de planes utiliza la Responses API, Structured Outputs y listas permitidas de operaciones. El proveedor recomendado por defecto (`gpt-6-luna`) admite entrada de imágenes y salidas estructuradas; el modelo se puede cambiar por variable de entorno. El proveedor de IA no queda activo hasta configurar el secreto en el backend y superar pruebas con una clave real. La prueba automatizada usa un proveedor simulado, no una llamada real facturable.
