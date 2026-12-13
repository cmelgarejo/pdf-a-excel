# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

al guardar Documento falla el upload. Consola:

Access to fetch at 'http://localhost:8001/api/v1/documentos/' (redirected from 'http://localhost:8001/api/v1/documentos') from origin 'http://localhost:5175' has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.
POST http://localhost:8001/api/v1/documentos/ net::ERR_FAILED 500 (Internal Server Error)

No arregles CORS. Revisá logs del API: TypeError nombre_archivo en Documento. Agregá Column nombre_archivo al modelo y trailing slash en frontend/src/api/documentoApi.js.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
