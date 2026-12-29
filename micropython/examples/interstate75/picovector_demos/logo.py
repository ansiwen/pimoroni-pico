"""A logo that flies in, waits for a second and flies on past you, on a different way each time."""
import random

from hub75_badge import badge, screen
from logo_data import LAYERS
from picovector import color, image, mat3, shape

WAIT = 1000  # ms
SMALLEST, LARGEST = 0.03, 8  # 1 fills the panel

random.seed()  # other demos set a fixed seed

logo = [(rgb, image.EVEN_ODD if even_odd else image.NON_ZERO, shape.custom(*paths))
        for rgb, even_odd, paths in LAYERS]


def random_flights():
    # In from anywhere on the panel, out through a point on the logo's outline, so that there is something to see
    path = random.choice(random.choice(LAYERS)[2])
    point = random.randrange(0, len(path), 2)
    return (random_flight(random.uniform(-50, 50), random.uniform(-25, 25)),
            random_flight(path[point], path[point + 1]))


def random_flight(x, y):
    # Duration in ms, rotation in degrees, x and y
    return random.randint(1000, 2200), random.uniform(-200, 200), x, y


def update():
    global start, fly_in, fly_out

    time = badge.ticks - start
    if time >= fly_in[0] + WAIT + fly_out[0]:
        start = badge.ticks
        fly_in, fly_out = random_flights()
        time = 0

    transform = mat3().translate(screen.width / 2, screen.height / 2)
    if time < fly_in[0] + WAIT:
        # From a random place, slower and slower
        duration, angle, x, y = fly_in
        brightness = min(time / duration, 1)
        away = (1 - brightness) ** 3
        transform.translate(x * away, y * away).rotate(angle * away).scale(SMALLEST ** away)
    else:
        # Towards the point on the outline, faster and faster
        duration, angle, x, y = fly_out
        away = ((time - fly_in[0] - WAIT) / duration) ** 2
        brightness = 1 - away
        transform.rotate(angle * away).scale(LARGEST ** away).translate(-x * away, -y * away)

    screen.antialias = image.X4
    for (r, g, b), fill_rule, item in logo:
        # Darker instead of more transparent, which would show the layers below
        screen.pen = color.rgb(r * brightness, g * brightness, b * brightness)
        screen.fill_rule = fill_rule
        item.transform = transform
        screen.shape(item)
    screen.fill_rule = image.EVEN_ODD  # the default, for the other demos


start = badge.ticks
fly_in, fly_out = random_flights()
