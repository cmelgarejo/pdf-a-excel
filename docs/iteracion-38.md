# Iteración 38

- **Run:** `d0858332005584d8`
- **Fecha:** 2026-12-14T00:24:34
- **Veredicto:** pass
- **Huella:** `391fbd0ff7e11ab5f14f5eec0906c3f67421f0645a8ea2865f5b549a22c97433`

## Pedido

Al pulsar "Procesar y descargar Excel" falla Failed to fetch. En consola:

Access to fetch at 'http://localhost:8001/api/v1/documentos/7/procesar' from origin 'http://localhost:5175' has been blocked by CORS policy: The value of the 'Access-Control-Allow-Credentials' header in the response is '' which must be 'true' when the request's credentials mode is 'include'.

Arreglá /procesar: CORS en main.py (allow_credentials=settings.MODO_DESARROLLO solo dev) y el fetch en DocumentoList como documentoApi (headersAuth, sin credentials:include).

## Plan aprobado

- En main.py, configurar allow_credentials=settings.MODO_DESARROLLO en el middleware CORS, de modo que las credenciales se permitan solo en desarrollo.
- En frontend/src/components/DocumentoList.jsx, reemplazar el fetch directo de /procesar por la llamada a documentoApi con headersAuth y eliminar credentials:include.
- Comprobar que el cambio no altera el handler de procesamiento ni su respuesta de descarga Excel.

Paths previstos: `main.py`, `frontend/src/components/DocumentoList.jsx`

## Paths tocados

- `main.py`
- `frontend/src/components/DocumentoList.jsx`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
