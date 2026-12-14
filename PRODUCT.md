# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

En POST /documentos/{id}/procesar restaurá la conversión PDF→Excel:
PDFService.convertir_a_xlsx con pdfplumber y openpyxl, resolver ruta con basename bajo UPLOAD_DIR,
y StreamingResponse application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.
No reemplaces el procesamiento por JSON {archivo, ruta}. El FE DocumentoList.jsx espera un blob .xlsx.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
