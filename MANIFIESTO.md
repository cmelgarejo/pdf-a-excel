# aea2000b-c8eb-4292-9075-6fbd535da763

Sistema generado por Nuxflow el 14/12/2026.
Iteración **54** · run `18cbe0783bf5a68b`.

Este archivo es una **proyección** del ledger (`arquitectura.json`).
El diario de fábrica es la fuente de verdad del proceso.

## Resumen

- **Stack:** fastapi-enterprise
- **Entidades:** 2
- **Frontend:** React (Vite), modo Operate

## Cómo levantarlo

```bash
docker compose up -d --build
```

### Documento

| Campo | Tipo |
|---|---|
| `nombre` | str |
| `activo` | str |
| `creado_en` | str |
| `actualizado_en` | str |
| `nombre_archivo` | str |

**Dónde está el código:**

| Capa | Archivo |
|---|---|
| Modelo | `app/models/documento.py` |
| Schema / DTO | `app/schemas/documento.py` |
| Repositorio | `app/repositories/documento_repository.py` |
| Servicio | `app/services/documento_service.py` |
| Router / Controller | `app/routers/documento_router.py` |
| Pantalla lista | `frontend/src/components/DocumentoList.jsx` |
| Pantalla form | `frontend/src/components/DocumentoForm.jsx` |

**Endpoints:**

- `GET /api/v1/documentos/`
- `GET /api/v1/documentos/{id}`
- `POST /api/v1/documentos/`
- `PUT /api/v1/documentos/{id}`
- `DELETE /api/v1/documentos/{id}`

### MapeoColumna

| Campo | Tipo |
|---|---|
| `nombre` | str |
| `columna_entrada` | str |
| `columna_salida` | str |
| `numero_grilla` | str |

**Dónde está el código:**

| Capa | Archivo |
|---|---|
| Modelo | `app/models/mapeocolumna.py` |
| Schema / DTO | `app/schemas/mapeocolumna.py` |
| Repositorio | `app/repositories/mapeocolumna_repository.py` |
| Servicio | `app/services/mapeocolumna_service.py` |
| Router / Controller | `app/routers/mapeocolumna_router.py` |
| Pantalla lista | `frontend/src/components/MapeoColumnaList.jsx` |
| Pantalla form | `frontend/src/components/MapeoColumnaForm.jsx` |

**Endpoints:**

- `GET /api/v1/mapeocolumnas/`
- `GET /api/v1/mapeocolumnas/{id}`
- `POST /api/v1/mapeocolumnas/`
- `PUT /api/v1/mapeocolumnas/{id}`
- `DELETE /api/v1/mapeocolumnas/{id}`

---

_Proyección de fábrica Nuxflow. Se reescribe al documentar cada iteración._