# Iteración 37

- **Run:** `322260711712e831`
- **Fecha:** 2026-12-14T00:01:16
- **Veredicto:** pass
- **Huella:** `63d01b4ff03b0ee7498fe052b9dfd7d71b5c1cbb2201ec746c6305b8b2ac3849`

## Pedido

En POST /documentos/{id}/procesar restaurá la conversión PDF→Excel:
PDFService.convertir_a_xlsx con pdfplumber y openpyxl, resolver ruta con basename bajo UPLOAD_DIR,
y StreamingResponse application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.
No reemplaces el procesamiento por JSON {archivo, ruta}. El FE DocumentoList.jsx espera un blob .xlsx.

## Plan aprobado

- Inspeccionar app/routers/documento_router.py y localizar el handler POST /documentos/{id}/procesar; no modificar los flujos de carga ni MapeoColumna.
- En el handler, tomar nombre_archivo y resolverlo con basename bajo UPLOAD_DIR (/app/uploads), contemplando rutas relativas y absolutas sin cambiar el directorio base requerido.
- Invocar PDFService.convertir_a_xlsx usando pdfplumber para leer el PDF y openpyxl para producir el XLSX; conservar la conversión y no sustituirla por una respuesta JSON.
- Devolver el resultado como StreamingResponse con application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, compatible con el blob .xlsx esperado por DocumentoList.jsx.

Paths previstos: `app/routers/documento_router.py`

## Paths tocados

- `app/routers/documento_router.py`
- `app/services/pdf_service.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
