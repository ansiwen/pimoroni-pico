"""The globals that Pimoroni's Blinky 2350 demos expect, on a 128x64 HUB75 panel with SM16380SH chips.

Importing this sets up screen, badge, color, shape, text... Needs a firmware
with the new PicoVector, and some of Blinky's files, see README.md.
"""
import builtins

import hub75
import picovector
from machine import Pin
from picographics import PicoGraphics, DISPLAY_INTERSTATE75_128X64, PEN_RGB888
from picovector import color, font, image

WIDTH, HEIGHT = 128, 64

# Interstate 75 W
BUTTON_A = Pin(14, Pin.IN, Pin.PULL_UP)
BUTTON_B = Pin(15, Pin.IN, Pin.PULL_UP)

# PicoVector draws into the same memory that PicoGraphics hands to the panel
framebuffer = bytearray(WIDTH * HEIGHT * 4)
graphics = PicoGraphics(display=DISPLAY_INTERSTATE75_128X64, pen_type=PEN_RGB888, buffer=framebuffer)

# PicoVector stores red and blue the other way round than PicoGraphics, so this is
# the reverse of the panel's own colour order: BGR for a normal, RGB panel.
matrix = hub75.Hub75SPWM(WIDTH, HEIGHT, panel_type=hub75.PANEL_SM16380SH, color_order=hub75.COLOR_ORDER_BGR)
# PicoVector's rounding errors fill outlined shapes with 1 or 2 of 255, visible as ghosting:
# leave out the two lowest of the 10 bits
matrix.set_colour_depth(8)

REFRESH_RATE = 60
matrix.set_refresh_rate(REFRESH_RATE)


class Badge:
    def __init__(self):
        self.refreshes = 1  # how many panel refreshes to show each image for
        self._held = []
        self.restart()
        self.poll()

    def restart(self):
        self.ticks = 0
        self._count = 0

    def poll(self):
        # Not the real time: equal steps, so that movements are even. Half a refresh ahead,
        # so that rounding errors can't hold scrolling text back for a frame
        self._count += self.refreshes
        self.ticks = (self._count + 0.5) * 1000 / REFRESH_RATE
        held = [button for button in (BUTTON_A, BUTTON_B) if not button.value()]
        self._pressed = [button for button in held if button not in self._held]
        self._held = held

    def pressed(self, button):
        return button in self._pressed


def run(update):
    while True:
        badge.poll()
        screen.pen = color.black
        screen.clear()
        screen.pen = color.white
        update()
        matrix.update(graphics, badge.refreshes)  # waits until the last image was shown for that long


for name, value in picovector.__dict__.items():
    if not name.startswith("__"):
        setattr(builtins, name, value)

badge = Badge()
screen = image(WIDTH, HEIGHT, framebuffer)
screen.font = font.sins

builtins.badge = badge
builtins.screen = screen

# Blinky's own helpers: rnd(), text.scroll()...
__import__("/system/badgeware/math")
text = __import__("/system/badgeware/text")._text  # noqa: SLF001

matrix.start()
