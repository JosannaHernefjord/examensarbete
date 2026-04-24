#!/bin/bash

if [[ ! -d $1 ]]; then
    echo "Usage: install_pico_tools.sh <install dir>"
    exit 1
fi

# Install build tools on RPI5
sudo apt install                        \
         git                            \
         make                           \
         cmake                          \
         picocom                        \
         python3                        \
         python3-serial                 \
         build-essential                \
         gcc-arm-none-eabi              \
         libnewlib-arm-none-eabi        \
         libstdc++-arm-none-eabi-newlib \
         pkg-config                     \
         libusb-1.0-0-dev

# Enable SPI on RPI5
sudo raspi-config noinit get_spi
sudo raspi-config noinit do_spi 0

cd $1
INSTALL_DIR=$(realpath .)

# Clone pico-sdk
git clone https://github.com/raspberrypi/pico-sdk.git
cd pico-sdk
git submodule update --init
cd $INSTALL_DIR

# Export SDK path, needed for other tools
export PICO_SDK_PATH=$INSTALL_DIR/pico-sdk

# Clone, build and install picotool
git clone https://github.com/raspberrypi/picotool.git
cd picotool
mkdir build
cd build
cmake ..
make -j4
sudo make install
cd $INSTALL_DIR

# Clone pico-examples
git clone https://github.com/raspberrypi/pico-examples.git


# Done
echo "All done!"
echo "Don't forget to add the following to your bashrc:"
echo "  export PICO_SDK_PATH=$INSTALL_DIR/pico-sdk"
