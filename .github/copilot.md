# Spotea - Estado verificado y siguiente ruta

## Estado actual del proyecto (verificado el 13/07/2026)

### Qué está implementado hoy
- Backend Flask mínimo con una API REST que sirve también el frontend estático.
- Modelo de dominio básico:
  - `Group`: nombre + código único + fecha de creación.
  - `Spoteo`: nombre + descripción + relación con el grupo.
- Endpoints ya funcionando:
  - `GET /api/health` → devuelve `{"status": "ok", "message": "Spotea backend is running"}`.
  - `POST /api/groups` → crea un grupo con código aleatorio.
  - `GET /api/groups/<code>` → obtiene un grupo y su lista de spoteos.
  - `GET /api/groups/<code>/spoteos` → lista spoteos de un grupo.
  - `POST /api/groups/<code>/spoteos` → crea un spoteo dentro del grupo.
- El frontend móvil en [frontend/index.html](../frontend/index.html) comunica con esa API usando [frontend/app.js](../frontend/app.js).
- La base de datos de desarrollo está en SQLite y se crea automáticamente al arrancar la aplicación.

### Evidencia verificada
- Las pruebas unitarias pasan con 3/3 casos OK:
  - `test_health_route_returns_status`
  - `test_create_and_retrieve_group`
  - `test_create_spoteo_in_group`
- El backend responde en vivo en `http://127.0.0.1:5000`.
- La ruta raíz devuelve HTML del frontend estático.

### Archivos clave para seguir trabajando
- [backend/app/__init__.py](../backend/app/__init__.py)
- [backend/app/routes/main.py](../backend/app/routes/main.py)
- [backend/app/db.py](../backend/app/db.py)
- [backend/app/models/group.py](../backend/app/models/group.py)
- [backend/app/models/spoteo.py](../backend/app/models/spoteo.py)
- [backend/tests/test_main.py](../backend/tests/test_main.py)
- [frontend/app.js](../frontend/app.js)

## Qué NO está implementado todavía
Esto es importante porque el estado “funcional” es MVP, no la versión completa del producto descrito en la idea original.

- Autenticación de usuarios real.
- Subida de fotos desde la cámara o almacenamiento del navegador.
- Reconocimiento de imágenes.
- Leaderboard/puntuación por grupo.
- Rachas, votos o validación colaborativa de fotos.
- PostgreSQL de producción, WSGI y despliegue real.
- Integración con DigitalOcean Spaces o cualquier almacenamiento externo.

## Avisos técnicos observados
- Hay un `DeprecationWarning` de SQLAlchemy al usar `datetime.utcnow()`; conviene cambiarlo a `datetime.now(timezone.utc)` para evitar ruido y preparar el proyecto para futuras versiones.
- La ejecución de tests deja un `ResourceWarning` de conexión SQLite sin cerrar. No bloquea la app, pero sí es una señal de limpieza del manejo de sesiones.

## Por dónde continuar ahora mismo
1. Consolidar el MVP actual:
   - crear grupo
   - unirse por código
   - crear spoteos
2. Definir el siguiente modelo de dominio real:
   - usuarios
   - permisos por grupo
   - asociación de fotos a spoteos
3. Implementar la capa media que falta:
   - upload de imágenes
   - almacenamiento de medios
   - lista de puntos / ranking
4. Preparar infraestructura de producción:
   - variables de entorno
   - PostgreSQL
   - servidor WSGI gunicorn/uwsgi

## Comandos de ejecución verificados
- Backend local (mismo equipo):
  - `cd /home/juande/spotea/backend && /home/juande/spotea/backend/venv/bin/python backend.py`
- Backend para pruebas desde el móvil en la red local:
  - `cd /home/juande/spotea/backend && HOST=0.0.0.0 PORT=5000 /home/juande/spotea/backend/venv/bin/python backend.py`
- Validación rápida del estado:
  - `curl -s http://127.0.0.1:5000/api/health`
  - `curl -s http://192.168.1.126:5000/api/health`

## Resumen corto para seguir
El proyecto ya tiene un MVP funcional de grupos y spoteos, con tests que pasan y un backend levantado en local. El siguiente paso lógico no es “replantear la app”, sino continuar con la capa de usuarios + multimedia para llegar a la versión completa del concepto original.