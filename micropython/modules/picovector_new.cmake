# The new PicoVector, as used by Pimoroni's Badgeware (Tufty, Badger, Blinky 2350)
set(PICOVECTOR_MICROPYTHON_DIR ${CMAKE_CURRENT_LIST_DIR}/picovector-micropython)
set(PV_DUAL_CORE ON) # draw on both cores
find_package(PICOVECTOR_MICROPYTHON CONFIG REQUIRED)

# Only Pimoroni's Badgeware fork of MicroPython can allocate memory the GC doesn't scan.
# Scanning it too is only slower.
target_compile_definitions(usermod_picovector INTERFACE m_malloc_no_scan=m_malloc)

# PicoVector owns core1. With threads, MicroPython would reset core1 on every soft reset, and
# the next drawing would wait for it forever. Badgeware has no threads either.
list(APPEND MICROPY_DEF_BOARD MICROPY_PY_THREAD=0)

# Pimoroni's fix for faint pixels inside antialiased outlines, not in v3.1.0 yet. Patch a
# copy, to leave the submodule clean. Remove this and the patch once the submodule has it.
set(RASTERISER ${PICOVECTOR_MICROPYTHON_DIR}/picovector/rasteriser.cpp)
set(PATCHED_RASTERISER ${CMAKE_BINARY_DIR}/picovector_rasteriser.cpp)
execute_process(
    COMMAND patch --forward --fuzz=0 -o ${PATCHED_RASTERISER} ${RASTERISER} ${CMAKE_CURRENT_LIST_DIR}/picovector_rasteriser.patch
    RESULT_VARIABLE PATCH_RESULT
)
get_target_property(PICOVECTOR_SOURCES usermod_picovector INTERFACE_SOURCES)
if(NOT PATCH_RESULT EQUAL 0 OR NOT RASTERISER IN_LIST PICOVECTOR_SOURCES)
    message(FATAL_ERROR "picovector_rasteriser.patch doesn't fit the picovector submodule")
endif()
list(TRANSFORM PICOVECTOR_SOURCES REPLACE "^${RASTERISER}$" ${PATCHED_RASTERISER})
set_target_properties(usermod_picovector PROPERTIES INTERFACE_SOURCES "${PICOVECTOR_SOURCES}")
