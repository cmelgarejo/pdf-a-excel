# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

Quiero mejorar cómo elegimos la grilla al procesar un PDF.

Contexto: en YERBA KCL.pdf hay dos grillas chicas arriba a la izquierda; necesito usar la segunda (la de abajo), no la primera. El mapa grande coloreado y la tabla de reporte no son grillas seleccionables.

Hoy el flujo usa un índice de grilla (numero_grilla / indice_grilla_pdf) y pdfplumber extract_tables en app/services/pdf_service.py. Revisá ese service, documento_router (procesar) y el formulario de MapeoColumna si hace falta en UI.

Objetivo:
- Poder seleccionar de forma fiable la 2.ª grilla (índice 2 está bien si el orden es estable; mejor si podés usar posición en la página para no confundir grillas con otras tablas).
- No romper PDFs donde solo hay una grilla.

Si tenés el PDF de muestra en uploads, probá procesar con numero_grilla=2 y dejá el cambio en código (no solo documentación). Si no podés probar sin el archivo, decime qué falta subir.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
