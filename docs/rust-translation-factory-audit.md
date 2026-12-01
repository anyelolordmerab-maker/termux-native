# Auditoría: workflow de traducción Rust

## Conclusión
El workflow `rust-translate.yml` actual **no deja todo el server traducido**. Ejecuta una pasada de `rust-anything go` con un workload HTTP mínimo; no itera las 4418 unidades pendientes.

## Lo que falta
- `app front-door`
- bucle por unidad con `--function`
- `gate` por unidad
- `app wire` tras gate
- `app replay`
- `app shadow`
- `app drift`
- `app lift`

## Inventario real
- 5709 símbolos totales.
- 4418 pendientes.
- 190 endpoints.
- Olas: 1 boot/config 176, 2 sesión/DB/SSE 672, 3 providers 154, 4 tools 143, 5 MCP/plugins 505, 6 web 2768.

## Tiempo
No es cuestión de minutos. Con agente por unidad y gates, el trabajo completo es de días/semanas de ejecución incremental; la rotación de modelos solo evita cuellos de cuota, no hace magia.

## Criterio de éxito
Solo se llama completo cuando:
- fallback rate = 0,
- replay 100%,
- shadow sin diferencias,
- drift limpio,
- `app lift` verde,
- build nativo Termux y validado bajo bionic.
