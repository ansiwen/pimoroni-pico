"""Blinky's wavy_text demo, drawn the same but fast enough for every panel refresh.

Everything that is the same in each frame is only calculated once.
"""
import math

from hub75_badge import badge, screen, text
from picovector import color, image, rect

WIDTH, HEIGHT = screen.width, screen.height

canvas = image(WIDTH, HEIGHT)
update_text = text.scroll("Hello World", target=canvas, gap=10, speed=WIDTH)

# alpha, source, destination and the wave's phase of each column
columns = []
for x in range(WIDTH):
    phase = x / WIDTH * math.pi
    columns.append((int(math.sin(phase) * 128), rect(x, 0, 1, HEIGHT), rect(x, 0, 1, HEIGHT), phase))


def update():
    canvas.alpha = 255
    canvas.pen = color.black
    canvas.clear()
    canvas.pen = color.white
    update_text()

    time = badge.ticks / 100
    sin = math.sin
    blit = screen.blit
    for alpha, source, destination, phase in columns:
        canvas.alpha = alpha
        destination.y = sin(time + phase) * 4
        blit(canvas, source, destination)
