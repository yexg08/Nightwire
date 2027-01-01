"""dibuja las imagenes del instalador de Windows con la traza del logo

uso (desde la raiz del repo)
    python design/instalador.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path('port/assets')
SCALE = 4

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
VIOLET = (157, 124, 255)
WIRE = (84, 66, 137)
FAINT = (40, 32, 66)


def line(draw, points, color, width):
    """linea con puntas y esquinas redondas"""
    pts = [(x * SCALE, y * SCALE) for x, y in points]
    wide = round(width * SCALE)
    draw.line(pts, fill=color, width=wide, joint='curve')
    for x, y in pts:
        draw.ellipse((x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2), fill=color)


def node(draw, center, radius, ring, color=WHITE):
    """anillo con centro negro como los del logo"""
    x, y = center
    for size, fill in ((radius + ring / 2, color), (radius - ring / 2, BLACK)):
        r = size * SCALE
        draw.ellipse((x * SCALE - r, y * SCALE - r, x * SCALE + r, y * SCALE + r), fill=fill)


def logo(draw, origin, scale):
    """la N de port/nightwire.svg (lienzo de 256) puesta en origin"""
    ox, oy = origin

    def at(x, y):
        return (ox + x * scale, oy + y * scale)

    line(draw, [at(76, 184), at(76, 74), at(180, 182), at(180, 72)], VIOLET, 24 * scale)
    node(draw, at(76, 190), 18 * scale, 12 * scale)
    node(draw, at(180, 66), 18 * scale, 12 * scale)


def save(image, size, name):
    image.resize(size, Image.Resampling.LANCZOS).save(OUT / name)


def large():
    """un solo cable cruza el panel y pasa por la N"""
    width, height = 492, 906
    image = Image.new('RGB', (width * SCALE, height * SCALE), BLACK)
    draw = ImageDraw.Draw(image)

    scale = 2.0
    ox, oy = width / 2 - 128 * scale, height / 2 - 128 * scale

    # dos ramales apagados que giran a 45 grados y terminan en un nodo (simetricos como la N)
    branch = [(54, -10), (54, 196), (100, 242), (100, 338)]
    mirrored = [(width - x, height - y) for x, y in branch]
    for points in (branch, mirrored):
        line(draw, points, FAINT, 5)
        node(draw, points[-1], 11, 6, WIRE)

    line(draw, [(ox + 76 * scale, oy + 190 * scale), (ox + 76 * scale, height + 10)], WIRE, 10)
    line(draw, [(ox + 180 * scale, oy + 66 * scale), (ox + 180 * scale, -10)], WIRE, 10)
    logo(draw, (ox, oy), scale)

    save(image, (width, height), 'wizard.bmp')


def small():
    """el icono de la app sobre la cabecera blanca del asistente"""
    width, height, side = 165, 159, 147
    image = Image.new('RGB', (width * SCALE, height * SCALE), WHITE)
    draw = ImageDraw.Draw(image)
    x, y = (width - side) / 2, (height - side) / 2
    box = (x * SCALE, y * SCALE, (x + side) * SCALE, (y + side) * SCALE)
    draw.rounded_rectangle(box, radius=58 / 256 * side * SCALE, fill=BLACK)
    logo(draw, (x, y), side / 256)
    save(image, (width, height), 'wizard-small.bmp')


if __name__ == '__main__':
    large()
    small()
    print('wizard.bmp y wizard-small.bmp listos')
