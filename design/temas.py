"""genera los tres temas de nightwire a partir de Cursor Dark (correr desde la raiz del repo)"""
import json
import re
from collections import OrderedDict
from pathlib import Path

FOLDER = Path('extensions/rscode-theme')


def load(path):
    text = path.read_text(encoding='utf-8')
    text = re.sub(r'(?m)^\s*//.*$', '', text)
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', text))


def split(color):
    value = color.lstrip('#')
    if len(value) in (3, 4):
        value = ''.join(c * 2 for c in value)
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4)), value[6:]


def join(rgb, alpha=''):
    return '#' + ''.join(f'{c:02x}' for c in rgb) + alpha.lower()


def luminance(rgb):
    linear = [c / 255 for c in rgb]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in linear]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)


PALETTES = {
    'traza': {
        'label': 'Nightwire Traza', 'ui': 'vs-dark',
        'void': '#000000', 'surface': '#0c0a14', 'raised': '#19142e', 'line': '#282142', 'hover': '#161129',
        'ink': '#e8e4f6', 'muted': '#a29cbe', 'faint': '#86809f', 'wire': '#9d7cff', 'wirehi': '#b39aff',
        'node': '#ffffff', 'onwire': '#000000',
        'key': '#a98cff', 'fn': '#ffffff', 'type': '#cbbbff', 'str': '#86d3ff', 'num': '#f2a9ff',
        'com': '#837da6', 'prop': '#b9c4ff', 'self': '#ff9db0', 'soft': '#d6d1ea',
        'ok': '#7ce3b0', 'warn': '#ffcf7a', 'bad': '#ff7a90',
        'ramp': [(0x00, '#000000'), (0x0a, '#000000'), (0x0f, '#07060d'), (0x17, '#0c0a14'), (0x26, '#19142e'),
                 (0x34, '#282142'), (0x40, '#332a55'), (0x5b, '#4a3f78'), (0x9a, '#a29cbe'), (0xcc, '#cfc9e6'),
                 (0xe4, '#e8e4f6'), (0xff, '#ffffff')],
    },
    'noche': {
        'label': 'Nightwire Traza Noche', 'ui': 'vs-dark',
        'void': '#0b0718', 'surface': '#150f2a', 'raised': '#241a47', 'line': '#352a60', 'hover': '#1f173d',
        'ink': '#eeeaff', 'muted': '#b0a8d6', 'faint': '#8b83b4', 'wire': '#ad91ff', 'wirehi': '#c3adff',
        'node': '#ffffff', 'onwire': '#0b0718',
        'key': '#bca6ff', 'fn': '#ffffff', 'type': '#d9ccff', 'str': '#8fdcff', 'num': '#f7b6ff',
        'com': '#948cbc', 'prop': '#c4ceff', 'self': '#ffa9ba', 'soft': '#ded9f4',
        'ok': '#86eabb', 'warn': '#ffd68c', 'bad': '#ff8ea1',
        'ramp': [(0x00, '#070410'), (0x0a, '#0b0718'), (0x0f, '#100b22'), (0x17, '#150f2a'), (0x26, '#241a47'),
                 (0x34, '#352a60'), (0x40, '#413473'), (0x5b, '#5a4a94'), (0x9a, '#b0a8d6'), (0xcc, '#d8d2f2'),
                 (0xe4, '#eeeaff'), (0xff, '#ffffff')],
    },
    'clara': {
        'label': 'Nightwire Traza Clara', 'ui': 'vs',
        'void': '#ffffff', 'surface': '#f4f1ff', 'raised': '#e8e1ff', 'line': '#d8cff8', 'hover': '#eee9ff',
        'ink': '#15101f', 'muted': '#554d73', 'faint': '#625b86', 'wire': '#6c43e0', 'wirehi': '#5a32cc',
        'node': '#15101f', 'onwire': '#ffffff',
        'key': '#5b2fd6', 'fn': '#15101f', 'type': '#6d3fc0', 'str': '#0a5c8c', 'num': '#9a1f8f',
        'com': '#625b86', 'prop': '#3b3fb5', 'self': '#a3224a', 'soft': '#2e2645',
        'ok': '#0b6b45', 'warn': '#855300', 'bad': '#b3143b',
        'ramp': [(0x00, '#ffffff'), (0x0a, '#ffffff'), (0x0f, '#f8f7ff'), (0x17, '#f4f1ff'), (0x26, '#e8e1ff'),
                 (0x34, '#d8cff8'), (0x40, '#cbc0f5'), (0x5b, '#a99be6'), (0x9a, '#625b86'), (0xcc, '#2e2645'),
                 (0xe4, '#15101f'), (0xff, '#000000')],
    },
}


