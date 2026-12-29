"""A logo that flies in, waits for a second and flies on past you, on a different way each time."""
import random

from hub75_badge import badge, screen
from logo_data import LAYERS
from picovector import color, image, mat3, shape

WAIT = 1000  # ms
OVERLAP = 600  # ms that the next logo comes in before the last one is gone
LARGEST = 8  # 1 is the size in the centre

random.seed()  # other demos set a fixed seed

logo = [(rgb, image.EVEN_ODD if even_odd else image.NON_ZERO, shape.custom(*paths))
        for rgb, even_odd, paths in LAYERS]


def random_flight():
    global count
    count += 1

    # In from somewhere on the panel, but every third time from outside, on the left or the right
    x = random.uniform(-0.6, 0.6) * screen.width / 2
    y = random.uniform(-0.6, 0.6) * screen.height / 2
    if count % 3 == 0:
        x = random.choice((-1, 1)) * random.uniform(1.2, 1.6) * screen.width / 2

    # Out through a point on the logo's outline, so that there is something to see
    path = random.choice([path for layer in LAYERS for path in layer[2]])
    point = random.randrange(0, len(path), 2)

    # Durations in ms, rotations in degrees
    return (badge.ticks,
            random.randint(1200, 2200), random.uniform(-200, 200), x, y, random.uniform(0.04, 0.12),
            random.randint(1200, 2200), random.uniform(-200, 200), path[point], path[point + 1])


def draw(transform, brightness, alpha):
    for (r, g, b), fill_rule, item in logo:
        screen.pen = color.rgb(r * brightness, g * brightness, b * brightness, 255 * alpha)
        screen.fill_rule = fill_rule
        item.transform = transform
        screen.shape(item)


def draw_flight(start, in_time, in_angle, in_x, in_y, in_scale, out_time, out_angle, out_x, out_y):
    transform = mat3().translate(screen.width / 2, screen.height / 2)
    time = badge.ticks - start
    if time < in_time + WAIT:
        # Slower and slower. Bright halfway, to be seen at the side already
        progress = min(time / in_time, 1)
        away = (1 - progress) ** 2
        transform.translate(in_x * away, in_y * away).rotate(in_angle * away).scale(in_scale ** away)
        draw(transform, 1, min(progress * 2, 1))  # transparent, for the last logo behind it
    elif time < in_time + WAIT + out_time:
        # Faster and faster
        away = ((time - in_time - WAIT) / out_time) ** 2
        transform.rotate(out_angle * away).scale(LARGEST ** away).translate(-out_x * away, -out_y * away)
        draw(transform, 1 - away, 1)  # dark, transparent layers would show the ones below


def update():
    screen.antialias = image.X4
    for flight in flights:
        draw_flight(*flight)
    screen.fill_rule = image.EVEN_ODD  # the default, for the other demos

    start, in_time, out_time = flights[-1][0], flights[-1][1], flights[-1][6]
    if badge.ticks - start >= in_time + WAIT + out_time - OVERLAP:
        flights[:] = flights[-1], random_flight()


count = 0
flights = [random_flight()]  # the last one, if there was one, and the current one
