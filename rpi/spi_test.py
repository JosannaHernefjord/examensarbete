import time
import spidev

BUS = 0 # Bus 0
DEVICE = 0 # CS 0

spi = spidev.SpiDev()
spi.open(BUS, DEVICE)

spi.max_speed_hz = 100_000
spi.mode = 0


while True:
    command = input("Write command 1-4: ")
    send_byte = int(command.strip())
    response = spi.xfer2([send_byte])
    print(f"Sent: {send_byte}, Received: {response}")

