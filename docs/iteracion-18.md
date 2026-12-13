# Iteración 18

- **Run:** `8e378875075a87a3`
- **Fecha:** 2026-12-13T20:19:33
- **Veredicto:** pass
- **Huella:** `5cc8a52a3d9b512468da8090be1e7c5da40a1357e4624c7e64901b7d519397c2`

## Pedido

POST /api/v1/documentos/{id}/procesar da 404.
Agregá ese endpoint en el router de Documento (el FE ya lo llama).
El handler debe leer el archivo del documento y devolver el Excel.

## Plan aprobado

- Localizar el router de Documento existente y revisar sus patrones para obtener un documento por id, leer su archivo y responder archivos.
- Añadir al router la ruta POST /api/v1/documentos/{id}/procesar, reutilizando los mecanismos existentes para leer el archivo y generar o recuperar el Excel.
- Devolver el Excel como respuesta de archivo y mantener el alcance limitado al comportamiento solicitado.

Paths previstos: `Router existente de Documento (ruta a localizar)`

## Paths tocados

- `app/routers/documento_router.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
