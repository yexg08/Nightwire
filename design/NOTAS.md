# Maqueta de la interfaz de Nightwire

`maqueta.html` se abre directamente en el navegador (necesita internet para cargar Tailwind).

## La idea

El icono es una traza de circuito con dos nodos. La interfaz usa eso como estructura:

- **Bus**: una línea con nodos reemplaza la barra de actividad y se ilumina hasta la vista abierta.
- **Traza**: una línea conecta el archivo del explorador con su pestaña y se vuelve a trazar al cambiar de archivo.
- **Nodos**: marcan la línea actual, el origen y el destino de la traza.

## Cómo se pasaría a Rust

| Parte | Dónde | Costo |
| --- | --- | --- |
| Colores (3 temas) | JSON de tema en `extensions/rscode-theme` (`editor.background`, `sideBar.background`, `focusBorder`, `tab.activeBorder`, `tab.activeBackground`, `editorLineNumber.foreground`, `tokenColors`) | Bajo |
| Formas (bus, pestañas, editor redondeado, barra inferior) | `native/crates/app/src/workbench/layout.rs`, `part_grid.rs` y la vista de cada parte | Medio |
| Traza | Vista nueva que pinta con `PathBuilder` sobre el área de trabajo | Alto (necesita la posición de la fila y de la pestaña) |

## Movimiento

Todo usa la curva `ease_out_quint` que GPUI ya trae y debe respetar `workbench.reduceMotion`.

| Momento | Duración | Qué se anima |
| --- | --- | --- |
| La traza se dibuja al abrir un archivo | 420 ms | Longitud del trazo |
| Cajones: barra lateral, terminal y paleta | 240 a 300 ms | Ancho, alto y opacidad (la luz del bus acompaña) |
| Logo de la pantalla vacía | 900 ms | Longitud del trazo |

## Límites del motor

- El desenfoque de fondo solo existe en macOS y los degradados admiten solo dos colores. La maqueta no usa ninguno de los dos.
- No hay transiciones automáticas como en CSS: cada animación se escribe a mano. Los cambios al pasar el mouse serían instantáneos.
- La maqueta usa Heroicons y la app trae codicons. Cambiar los iconos en la app es un trabajo aparte.
