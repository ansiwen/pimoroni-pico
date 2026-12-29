# PicoVector demos on a HUB75 panel <!-- omit in toc -->

Runs the [Blinky 2350 demos](https://github.com/pimoroni/blinky2350/tree/main/firmware/apps/demos) on a 128x64 HUB75 panel with SM16380SH driver chips and an Interstate 75 W (RP2350).

- `hub75_badge.py`: the adapter. Sets up the `screen`, `badge`... that the demos expect, and shows `screen` on the panel.
- `main.py`: shows the demos, `logo` first. Button A for the next one, button B for the previous one.
- `wavy_text.py`: a faster version of Blinky's demo, for smooth scrolling at 60 frames per second.
- `vector_shapes.py`: Blinky's demo, but with random colours and positions.
- `logo.py`: a logo that flies in, waits for a second and flies on past you, on a different way each time. For your own logo, make `logo_data.py` from an SVG file on your computer: `python svg2logo.py logo.svg > logo_data.py`

## Firmware

The demos need the new PicoVector ([picovector-micropython](https://github.com/pimoroni/picovector-micropython) v3.1.0), which is only in the `pico2_w_picovector` build. It replaces the `picovector`, `pngdec`, `jpegdec` and `qrcode` modules of the `pico2_w` build, so code for the old PicoVector doesn't run on it. PicoVector draws on both cores, so there is no `_thread` module either.

Download it from the `MicroPython` GitHub action, or build it in an empty directory next to `pimoroni-pico`:

```bash
git -C ../pimoroni-pico submodule update --init --recursive
```

```bash
bash -c 'source ../pimoroni-pico/ci/micropython.sh && ci_prepare_all && ci_build_board pico2_w_picovector RPI_PICO2_W'
```

This needs `cmake`, `ccache` and `arm-none-eabi-gcc`, and creates `pico2_w_picovector.uf2`.

## Files

The demos, the skull, the font and two helpers come from Blinky's repository. In this directory:

```bash
git clone https://github.com/pimoroni/blinky2350 && git -C blinky2350 checkout aee31bd
```

```bash
mpremote mkdir :system :system/assets :system/badgeware :rom :rom/fonts
```

```bash
mpremote cp blinky2350/modules/common/badgeware/math.py blinky2350/modules/common/badgeware/text.py :system/badgeware/ + cp blinky2350/firmware/assets/skull.png :system/assets/ + cp blinky2350/romfs/fonts/sins.ppf :rom/fonts/
```

```bash
mpremote cp -r blinky2350/firmware/apps/demos/demos : + cp hub75_badge.py main.py logo_data.py : + cp wavy_text.py vector_shapes.py logo.py :demos/ + reset
```

If red and blue are swapped, or the panel shows ghost pixels, change `color_order` or try another register profile, see [Hub75SPWM](../../../modules/hub75/README.md#s-pwm-panels-hub75spwm).
