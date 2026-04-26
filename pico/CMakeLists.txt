add_executable(pico_main
    app.c
)

# pull in common dependencies and additional pwm hardware support
target_link_libraries(pico_main
    pico_stdlib
    hardware_spi
    hardware_pwm
    hardware_i2c
)

# Enable stdio over USB for debug prints, can be removed in "release"
pico_enable_stdio_usb(pico_main 1)
pico_enable_stdio_uart(pico_main 0)

# create map/bin/hex file etc.
pico_add_extra_outputs(pico_main)

