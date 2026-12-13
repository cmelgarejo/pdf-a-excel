# Iteración 10

- **Run:** `82187a477c322ed0`
- **Fecha:** 2026-12-13T19:03:30
- **Veredicto:** pass
- **Huella:** `5fff2a705766e0faf10732f4d7cd7fd27e03772d20b955dfed5e62775de74bde`

## Pedido

al guardar Documento falla el upload. Consola:

Access to fetch at 'http://localhost:8001/api/v1/documentos/' (redirected from 'http://localhost:8001/api/v1/documentos') from origin 'http://localhost:5175' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
POST http://localhost:8001/api/v1/documentos/ net::ERR_FAILED 500 (Internal Server Error)

No arregles CORS. Revisá logs del API: TypeError nombre_archivo en Documento. Agregá Column nombre_archivo al modelo y trailing slash en frontend/src/api/documentoApi.js.

## Plan aprobado

- Agregar una Column nombre_archivo al modelo existente Documento en app/models/documento.py, compatible con el valor que recibe al crear el documento.
- Actualizar la URL de documentos en frontend/src/api/documentoApi.js para que termine en trailing slash.
- Mantener intacta la configuración de CORS.

Paths previstos: `app/models/documento.py`, `frontend/src/api/documentoApi.js`

## Paths tocados

- `app/models/documento.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
