# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

Error openpyxl «cannot be used in worksheets» al procesar PDF. Editá SOLO app/services/pdf_service.py: sanitizar strings (quitar chr de control, especialmente \x00) antes de escribir celdas en convertir_a_xlsx. Restaurá POST /procesar para usar PDFService.convertir_a_xlsx + StreamingResponse como antes; no uses convertir_pdf_a_excel ni monkeypatch de Cell.check_string.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
