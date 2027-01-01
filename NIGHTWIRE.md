# Nightwire

Versión modificada de [RSCode](https://github.com/rokartur/rscode), de Artur Rok, que a su vez deriva de Visual Studio Code, de Microsoft. Se distribuye bajo Apache-2.0 (`LICENSE.txt`) y conserva el aviso MIT de Microsoft (`NOTICE.txt`). No está afiliada a RSCode ni a Microsoft.

## Cambios respecto a RSCode

- Nombre y carpeta de datos propios: `port/product.json`, `native/crates/app/src/main.rs`, `native/crates/app/src/output/log_levels.rs` y `native/crates/exthost/src/stores/static_registry.rs`.
- Actualizador automático contra los releases de este repo (`updateUrl` en `port/product.json`).
- Instalador propio: identificadores nuevos en `port/tools/windows/code.iss` e imágenes de `design/instalador.py`.
- Publicación sin recompilar: `.github/workflows/nightwire-release.yml` y `port/tools/windows/nightwire-release.ts`.
- Logo propio: `port/AppIcon.ico`, `port/AppIcon.png`, `port/nightwire.svg` y `native/crates/app/src/workbench/letterpress.svg`.
- Empaquetado con el nombre nuevo: `port/tools/windows/package-windows`.
- Compilación para Windows: `.github/workflows/nightwire.yml`.

## Compilar

Todo se compila en GitHub Actions: pestaña **Actions**, flujo **Nightwire**, **Run workflow**. El resultado queda como artefacto `nightwire-win32-x64` durante 7 días.

Para publicarlo, flujo **Nightwire release** con **publish** marcado. La etiqueta la crea el propio release, nunca `git push --tags`.

## Traer cambios de RSCode

```powershell
git pull upstream main
```
