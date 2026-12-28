# The new PicoVector, as used by Pimoroni's Badgeware (Tufty, Badger, Blinky 2350)
set(PICOVECTOR_MICROPYTHON_DIR ${CMAKE_CURRENT_LIST_DIR}/picovector-micropython)
find_package(PICOVECTOR_MICROPYTHON CONFIG REQUIRED)

# Only Pimoroni's Badgeware fork of MicroPython can allocate memory the GC doesn't scan.
# Scanning it too is only slower.
target_compile_definitions(usermod_picovector INTERFACE m_malloc_no_scan=m_malloc)