def ramp(palette, value):
    points = palette['ramp']
    for (low, a), (high, b) in zip(points, points[1:]):
        if low <= value <= high:
            t = 0 if high == low else (value - low) / (high - low)
            return tuple(round(x + (y - x) * t) for x, y in zip(split(a)[0], split(b)[0]))
    return split(points[-1][1])[0]


def readable(rgb, ground):
    """oscurece un color hasta que se lea sobre el fondo claro"""
    while contrast(rgb, ground) < 4.7:
        rgb = tuple(int(c * 0.92) for c in rgb)
    return rgb


def remap(palette, key, color):
    rgb, alpha = split(color)
    light = palette['ui'] == 'vs'
    # las sombras siguen siendo negras en todos los temas
    if rgb == (0, 0, 0) and alpha:
        return join(rgb, alpha)
    if max(rgb) - min(rgb) < 12:
        return join(ramp(palette, sum(rgb) // 3), alpha)
    blue = rgb[2] > 200 and rgb[0] < 180 and rgb[1] < 210
    if blue and not key.startswith('terminal.ansi'):
        return join(split(palette['wire'])[0], alpha)
    if light and not alpha:
        return join(readable(rgb, split(palette['void'])[0]))
    return join(rgb, alpha)


def chrome(p):
    void, surface, raised, line = p['void'], p['surface'], p['raised'], p['line']
    ink, muted, faint, wire, onwire, node = p['ink'], p['muted'], p['faint'], p['wire'], p['onwire'], p['node']
    none = '#00000000'
    # lista y no dict porque dos tonos pueden valer el mismo color
    groups = [
        (void, ['editor.background', 'editorGutter.background', 'sideBar.background', 'sideBarSectionHeader.background',
               'sideBarTitle.background', 'activityBar.background', 'modernActivityBar.background',
               'modernActivityBar.inactiveBackground', 'modernSideBar.background', 'titleBar.activeBackground',
               'titleBar.inactiveBackground', 'statusBar.background', 'statusBar.noFolderBackground',
               'modernUI.shellBackground', 'modernUI.inactiveShellBackground', 'surface.background', 'panel.background',
               'terminal.background', 'editorGroupHeader.tabsBackground', 'editorGroupHeader.noTabsBackground',
               'tab.inactiveBackground', 'modernEditorTab.inactiveBackground', 'breadcrumb.background']),
        (surface, ['commandCenter.background', 'quickInput.background', 'editorWidget.background', 'menu.background',
                  'dropdown.background', 'input.background', 'notifications.background', 'editorHoverWidget.background',
                  'editorSuggestWidget.background', 'peekViewResult.background']),
        (p['hover'], ['list.hoverBackground', 'modernEditorTab.hoverBackground', 'modernTab.hoverBackground',
                     'tab.hoverBackground']),
        (raised, ['tab.activeBackground', 'modernEditorTab.activeBackground', 'modernEditorTab.activeHoverBackground',
                 'modernTab.activeBackground', 'list.activeSelectionBackground', 'list.inactiveSelectionBackground',
                 'editorSuggestWidget.selectedBackground', 'modernActivityBarItem.hoverBackground',
                 'menu.selectionBackground', 'commandCenter.activeBackground', 'toolbar.hoverBackground']),
        (line, ['activityBar.border', 'sideBar.border', 'modernSideBar.border', 'panel.border', 'modernPanel.border',
               'surface.border', 'titleBar.border', 'statusBar.border', 'editorGroup.border', 'commandCenter.border',
               'input.border', 'widget.border', 'menu.border', 'dropdown.border', 'sideBarSectionHeader.border']),
        (wire, ['focusBorder', 'editorCursor.foreground', 'tab.activeBorderTop', 'panelTitle.activeBorder',
               'modernActivityBarItem.activeBackground', 'button.background', 'badge.background',
               'progressBar.background', 'commandCenter.activeBorder', 'sash.hoverBorder', 'textLink.foreground',
               'textLink.activeForeground', 'pickerGroup.foreground', 'quickInputList.focusBackground',
               'list.focusOutline', 'list.highlightForeground', 'statusBar.debuggingBackground',
               'inputOption.activeBorder', 'notificationLink.foreground']),
        (onwire, ['modernActivityBarItem.activeForeground', 'button.foreground', 'badge.foreground',
                 'quickInputList.focusForeground', 'quickInputList.focusIconForeground',
                 'list.focusHighlightForeground', 'statusBar.debuggingForeground', 'activityBarBadge.foreground']),
        (ink, ['foreground', 'editor.foreground', 'activityBar.foreground', 'sideBar.foreground',
              'titleBar.activeForeground', 'tab.activeForeground', 'modernEditorTab.activeForeground',
              'modernTab.activeForeground', 'list.activeSelectionForeground', 'commandCenter.activeForeground',
              'modernActivityBarItem.hoverForeground', 'editorLineNumber.activeForeground', 'quickInput.foreground',
              'sideBarTitle.foreground', 'menu.foreground', 'input.foreground', 'sideBarSectionHeader.foreground']),
        (muted, ['activityBar.inactiveForeground', 'descriptionForeground', 'tab.inactiveForeground',
                'titleBar.inactiveForeground', 'statusBar.foreground', 'commandCenter.foreground',
                'breadcrumb.foreground', 'panelTitle.inactiveForeground', 'statusBarItem.remoteForeground']),
        (faint, ['editorLineNumber.foreground', 'input.placeholderForeground', 'disabledForeground']),
        (node, ['activityBarBadge.background']),
        (none, ['modernActivityBar.border', 'contrastBorder']),
    ]
    colors = {key: color for color, keys in groups for key in keys if key != 'contrastBorder'}
    colors.update({
        'button.hoverBackground': p['wirehi'],
        'menu.selectionForeground': ink,
        'editor.selectionBackground': wire + '55',
        'editor.inactiveSelectionBackground': wire + '30',
        'editor.lineHighlightBackground': raised + '80',
        # el punto verde de la barra inferior cuando no hay problemas
        'testing.iconPassed': p['ok'],
        'errorForeground': p['bad'],
        'editorError.foreground': p['bad'],
        'editorWarning.foreground': p['warn'],
    })
    return colors


# color de Cursor Dark a nombre de la paleta
SYNTAX = {
    '#82D2CE': 'key', '#EFB080': 'type', '#EBC88D': 'fn', '#AAA0FA': 'prop', '#E394DC': 'str', '#87C3FF': 'soft',
    '#A8CC7C': 'num', '#F8C762': 'num', '#CC7C8A': 'self', '#D6D6DD': 'ink', '#CCCCCC': 'soft',
    '#F0F0F099': 'com', '#F0F0F0': 'fn', '#88C0D0': 'str', '#F14C4C': 'bad', '#A4A4A4': 'com', '#FAD075': 'num',
}

# reglas que van al final para fijar los colores principales
RULES = [
    ('comment', ['comment', 'punctuation.definition.comment'], 'com'),
    ('keyword', ['keyword', 'storage.type', 'storage.modifier'], 'key'),
    ('operator', ['keyword.operator'], 'soft'),
    ('string', ['string'], 'str'),
    ('number', ['constant.numeric'], 'num'),
    ('function', ['entity.name.function', 'support.function'], 'fn'),
    ('type', ['entity.name.type', 'entity.name.class', 'support.class'], 'type'),
]


def syntax(p, base):
    def recolor(value):
        name = SYNTAX.get(value.upper())
        return p[name] if name else remap(p, 'syntax', value)

    tokens = []
    for rule in base['tokenColors']:
        settings = dict(rule.get('settings', {}))
        if 'foreground' in settings:
            settings['foreground'] = recolor(settings['foreground'])
        tokens.append({**rule, 'settings': settings})
    tokens += [{'name': f'Nightwire: {name}', 'scope': scope, 'settings': {'foreground': p[color]}}
               for name, scope, color in RULES]
    semantic = {}
    for key, value in base['semanticTokenColors'].items():
        if isinstance(value, str):
            semantic[key] = recolor(value)
        elif 'foreground' in value:
            semantic[key] = {**value, 'foreground': recolor(value['foreground'])}
        else:
            semantic[key] = value
    return tokens, semantic


def main():
    themes = FOLDER / 'themes'
    base = load(themes / 'better-v-cursor-dark-theme.json')
    base_syntax = load(themes / 'cursor-dark-syntax.json')
    for name, palette in PALETTES.items():
        colors = {key: remap(palette, key, value) for key, value in base['colors'].items()}
        colors.update(chrome(palette))
        tokens, semantic = syntax(palette, base_syntax)
        theme = {'name': palette['label'], 'semanticHighlighting': True, 'colors': colors,
                 'semanticTokenColors': semantic, 'tokenColors': tokens}
        (themes / f'nightwire-{name}-theme.json').write_text(
            json.dumps(theme, indent='\t') + '\n', encoding='utf-8', newline='\n')

        def ratio(a, b):
            return contrast(split(colors[a])[0], split(colors[b])[0])

        pairs = [('editor.foreground', 'editor.background'), ('activityBar.inactiveForeground', 'activityBar.background'),
                 ('modernActivityBarItem.activeForeground', 'modernActivityBarItem.activeBackground'),
                 ('button.foreground', 'button.background'), ('statusBar.foreground', 'statusBar.background'),
                 ('list.activeSelectionForeground', 'list.activeSelectionBackground'),
                 ('editorLineNumber.foreground', 'editor.background'), ('tab.inactiveForeground', 'tab.inactiveBackground'),
                 ('quickInputList.focusForeground', 'quickInputList.focusBackground')]
        low = min((ratio(a, b), a) for a, b in pairs)
        worst_token = min(contrast(split(rule['settings']['foreground'])[0], split(palette['void'])[0])
                          for rule in tokens if 'foreground' in rule['settings'])
        print(f"{palette['label']}: {len(colors)} colores, minimo {low[0]:.2f} ({low[1]}), codigo {worst_token:.2f}")

    path = FOLDER / 'package.json'
    package = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=OrderedDict)
    contributes = package['contributes']
    others = [theme for theme in contributes['themes'] if not theme['path'].startswith('./themes/nightwire-')]
    contributes['themes'] = [
        {'label': p['label'], 'id': p['label'], 'uiTheme': p['ui'], 'path': f'./themes/nightwire-{name}-theme.json'}
        for name, p in PALETTES.items()
    ] + others
    contributes['configurationDefaults'] = {
        'workbench.colorTheme': PALETTES['traza']['label'],
        'workbench.preferredDarkColorTheme': PALETTES['traza']['label'],
        'workbench.preferredLightColorTheme': PALETTES['clara']['label'],
    }
    path.write_text(json.dumps(package, indent=2) + '\n', encoding='utf-8', newline='\n')


main()
