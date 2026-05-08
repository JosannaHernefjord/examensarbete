# Exjobb

## Structure
```
CMakeLists.txt              (root cmake file)
README.md                   (this file)
pico/                       (all files reated to pico)
|- CMakeLists.txt           (pico cmake file)
|- app.c                    (main pico program)
rpi/                        (all python scripts for rpi)
|- hw_lib.py                (abstraction layer for interacting with HW)
|- spi_cli.py               (Utility script to debug HW manually)
|- tests/                   (all tests for the DUT)
   |- ...
scripts/                    (useful scripts)
|- install_pico_tools.sh    (install the necessary build tools for pico and clone useful repos)
```

## Build pico program
To build the pico main program, run the following:
```
cd exjobb         # make sure you are standing in the git root
mkdir build       # create the build directory
cd build
cmake ..          # create build files (only needed first time or after changing cmake files)
make              # compile and build the UF2 file
```

## Program pico board
Build the pico UF2 file as described above and run:
```
picotool load -f pico/pico_main.uf2 # assumes you are standing in build/
```
