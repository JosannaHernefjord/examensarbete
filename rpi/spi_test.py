import time
import spidev

BUS = 1 # Bus 0
DEVICE = 0 # CS 0
COMMAND_STR = """Type command:
    1: led on
    2: led off
    3: power relay on
    4: power relay off
    5: Set PT1000 PWM
    6: PT1000 PWM off
    7: Set ADC POT value
    8: Read relay
> """

spi = spidev.SpiDev()
spi.open(BUS, DEVICE)

spi.max_speed_hz = 1000
spi.mode = 0


while True:
    command = input(COMMAND_STR)
    command = int(command.strip())
    response = spi.xfer2([command])
    time.sleep(0.01)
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

    if command == 8:
        response = spi.xfer2([0x55])
        for i in range(8):
            print(f"Relay {i}: {(response[0] >> i) & 1}")


