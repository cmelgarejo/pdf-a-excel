# Iteración 11

- **Run:** `bef2360087bec271`
- **Fecha:** 2026-12-13T19:35:35
- **Veredicto:** pass
- **Huella:** `a0aa4a70a56256efa4440a0932ae68519b50a72e2172f025d01924f8dc5f56bd`

## Pedido

al guardar Documento falla el upload. Consola:

Access to fetch at 'http://localhost:8001/api/v1/documentos/' (redirected from 'http://localhost:8001/api/v1/documentos') from origin 'http://localhost:5175' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
POST http://localhost:8001/api/v1/documentos/ net::ERR_FAILED 500 (Internal Server Error)

No arregles CORS. Revisá logs del API: TypeError nombre_archivo en Documento. Agregá Column nombre_archivo al modelo y trailing slash en frontend/src/api/documentoApi.js.

## Plan aprobado

- En app/models/documento.py, agregar la Column nombre_archivo al modelo Documento, conservando el estilo y tipo de columna usados por los campos existentes.
- En frontend/src/api/documentoApi.js, cambiar la URL de documentos para que termine en / y evitar la redirección de la solicitud.
- Comprobar que el esquema de la base de datos usada por el API tenga documentos.nombre_archivo; no modificar configuración CORS.

Paths previstos: `app/models/documento.py`, `frontend/src/api/documentoApi.js`

## Paths tocados

- `.`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
