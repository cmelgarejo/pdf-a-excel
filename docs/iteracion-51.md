# Iteración 51

- **Run:** `46176df4a0c93733`
- **Fecha:** 2026-12-14T02:20:08
- **Veredicto:** pass
- **Huella:** `0e613aef8a3b6fec1331c0d1120f6eac2511a2ac258d4b6f4568284233c1d220`

## Pedido

este es el pdf de input, mejoremos el parseo de grilla, hay una primero lo que se ve en el mensaje anterior, la que quiero es la que esta abajo, modifica para que podamos seleccionar esa segunda grilla, usar el indice de grillas en un pdf es lo mejor? hay mejor forma?

[Contexto de captura]: El PDF “YERBA KCL.pdf” muestra dos mapas de grilla en la parte superior izquierda; la segunda grilla, debajo de la primera, es la que se quiere seleccionar. La página contiene además un mapa de aplicación coloreado y su leyenda, junto con una tabla de reporte; el mapa grande no parece ser una grilla seleccionable del PDF. Mejorá el parseo para detectar y permitir elegir ambas grillas, incluida la segunda, en lugar de depender de un índice fijo. Si el PDF expone las grillas como elementos vectoriales o capas, identificarlas por su contenido y posición sería más robusto que usar solo el índice.

## Plan aprobado

- Localizar en el router de documentos el parseo actual de PDF y en el router de mapeo el uso del selector o índice de grilla; conservar el flujo y los datos existentes.
- Modificar la detección para identificar candidatos de grilla por sus elementos vectoriales o capas y geometría; considerar la posición en la página como criterio adicional cuando el contenido lo permita.
- Exponer los candidatos detectados para que se pueda seleccionar cualquiera de las dos grillas, incluida la que aparece debajo de la primera, sin asignar significado fijo a un índice.
- Mantener la selección compatible con PDFs donde no puedan identificarse grillas por contenido vectorial o capas, sin clasificar como grilla el mapa grande de aplicación.
- Validar el comportamiento con YERBA KCL.pdf y confirmar que ambas grillas pueden seleccionarse.

Paths previstos: `app/routers/documento_router.py`, `app/routers/mapeocolumna_router.py`

## Paths tocados

- `.`

## Skills cargados

| Skill | SHA-256 |
|---|---|
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
| `caveman` | `f9c83a2b20fc…` |
| `impeccable` | `e48a64f239f8…` |
| `pstack` | `b65ac2aa526d…` |
| `pstack` | `b65ac2aa526d…` |
