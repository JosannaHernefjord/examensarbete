import spidev

BUS = 0 # Bus 0
DEVICE = 0 # CS 0

spi = spidev.SpiDev()
spi.open(BUS, DEVICE)

spi.max_speed_hz = 1_000_000
spi.mode = 0


while True:
    command = input("Write command 1-7: ")
    command = int(command.strip())
    response = spi.xfer2([command])
    print(f"Sent: {command}, Received: {response}")
    if command == 5:
        duty = input("Write duty cycle 0-1000: ")
        duty = int(duty.strip())
        msb = duty >> 8
        lsb = duty & 0xff
        spi.xfer2([msb])
        spi.xfer2([lsb])

    if command == 7:
        pot = input("Select ADC POT (0-3): ")
        pot = int(pot.strip())
        value = input("Select ADC value (0-255): ")
        value = int(value.strip())
        spi.xfer2([pot])
        spi.xfer2([value])


