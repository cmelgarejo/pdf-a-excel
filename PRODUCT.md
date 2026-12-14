# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

Al pulsar "Procesar y descargar Excel" falla Failed to fetch. En consola:

Access to fetch at 'http://localhost:8001/api/v1/documentos/7/procesar' from origin 'http://localhost:5175' has been blocked by CORS policy: The value of the 'Access-Control-Allow-Credentials' header in the response is '' which must be 'true' when the request's credentials mode is 'include'.

Arreglá /procesar: CORS en main.py (allow_credentials=settings.MODO_DESARROLLO solo dev) y el fetch en DocumentoList como documentoApi (headersAuth, sin credentials:include).

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
