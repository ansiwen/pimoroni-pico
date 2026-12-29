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

# A power of two, so that the time between refreshes is exact in floating point
REFRESH_RATE = 64
matrix.set_refresh_rate(REFRESH_RATE)


class Badge:
    def __init__(self):
        self.ticks = 0
        self.refreshes = 1  # how many panel refreshes to show each image for
        self._held = []
        self.poll()

    def poll(self):
        # Not the real time: equal steps, so that movements are even
        # shortcut: float steps get uneven after ~35 minutes, main.py resets it for each demo
        self.ticks += self.refreshes * 1000 / REFRESH_RATE
        held = [button for button in (BUTTON_A, BUTTON_B) if not button.value()]
        self._pressed = [button for button in held if button not in self._held]
        self._held = held

    def pressed(self, button):
        return button in self._pressed


def scroll(*args, **kwargs):
    update = blinky_scroll(*args, **kwargs)
    # Start a fraction of a pixel ahead: Blinky's rounding errors can put the text just short
    # of the next pixel, which would hold it back for a frame
    badge.ticks += 0.25
    return update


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
blinky_scroll = text.scroll
text.scroll = scroll

matrix.start()
