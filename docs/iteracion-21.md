# Iteración 21

- **Run:** `9b08bc299d5fbfec`
- **Fecha:** 2026-12-13T20:48:26
- **Veredicto:** pass
- **Huella:** `784b0bf378a563e0a63a4202978f6fcaa4d348f39f06d163415e6b701a684b74`

## Pedido

ahora dice:

```
Access to fetch at 'http://localhost:8001/api/v1/documentos/1/procesar' from origin 'http://localhost:5175' has been blocked by CORS policy: The value of the 'Access-Control-Allow-Credentials' header in the response is '' which must be 'true' when the request's credentials mode is 'include'.
DocumentoList.jsx:43  POST http://localhost:8001/api/v1/documentos/1/procesar net::ERR_FAILED 401 (Unauthorized)
```
ayuda solucionar

## Plan aprobado

- Inspeccionar la ruta POST de procesamiento y sus dependencias de autenticación para determinar por qué devuelve 401, comparándola con las rutas que responden 200 bajo la misma sesión.
- Reproducir la petición con la sesión autenticada y revisar el status, los headers y los logs del API; confirmar si existe un 307, un 500 o un TypeError además del 401 informado.
- Aplicar únicamente la corrección mínima en la ruta o dependencia responsable del 401. Si la reproducción confirma una excepción, corregir el desajuste concreto entre modelo/schema y ruta indicado por los logs; no modificar CORS ni allow_origins.
- Verificar el procesamiento con una sesión válida y comprobar que las rutas de sesión y listado siguen respondiendo correctamente.

Paths previstos: `app/routers/documento_router.py`, `app/routers/auth_router.py`

## Paths tocados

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
