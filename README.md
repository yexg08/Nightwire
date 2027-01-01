<p align="center">
  <img src="port/nightwire.svg" alt="Logo de Nightwire" width="96">
</p>

# Nightwire

Editor de código para Windows con interfaz propia. Es un fork de [RSCode](https://github.com/rokartur/rscode), el port de Visual Studio Code a Rust, y conserva sus ajustes, atajos y extensiones.

## Lo que lo distingue

- Tres temas propios: Nightwire Traza, Traza Noche y Traza Clara.
- Un bus de vistas en lugar de la barra de actividad, con nodos para cambiar de tema y abrir la terminal.
- Una traza que une el archivo del explorador con su pestaña (comando `Nightwire: Toggle Explorer Trace`).
- Pestañas como marcos separados, editor enmarcado y paneles que entran deslizando.
- Iconos de [Heroicons](https://heroicons.com) en las vistas, la ventana y las acciones principales.

El alto contraste y la densidad compacta conservan las formas originales.

## Descargar

Por ahora la aplicación sale de GitHub Actions: abre la última ejecución del flujo **Nightwire** y descarga el artefacto `nightwire-win32-x64`. Es un ZIP que se descomprime y se abre con `nightwire.exe`. El artefacto caduca a los 7 días. El instalador y las actualizaciones automáticas aún no existen.

## Compilar

Todo se compila en GitHub Actions.

```sh
gh workflow run nightwire-check.yml --ref main   # revisión rápida en Linux
gh workflow run nightwire.yml --ref main         # aplicación de Windows, unas 2 horas
```

Los temas se generan con `python design/temas.py` y los iconos con `python design/iconos.py <ruta a node_modules/heroicons>`. La maqueta de la interfaz está en [design/maqueta.html](design/maqueta.html).

Para traer los cambios de RSCode: `git pull upstream main`. La arquitectura del editor se explica en [ARCHITECTURE.md](ARCHITECTURE.md).

## Licencia y créditos

[Apache-2.0](LICENSE.txt). Nightwire es un fork de RSCode, de Artur Rok, que a su vez deriva de Visual Studio Code, de Microsoft (MIT). Parte de los iconos son de Heroicons, de Tailwind Labs (MIT). Los avisos completos están en [NOTICE.txt](NOTICE.txt).

<sub>Sin relación con Microsoft. Visual Studio Code es una marca de Microsoft.</sub>
