"""Blinky's vector_shapes demo (MIT License, Copyright (c) 2026 Pimoroni Ltd), but with random colours and positions."""
import math
import random

from hub75_badge import badge, screen
from picovector import color, image, mat3, shape

# The largest shape, a square while it rotates, reaches this far from its centre
MARGIN = 21

random.seed()  # other demos set a fixed seed


def random_look():
    # Hue and centre of a shape
    return (random.randrange(256),
            random.randint(MARGIN, screen.width - MARGIN),
            random.randint(MARGIN, screen.height - MARGIN))


def draw(item, look, alpha, angle, scale):
    hue, x, y = look
    screen.pen = color.hsv(hue, 255, 255, alpha)
    item.transform = mat3().translate(x, y).rotate(angle).scale(scale)
    screen.shape(item)


current_offset = 0
last_look = random_look()
current_look = random_look()


def update():
    global current_offset, last_look, current_look

    screen.antialias = image.X4

    i = math.sin(badge.ticks / 2000) * 0.2 + 0.5
    f = math.sin(badge.ticks / 1000) * 150
    t = f + (math.sin(badge.ticks / 500) + 1.0) * 50 + 100

    stroke = ((math.sin(badge.ticks / 1000) + 1) * 0.05) + 0.1

    shapes = [
        shape.rectangle(-1, -1, 2, 2),
        shape.rectangle(-1, -1, 2, 2).stroke(stroke),
        shape.circle(0, 0, 1),
        shape.circle(0, 0, 1).stroke(stroke),
        shape.ellipse(0, 0, 1, 0.5),
        shape.ellipse(0, 0, 1, 0.5).stroke(stroke),
        shape.star(0, 0, 5, i, 1),
        shape.star(0, 0, 5, i, 1).stroke(stroke),
        shape.squircle(0, 0, 1),
        shape.squircle(0, 0, 1).stroke(stroke),
        shape.pie(0, 0, 1, f, t),
        shape.pie(0, 0, 1, f, t).stroke(stroke),
        shape.arc(0, 0, i, 1, f, t),
        shape.arc(0, 0, i, 1, f, t).stroke(stroke),
        shape.regular_polygon(0, 0, 1, 3),
        shape.regular_polygon(0, 0, 1, 3).stroke(stroke),
        shape.line(-0.75, -0.75, 0.75, 0.75, 0.5),
        shape.line(-0.75, -0.75, 0.75, 0.75, 0.5).stroke(stroke),
    ]

    shape_count = len(shapes)

    a = (badge.ticks / 2000) % 1

    alpha_a = math.sin(a * math.pi / 2) * 255
    alpha_b = 255 - alpha_a

    offset = int((badge.ticks / 2000) % shape_count)

    if offset != current_offset:
        current_offset = offset
        last_look = current_look
        current_look = random_look()

    last_shape = shapes[(offset - 1) % len(shapes)]
    current_shape = shapes[offset]

    scale = ((math.sin(badge.ticks / 2000 * math.pi) + 1) * 4) + 6
    angle = badge.ticks / 100

    draw(last_shape, last_look, alpha_b, angle, scale)
    draw(current_shape, current_look, alpha_a, angle, scale)
