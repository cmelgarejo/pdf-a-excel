# aea2000b-c8eb-4292-9075-6fbd535da763

## Product

Operates domain entities: **Documento, MapeoColumna**.

## User goal

agrega a plan: El criterio de aceptación del XLSX es solo columna_loca y R0:27/4/2026, sin Dosis recomendada. Además: Contexto: El run e6bd6ef8da4f5479 y los cambios en mapeocolumna.py / pdf_service acercaron el resultado, pero el Excel generado al procesar YERBA KCL.pdf todavía no cumple el criterio de producto.

Problema actual

1. Con un único MapeoColumna activo (columna entrada = Conjunto de datos, columna salida = columna_loca, grilla = 4 en el formulario), el XLSX incluye contenido de otras grillas (por ejemplo “Dosis recomendada”) además de la columna mapeada. Solo debería exportarse lo definido por los mapeos activos (o al menos solo la grilla del mapeo), no todas las tablas del PDF en la misma hoja.

2. indice_grilla_pdf: en el formulario el índice es 1-based (grilla 4 = cuarta tabla). El código no debe exigir guardar 3 en BD para que funcione la grilla 4, ni tratar 4 como índice 0-based y quedar fuera de rango (antes eso hacía fallback y volcaba todo el PDF).

3. La lógica de encabezado multi-fila y copia por nombre va bien (ya se obtiene R0:27/4/2026 en columna_loca), pero hay que cerrar la salida del Excel y el contrato del índice de grilla.

Objetivo

Ajustar solo el procesamiento PDF → XLSX (POST /{id}/procesar, pdf_service, aplicar_mapeos_a_grillas o equivalente) para que:

- Con mapeos activos que especifican grilla, el Excel refleje únicamente esas grillas/columnas mapeadas, sin mezclar “Dosis recomendada” ni tablas vacías.
- indice_grilla_pdf signifique lo mismo en UI, API y motor (1-based, alineado al formulario).
- Si un mapeo no puede aplicarse (grilla inexistente, columna no resuelta), devolver error explícito; no volcar silenciosamente todas las grillas.

Criterio de aceptación

Archivo de prueba: YERBA KCL.pdf en uploads. Mapeo activo: grilla 4, entrada Conjunto de datos, salida columna_loca.

El .xlsx resultante debe tener solo (como mínimo):

columna_loca
R0:27/4/2026

Sin filas de otras grillas antes ni después. Opcional: omitir filas de resumen vacías si la última fila no aporta dato.

Probá procesando ese PDF tras el cambio. No modificar CRUD ni endpoints ajenos al procesamiento.

El criterio de aceptación del XLSX es solo columna_loca y R0:27/4/2026, sin Dosis recomendada

14/12/2026, 01:21 p.m.

## Mode

Operate — task completion over expression. Brand lives in precise details.

## Surfaces

- Login
- Entity list + form per domain object

_Written by Nuxflow factory as an Impeccable-compatible PRODUCT.md projection._
