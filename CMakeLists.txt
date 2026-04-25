cmake_minimum_required(VERSION 3.12)

set(PICO_PLATFORM rp2350)
set(PICO_BOARD pico2)

# Pull in SDK (must be before project)
include(pico_sdk_import.cmake)

project(pico_exjobb C CXX ASM)

set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_EXPORT_COMPILE_COMMANDS 1)

if (PICO_SDK_VERSION_STRING VERSION_LESS "2.2.0")
    message(FATAL_ERROR "Raspberry Pi Pico SDK version 2.2.0 (or later) required. Your version is ${PICO_SDK_VERSION_STRING}")
endif()

set(PICO_STDIO_USB_CONNECT_WAIT_TIMEOUT_MS 3000)

pico_sdk_init()

add_subdirectory(pico)
