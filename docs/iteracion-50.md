# Iteración 50

- **Run:** `686c8b1e87f56a96`
- **Fecha:** 2026-12-14T02:15:12
- **Veredicto:** pass
- **Huella:** `d43ef62a7272e29a76a0aa34f9c2e178457f68a7153b99ea9f01feb36a8e5ae4`

## Pedido

no guarda el valor de indice de grilla cuando pongo guardar, porfa verifica que sucede y haz solucion

## Plan aprobado

- Inspeccionar `frontend/src/App.jsx` y el flujo de MapeoColumna que importa; localizar el formulario existente y la llamada que ejecuta guardar.
- Seguir `numero_grilla` desde el control de entrada hasta el payload y contrastarlo con el manejo de MapeoColumna en `app/routers/mapeocolumna_router.py`, según los archivos autorizados para rutas.
- Aplicar el parche mínimo en el punto donde se omite o descarta `numero_grilla`, conservando el flujo existente de creación/actualización.
- Comprobar que guardar y volver a consultar el mapeo conserva el valor ingresado.

Paths previstos: `frontend/src/App.jsx`

## Paths tocados

- `frontend/src/components/MapeoColumnaForm.jsx`
- `frontend/src/components/MapeoColumnaList.jsx`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
