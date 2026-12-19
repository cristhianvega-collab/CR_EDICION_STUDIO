# Contribuir a CR_EDICIÒN Studio

1. Crea una rama desde `main`.
2. Conserva el modo local; las funciones remotas deben ser opcionales y consentidas.
3. No incluyas API keys, medios del usuario ni datos personales en pruebas o commits.
4. Ejecuta `python scripts/validate_release.py`, `python scripts/security_audit.py` y `node --check server/server.js`.
5. Para el backend, usa `docker compose up --build` con un `.env` local basado en `.env.example`.
6. Envía un Pull Request con el objetivo, riesgos, pruebas y capturas si cambió la interfaz.

Los cambios que modifiquen operaciones de IA deben mantener allowlists y validación en servidor y cliente. Ningún resultado del modelo puede ejecutar código o alterar archivos fuera del proyecto.
