// Deterministic API test double. Used only by test_backend_smoke.py; never used in production.
const nativeFetch = global.fetch.bind(global);
global.fetch = async (resource, options = {}) => {
  const url = String(resource);
  if (url.includes('api.openai.com/v1/responses')) {
    const request = JSON.parse(options.body || '{}');
    if (options.headers?.Authorization !== 'Bearer test-key') return new Response(JSON.stringify({ error: { message: 'Bad test key' } }), { status: 401 });
    if (request.store !== false || request.text?.format?.type !== 'json_schema' || request.text?.format?.strict !== true) {
      return new Response(JSON.stringify({ error: { message: 'Structured output options missing' } }), { status: 400 });
    }
    const name = request.text.format.name;
    const value = name === 'cr_scene_analysis' ? {
      overview: 'Escena de prueba: una imagen fija con fondo azul.',
      scenes: [{ clip_id: 'clip_test', timeline_time: 0.5, source_time: 0.5, description: 'Imagen de prueba con fondo azul', visible_elements: ['fondo azul'], action: 'imagen fija', mood: 'calmo', composition: 'plano general', quality_note: 'se ve nítida', continuity_note: 'mantiene el mismo tono', suggested_text: 'Mi historia' }]
    } : {
      summary: 'Edición de prueba generada por modelo simulado.', rationale: 'Respuesta de integración automatizada.',
      clip_updates: [{ clip_id: 'clip_test', start: 0, duration: 2, effect: 'cinema', animation: 'zoomIn', transition: 'fade', fade_in: 0.3, fade_out: 0.4, volume: 0.8, muted: false }],
      titles: [{ text: 'Una historia nueva', start: 0, duration: 2.5, font_size: 46, color: '#ffffff', y: 0.5 }],
      project: { aspect: '9:16', resolution: 720, fps: 30 },
      audio_mix: { enabled: true, music_volume: 0.22, original_volume: 0.9, fade_in: 0.8, fade_out: 1 }
    };
    return new Response(JSON.stringify({ status: 'completed', output_text: JSON.stringify(value) }), { status: 200, headers: { 'Content-Type': 'application/json' } });
  }
  if (url.includes('api.openai.com/v1/audio/transcriptions')) {
    if (options.headers?.Authorization !== 'Bearer test-key') return new Response(JSON.stringify({ error: { message: 'Bad test key' } }), { status: 401 });
    return new Response(JSON.stringify({ text: 'Transcripción simulada para la prueba.' }), { status: 200, headers: { 'Content-Type': 'application/json' } });
  }
  return nativeFetch(resource, options);
};
