"""genera native/crates/app/src/nightwire_icons.rs con Heroicons en lugar de los codicons mas visibles

uso (desde la raiz del repo) con la ruta del paquete heroicons 2.x
    python design/iconos.py <ruta a node_modules/heroicons>
"""
import re
import shutil
import sys
from pathlib import Path

OUTPUT = Path('native/crates/app/src/nightwire_icons.rs')
LICENSE = Path('native/crates/app/src/nightwire_icons.LICENSE')

# heroicon (24 outline) a los ids de codicon que reemplaza (lo que no este aqui sigue siendo codicon)
ICONS = {
    # vistas del bus
    'folder': ['files', 'folder'],
    'magnifying-glass': ['search', 'search-large'],
    'share': ['source-control'],
    'bug-ant': ['debug', 'debug-alt', 'bug'],
    'squares-plus': ['extensions'],
    'beaker': ['beaker'],
    'cog-6-tooth': ['settings-gear', 'gear'],
    'user-circle': ['account'],
    'swatch': ['nightwire-swatch'],
    'command-line': ['terminal'],
    # ventana
    'x-mark': ['close', 'chrome-close', 'dialog-close', 'tree-filter-clear'],
    'minus': ['chrome-minimize', 'remove', 'dash'],
    'stop': ['chrome-maximize'],
    'square-2-stack': ['chrome-restore'],
    'arrows-pointing-out': ['screen-full'],
    'arrows-pointing-in': ['screen-normal'],
    # flechas
    'chevron-down': ['chevron-down', 'tree-item-expanded', 'drop-down-button'],
    'chevron-right': ['chevron-right', 'menu-submenu'],
    'chevron-left': ['chevron-left'],
    'chevron-up': ['chevron-up'],
    'arrow-left': ['arrow-left', 'quick-input-back'],
    'arrow-right': ['arrow-right'],
    'arrow-up': ['arrow-up'],
    'arrow-down': ['arrow-down'],
    # acciones
    'ellipsis-horizontal': ['ellipsis', 'more', 'toolbar-more', 'menubar-more'],
    'bars-3': ['menu'],
    'plus': ['add', 'plus', 'gist-new'],
    'check': ['check', 'menu-selection'],
    'funnel': ['filter', 'list-filter', 'tree-filter-on-type-on'],
    'trash': ['trash'],
    'pencil': ['edit'],
    'arrow-path': ['refresh'],
    'arrow-uturn-left': ['discard'],
    'arrow-uturn-right': ['redo'],
    'document-duplicate': ['copy'],
    'document': ['file'],
    'document-plus': ['new-file'],
    'folder-plus': ['new-folder'],
    'folder-open': ['folder-opened'],
    'view-columns': ['split-horizontal'],
    'list-bullet': ['list-flat', 'list-unordered'],
    'eye': ['eye'],
    'eye-slash': ['eye-closed'],
    'clock': ['history'],
    'play': ['play', 'debug-start', 'run'],
    'arrow-top-right-on-square': ['link-external', 'go-to-file'],
    'link': ['link'],
    'lock-closed': ['lock', 'lock-small'],
    'lock-open': ['unlock'],
    'arrow-down-tray': ['desktop-download'],
    'arrow-right-start-on-rectangle': ['sign-out', 'log-out'],
    'paper-airplane': ['send'],
    # avisos
    'bell': ['bell'],
    'bell-alert': ['bell-dot'],
    'bell-slash': ['bell-slash', 'bell-slash-dot'],
    'exclamation-triangle': ['warning', 'dialog-warning'],
    'x-circle': ['error', 'dialog-error'],
    'information-circle': ['info', 'dialog-info'],
    'question-mark-circle': ['question'],
    'light-bulb': ['lightbulb'],
    'shield-check': ['shield'],
    'sparkles': ['sparkle'],
    # varios
    'book-open': ['book', 'open-preview'],
    'home': ['home'],
    'globe-alt': ['globe'],
    'tag': ['tag'],
    'key': ['key'],
    'envelope': ['mail'],
    'heart': ['heart'],
    'bookmark': ['bookmark'],
    'chat-bubble-left': ['comment'],
    'chat-bubble-left-right': ['comment-discussion'],
    'wrench-screwdriver': ['tools'],
    'server': ['server'],
    'circle-stack': ['database'],
    'cube': ['package'],
    'code-bracket': ['code'],
    'flag': ['flag'],
    'window': ['window', 'empty-window'],
    'briefcase': ['briefcase'],
    'cloud': ['cloud'],
    'cloud-arrow-down': ['cloud-download'],
    'cloud-arrow-up': ['cloud-upload'],
}


def compact(svg):
    svg = re.sub(r' (aria-hidden|data-slot)="[^"]*"', '', svg)
    return re.sub(r'>\s+<', '><', svg.strip())


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    package = Path(sys.argv[1])
    ids = [name for names in ICONS.values() for name in names]
    repeated = sorted({name for name in ids if ids.count(name) > 1})
    if repeated:
        sys.exit(f'ids repetidos {repeated}')

    arms = []
    for heroicon, names in ICONS.items():
        svg = compact((package / '24' / 'outline' / f'{heroicon}.svg').read_text(encoding='utf-8'))
        pattern = ' | '.join(f'"{name}"' for name in names)
        arms.append(f'        {pattern} => br##"{svg}"##,')

    source = '\n'.join([
        '//! nightwire Heroicons (MIT, ver nightwire_icons.LICENSE) en lugar de los codicons mas visibles',
        '//!',
        '//! generado por design/iconos.py (no editar a mano)',
        '',
        '/// el svg que reemplaza al codicon `id` o nada si sigue siendo el de siempre',
        '#[rustfmt::skip]',
        'pub fn svg(id: &str) -> Option<&\'static [u8]> {',
        '    Some(match id {',
        *arms,
        '        _ => return None,',
        '    })',
        '}',
        '',
    ])
    OUTPUT.write_text(source, encoding='utf-8', newline='\n')
    shutil.copyfile(package / 'LICENSE', LICENSE)
    print(f'{len(ids)} ids y {len(ICONS)} iconos')


main()
