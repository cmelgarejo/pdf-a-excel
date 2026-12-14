# Iteración 39

- **Run:** `09e838edd0324832`
- **Fecha:** 2026-12-14T00:49:36
- **Veredicto:** pass
- **Huella:** `8cf519f4833847d08e075026d4a72d7386f1fd70121efef03748042e5b995aa7`

## Pedido

excelente, pero ahora tenemos un problema al hacer click en "procesar y descargar excel":

```
No se pudo procesar el documento: {"detail":"No se pudo convertir el PDF: Can\u0000dad cannot be used in worksheets."}
```

eso, soluciona

## Plan aprobado

- En el servicio existente de conversión PDF→XLSX, identificar los valores de texto antes de escribir las celdas.
- Eliminar de esos valores los caracteres de control incompatibles con Excel, incluido NUL, sin alterar los demás datos.
- Conservar la lectura del PDF desde nombre_archivo bajo UPLOAD_DIR y la respuesta StreamingResponse con el tipo MIME de XLSX.
- No modificar la subida de documentos, el mapeo de columnas ni el frontend.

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
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
