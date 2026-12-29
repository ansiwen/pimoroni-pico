"""Blinky's wavy_text demo, but fast enough for every panel refresh, and scrolling one pixel each time.

Columns next to each other that are moved by the same number of pixels are drawn in one go.
"""
import math

from hub75_badge import REFRESH_RATE, badge, screen, text
from picovector import color, image, rect

WIDTH, HEIGHT = screen.width, screen.height

canvas = image(WIDTH, HEIGHT)
update_text = text.scroll("Hello World", target=canvas, gap=10, speed=REFRESH_RATE)

# The wave is two screens long. These are its steps, plus another screen to scroll into: [start, end, y]
steps = []
for x in range(3 * WIDTH):
    y = math.ceil(math.sin(x / WIDTH * math.pi) * 4)  # rounded as Blinky's blit() does
    if steps and steps[-1][2] == y:
        steps[-1][1] = x + 1
    else:
        steps.append([x, x + 1, y])


def update():
    canvas.pen = color.black
    canvas.clear()
    canvas.pen = color.white
    update_text()

    offset = int(badge.ticks / 100 / math.pi * WIDTH) % (2 * WIDTH)
    for start, end, y in steps:
        left = max(start - offset, 0)
        width = min(end - offset, WIDTH) - left
        if width > 0:
            screen.blit(canvas, rect(left, 0, width, HEIGHT), rect(left, y, width, HEIGHT))
