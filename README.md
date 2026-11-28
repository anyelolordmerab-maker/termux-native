# termux-native

Native aarch64-bionic builds of AI agent CLIs for Termux/Android.

## Releases
- `opencode-vX.Y.Z` — native opencode binary (+ `libopencode-crhandler.so`)
- `toolchain` — shared build inputs (bionic shim, scripts)

## Install (phone)
```
curl -fL -o /tmp/opencode https://github.com/anyelolordmerab-maker/termux-native/releases/download/opencode-vX.Y.Z/opencode
chmod +x /tmp/opencode && mv /tmp/opencode $PREFIX/bin/opencode
```

Builds are compiled in Colab with Bun's `--compile` targeting `bun-linux-arm64-android`.


## Claude Code nativo (Termux)

Toolchain propio en `claude-code-termux/` (vendorizado desde MIT, con atribución).
El repo público **no contiene binarios**: el workflow valida y publica solo reportes.

```bash
git clone --depth 1 https://github.com/anyelolordmerab-maker/termux-native.git ~/termux-native
cd ~/termux-native/claude-code-termux
bash install.sh
```
