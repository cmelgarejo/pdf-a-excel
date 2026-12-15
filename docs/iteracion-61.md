# Iteración 61

- **Run:** `6744e8b2b71c50f6`
- **Fecha:** 2026-12-15T16:06:29
- **Veredicto:** pass
- **Huella:** `db09aec45d722f008add10d1d97c4593ff0f5f9b14164e402bce7096cc197d08`

## Pedido

quiero poner un pequeño modelo de ia integrado para poder parsear mejor las grillas de los PDF, en el caso del PDF adjunto (YERBA KCL) las grillas estan malformadas para ser detectadas programaticamente, por lo cual necesito que podamos usar un LLM para que extraigamos las grillas de manera mas visual y luego pasar la libreria PDF con las instrucciones generadas por  LLM para realmente detectar la grilla.
Para iniciar podemos tener opciones de conector de openai (api key, usando openai conenctor, en su propia pestaña al nivel de las entidades documentos y mapeo de columnas)  para uso de llm para pasar con un prompt para obtener una estructura ordenada de instrucciones para la libreria y parsear la grilla.

## Plan aprobado

- Agregar en la interfaz una pestaña de conector OpenAI junto a las pestañas existentes de Documento y MapeoColumna, con una opción para configurar la API key.
- Integrar en el flujo de procesamiento PDF el uso del conector para generar instrucciones estructuradas de extracción de grillas y utilizar esas instrucciones en el parser existente.
- Verificar el flujo con el PDF YERBA KCL si está disponible, comprobando la extracción de grillas mediante instrucciones generadas por el LLM.
- Después del cambio, constatar cada ítem en checks del plan (evidencia en summary de implement, verify o review).

Paths previstos: `frontend/src/App.jsx`, `app/services/pdf_service.py`, `app/routers/documento_router.py`

## Paths tocados

- `app/services/pdf_service.py`
- `app/routers/documento_router.py`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
