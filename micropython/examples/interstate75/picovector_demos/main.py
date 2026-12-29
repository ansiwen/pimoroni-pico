"""Shows the Blinky 2350 demos: button A for the next one, button B for the previous one."""
import gc
import sys

from hub75_badge import BUTTON_A, BUTTON_B, badge, run, screen
from picovector import color, font, image
from demos import demos

# Demos that take too long to draw for every refresh, which makes them judder
SLOW_DEMOS = ()

names = sorted(demos)
selected = 0
demo = None
label_until = 0


def load_demo(index):
    global selected, demo, label_until

    # Unload the previous demo, it can hold large images
    sys.modules.pop(demos[names[selected]], None)
    demo = None
    gc.collect()

    selected = index % len(names)
    screen.antialias = image.OFF  # some demos change it
    badge.restart()
    demo = __import__(demos[names[selected]])
    badge.refreshes = 2 if names[selected] in SLOW_DEMOS else 1
    label_until = 2000
    print(f"{names[selected]} ({gc.mem_free() // 1000}KB free)")


def update():
    if badge.pressed(BUTTON_A):
        load_demo(selected + 1)
    if badge.pressed(BUTTON_B):
        load_demo(selected - 1)

    demo.update()

    if badge.ticks < label_until:
        screen.font = font.sins
        w, h = screen.measure_text(names[selected])
        screen.pen = color.rgb(20, 40, 60)
        screen.rectangle(0, screen.height - h, w + 4, h)
        screen.pen = color.white
        screen.text(names[selected], 2, screen.height - h)


load_demo(names.index("logo"))  # the first one after a reset
run(update)
