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


current_offset = 0
look = random_look()


def update():
    global current_offset, look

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

    # Fade in and out, one shape at a time: Blinky's cross-fade looks like ghosting
    # when the shapes are in different places
    alpha = math.sin(a * math.pi) * 255

    offset = int((badge.ticks / 2000) % shape_count)

    if offset != current_offset:
        current_offset = offset
        look = random_look()

    current_shape = shapes[offset]

    scale = ((math.sin(badge.ticks / 2000 * math.pi) + 1) * 4) + 6
    hue, x, y = look
    screen.pen = color.hsv(hue, 255, 255, alpha)
    current_shape.transform = mat3().translate(x, y).rotate(badge.ticks / 100).scale(scale)
    screen.shape(current_shape)
