# Iteración 48

- **Run:** `395e2e10662e787f`
- **Fecha:** 2026-12-14T02:11:24
- **Veredicto:** pass
- **Huella:** `f0d0f8284c716c0b488d3d348650b44910917497bcf5dbbed000edb3c8f85ae6`

## Pedido

observa el log de docker de nuevo al trtar de editar un mapeo da error

## Plan aprobado

- Revisar el router existente de MapeoColumna y ubicar el flujo que carga el mapeo al editarlo.
- Añadir en ese flujo una comprobación compatible con PostgreSQL que cree `indice_grilla_pdf` solo si falta, antes de la consulta ORM que falla.
- Verificar la edición de un mapeo con la columna ausente y con la columna ya existente, confirmando que no se producen errores en los logs.

Paths previstos: `app/routers/mapeocolumna_router.py`

## Paths tocados

- `app/routers/mapeocolumna_router.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
