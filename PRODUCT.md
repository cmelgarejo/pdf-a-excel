# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

Al procesar un documento (POST /{id}/procesar), quiero usar el índice de grilla del MapeoColumna.

En documento_router: leer indice_grilla_pdf / numero_grilla del mapeo del documento y pasarlo a PDFService.convertir_a_xlsx.

En pdf_service: usar ese índice (1-based) para elegir la grilla correcta al parsear el PDF.

Revisá app/routers/documento_router.py y app/services/pdf_service.py.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
