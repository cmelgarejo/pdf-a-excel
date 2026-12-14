# Iteración 45

- **Run:** `3478169d20365448`
- **Fecha:** 2026-12-14T02:52:22
- **Veredicto:** pass
- **Huella:** `d152eaf52dd62bde19daeb695ea2d36db28d67061ce01a310794a9ac5320b34d`

## Pedido

Quiero mejorar cómo elegimos la grilla al procesar un PDF.

Contexto: en YERBA KCL.pdf hay dos grillas chicas arriba a la izquierda; necesito usar la segunda (la de abajo), no la primera. El mapa grande coloreado y la tabla de reporte no son grillas seleccionables.

Hoy el flujo usa un índice de grilla (numero_grilla / indice_grilla_pdf) y pdfplumber extract_tables en app/services/pdf_service.py. Revisá ese service, documento_router (procesar) y el formulario de MapeoColumna si hace falta en UI.

Objetivo:
- Poder seleccionar de forma fiable la 2.ª grilla (índice 2 está bien si el orden es estable; mejor si podés usar posición en la página para no confundir grillas con otras tablas).
- No romper PDFs donde solo hay una grilla.

Si tenés el PDF de muestra en uploads, probá procesar con numero_grilla=2 y dejá el cambio en código (no solo documentación). Si no podés probar sin el archivo, decime qué falta subir.

## Plan aprobado

- Revisar cómo PDFService usa pdfplumber.extract_tables y cómo documento_router pasa numero_grilla/indice_grilla_pdf al endpoint de procesamiento.
- Implementar en el servicio la selección de la grilla indicada por índice, manteniendo la primera como comportamiento compatible para documentos con una sola grilla; evaluar las tablas por su posición en la página para evitar seleccionar el mapa coloreado o la tabla de reporte.
- Ajustar en documento_router únicamente el paso del selector al servicio, conservando la lectura del archivo desde UPLOAD_DIR, la conversión PDF→Excel y la respuesta XLSX.
- Revisar MapeoColumnaForm solo si el formulario actual impide configurar numero_grilla=2; modificarlo únicamente si hace falta para exponer esa selección.
- Si YERBA KCL.pdf está en uploads, procesarlo con numero_grilla=2 y comprobar que se usa la grilla inferior; si no está, indicar que hace falta subir ese PDF.

Paths previstos: `app/services/pdf_service.py`, `app/routers/documento_router.py`

## Paths tocados

- `app/services/pdf_service.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
