# Iteración 53

- **Run:** `e6bd6ef8da4f5479`
- **Fecha:** 2026-12-14T12:44:26
- **Veredicto:** pass
- **Huella:** `d18a13ff81b57c556c08c1e0f655afa27470991efe5b92da00f8c31b218ca6e6`

## Pedido

Al procesar un PDF con POST /{id}/procesar, los MapeoColumna activos no están cumpliendo lo que necesito cuando en columna entrada uso el nombre de una columna de la grilla (no solo letra o número). En el Excel de salida a veces aparece el encabezado de columna salida, pero no los valores de la columna origen, o sale contenido de otra grilla del mismo PDF.

Los PDFs que usamos (por ejemplo YERBA KCL.pdf) tienen tablas con filas vacías o de título antes del encabezado, y encabezados en más de una fila (el nombre lógico de la columna queda partido). La grilla correcta la configuro con el índice de grilla en el mapeo; el fallo está en cómo se elige la grilla, cómo se resuelve columna_entrada por nombre y cómo se escriben los datos en el XLSX.

Revisá el flujo completo desde la carga de mapeos hasta el archivo generado (pdf_service y la lógica de mapeo en model/servicio que corresponda) y corregilo para que:

columna_entrada por nombre resuelva de forma fiable contra la grilla extraída (normalización razonable; no tratar un nombre como letras de columna Excel).
Si el encabezado no está solo en la primera fila de la tabla, el parseo lo contemple (encabezado multi-fila o detección de fila de encabezado).
Al procesar con un mapeo activo, el resultado refleje esa grilla y esa columna, no otra tabla del PDF.
Columna salida = mismos datos que la columna origen en cada fila de datos, no solo el título.
Criterio de aceptación (archivo de prueba en uploads: YERBA KCL.pdf):
Con un mapeo activo con índice de grilla apuntando a la tabla de prescripción (la que tiene Conjunto / de datos y el dato R0:27/4/2026), columna entrada = Conjunto de datos (sin comillas en el formulario) y columna salida = columna_loca, el Excel debe tener una columna llamada columna_loca y en la primera fila de datos el valor R0:27/4/2026. No debe quedarse solo “Dosis recomendada” u otro texto de una grilla distinta.

Probá procesando ese PDF con el mapeo configurado así. No modifiques CRUD ni endpoints que no hagan falta para el procesamiento.

## Plan aprobado

- Seguir en app/routers/documento_router.py el POST de procesamiento y verificar cómo obtiene y entrega los mapeos activos.
- Revisar en app/services/mapeocolumna_service.py y app/models/mapeocolumna.py la carga y representación de columna_entrada, columna_salida y numero_grilla; corregir únicamente lo necesario para que los valores lleguen íntegros al pipeline.
- En app/services/pdf_service.py, ajustar la selección de la grilla al índice configurado, resolver nombres contra encabezados normalizados sin interpretarlos como letras de Excel, y contemplar filas previas y encabezados repartidos en más de una fila.
- Asegurar que la escritura del XLSX use los valores de la columna origen para cada fila de datos y columna_salida como encabezado, dentro de la grilla seleccionada.
- Ejecutar el procesamiento de YERBA KCL.pdf con el mapeo de aceptación si el archivo y la configuración están disponibles; verificar columna_loca y su primer valor de datos.

Paths previstos: `app/routers/documento_router.py`, `app/services/mapeocolumna_service.py`, `app/models/mapeocolumna.py`, `app/services/pdf_service.py`

## Paths tocados

- `app/models/mapeocolumna.py`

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
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
