cmake_minimum_required(VERSION 3.20.0)

list(APPEND BOARD_ROOT ${CMAKE_CURRENT_SOURCE_DIR})
set(BOARD gaming_mouse_v1/nrf52840 CACHE STRING "Target board")

find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(gaming_mouse_hwtest)

target_sources(app PRIVATE src/main.c src/sensor.c)
