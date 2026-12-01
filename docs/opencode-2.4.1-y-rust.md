# OpenCode 2.4.1 nativo en Termux y port a Rust

## Estado real
- Binario nativo publicado: `opencode-v2.4.1` (Bun + OpenTUI 0.9.4 + natives bionic integrados, validado en qemu/bionic).
- Aislamiento: `oc241-aislado` / `opencode241`, sin tocar `opencode 2.0.31`.
- Inventario del fuente real `v2.4.1` publicado: `opencode-rs-inventory-v2.4.1`.
- Repo público del port Rust: `anyelolordmerab-maker/opencode-rs-termux`, con `rust/` (cli-rs completo) y `reference/` (TS + OpenTUI).

## Hallazgo clave
El MD de Sonnet 5.5 es útil pero está desactualizado: en `v2.4.1` no existen `packages/opencode/src` ni `openapi.json`. Las rutas son Effect HttpApi en `packages/core/src` y `packages/server/src`.

## Viabilidad del port
- `cli`/`tui` en Rust ya existen en upstream (`packages/cli-rs`).
- `server` en Rust **no existe**; hay que portarlo desde TS (~16k líneas en `packages/server/src`, más contrato en `packages/core/src`).
- Para binario 100% Rust y autocontenido: integrar servidor Rust en el mismo ejecutable; mientras tanto, `opencode-native` habla con el servidor TS embebido.

## Próximos hitos
1. Fase A: compilar `opencode-native` (cli-rs) para `aarch64-linux-android24` con `libopentui.a` 0.9.7.
2. Fase B: servidor Rust mínimo (HTTP + DB + protocol) con paridad creciente.
3. Fase C: single-binary con cli+tui+server y release `.tar.zst`+`.sha256`.

## Roadmap del servidor Rust
Generado en GitHub: `https://github.com/anyelolordmerab-maker/opencode-rs-termux/blob/main/rust/SERVER-ROADMAP.md`.
Inventario: 5709 funciones / 190 endpoints / olas 0-7 con gates de replay y lift final.
