#!/bin/sh
# Builds plain MicroPython firmware with the new PicoVector and Hub75SPWM for
# the Interstate 75 W (RP2350): build/i75w_rp2350_picovector.uf2
#
# Needs git, cmake, python3 and arm-none-eabi-gcc. MicroPython and the board
# are fetched into build/ on the first run.
set -e

# Pinned: update them deliberately, not by accident
MICROPYTHON=pimoroni/micropython@eefe3efba1fdc918a606be7408bc769d954168d1     # cyw43-dynamic-pins, v1.29.0
INTERSTATE75=pimoroni/interstate75@c84cdf4dc637bb98afc6806b2bde115ee09562dd   # i75w_rp2350 board

HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
BUILD=$HERE/build
JOBS=${JOBS:-$(nproc 2>/dev/null || sysctl -n hw.ncpu)}

# fetch <owner/repo@commit> <dir>: a shallow checkout of exactly that commit
fetch() {
    if [ "$(git -C "$2" rev-parse HEAD 2>/dev/null)" = "${1#*@}" ]; then
        return
    fi
    rm -rf "$2"
    git init -q "$2"
    git -C "$2" fetch -q --depth 1 "https://github.com/${1%@*}" "${1#*@}"
    git -C "$2" checkout -q FETCH_HEAD
}

mkdir -p "$BUILD"
fetch "$MICROPYTHON" "$BUILD/micropython"
for module in pico-sdk cyw43-driver lwip mbedtls micropython-lib tinyusb btstack; do
    git -C "$BUILD/micropython" submodule update -q --init --depth 1 "lib/$module"
done
fetch "$INTERSTATE75" "$BUILD/interstate75"
git -C "$ROOT" submodule update -q --init --recursive

make -C "$BUILD/micropython/mpy-cross" -j "$JOBS" >/dev/null

# Shown in the REPL banner
export MICROPY_GIT_TAG="picovector $(git -C "$ROOT" describe --always --dirty --exclude '*')"
export MICROPY_GIT_HASH="$MICROPY_GIT_TAG"

# This MicroPython wants the platform from the board, which is older than that.
# The linker script needs the flash size and storage as numbers: old ld versions
# (eg. Homebrew's 10.3) can't parse the board header's "(4 * 1024 * 1024)"
BOARD=$BUILD/interstate75/boards/i75w_rp2350
FLASH_SIZE=$((4 * 1024 * 1024))
FLASH_STORAGE=$((FLASH_SIZE - 2 * 1024 * 1024))
cmake -Wno-dev -S "$BUILD/micropython/ports/rp2" -B "$BUILD/rp2" \
    -DMICROPY_BOARD=i75w_rp2350 \
    -DMICROPY_BOARD_DIR="$BOARD" \
    -DPICO_PLATFORM=rp2350 \
    -DUSER_C_MODULES="$ROOT/micropython/modules/micropython-pico2_w_picovector.cmake" \
    -DPICO_FLASH_SIZE_BYTES=$FLASH_SIZE \
    -DCMAKE_EXE_LINKER_FLAGS=-Wl,--defsym=__micropy_flash_storage_bytes__=$FLASH_STORAGE \
    -DPICO_BUILD_DOCS=0 \
    -DPICO_NO_COPRO_DIS=1
cmake --build "$BUILD/rp2" -j "$JOBS"

cp "$BUILD/rp2/firmware.uf2" "$BUILD/i75w_rp2350_picovector.uf2"
echo "Built $BUILD/i75w_rp2350_picovector.uf2"
