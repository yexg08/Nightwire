# Nightwire

Versión modificada de [RSCode](https://github.com/rokartur/rscode), de Artur Rok, que a su vez deriva de Visual Studio Code, de Microsoft. Se distribuye bajo Apache-2.0 (`LICENSE.txt`) y conserva el aviso MIT de Microsoft (`NOTICE.txt`). No está afiliada a RSCode ni a Microsoft.

## Cambios respecto a RSCode

- Nombre y carpeta de datos propios: `port/product.json`, `native/crates/app/src/main.rs`, `native/crates/app/src/output/log_levels.rs` y `native/crates/exthost/src/stores/static_registry.rs`.
- Actualizador automático desactivado (`port/product.json` sin `updateUrl`).
- Logo propio: `port/AppIcon.ico`, `port/AppIcon.png`, `port/nightwire.svg` y `native/crates/app/src/workbench/letterpress.svg`.
- Empaquetado con el nombre nuevo: `port/tools/windows/package-windows`.
- Compilación para Windows: `.github/workflows/nightwire.yml`.

## Compilar

Todo se compila en GitHub Actions: pestaña **Actions**, flujo **Nightwire**, **Run workflow**. El resultado queda como artefacto `nightwire-win32-x64` durante 7 días.

## Traer cambios de RSCode

```powershell
git pull upstream main
```
