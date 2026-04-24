#!/usr/bin/env python3

import serial
import time
import sys
import gpiozero
from pymodbus.client import ModbusSerialClient


def signed16ToInt(signed16):
    if (1 << 15) & signed16: # If bit 16 is set
        return -1 * ((signed16 ^ 0xffff) + 1) # Return 2's complement
    else:
        return signed16 # Nothing to do, return original value

def readPT1000(modbus):
    result = modbus.read_holding_registers(
        address=207,
        count=1,
        slave=15
    )

    if result.isError():
        print("Modbus error:", result)
        return -1000
    else:
        value = result.registers[0]
        return signed16ToInt(value) / 100

def read_and_average(modbus):
    total = 0
    for _ in range(10):
        total += readPT1000(modbus)
        time.sleep(0.3)
    return total / 10

def set_pwm(serial, duty_u16):
    serial.write((str(duty_u16) + "\r\n").encode())


def main():
    modbus = ModbusSerialClient(
        port="/dev/ttyUSB0",   # or "COM3"
        baudrate=19200,
        parity="E",
        stopbits=1,
        bytesize=8,
        timeout=1
    )

    # Connect to the device
    if not modbus.connect():
        raise RuntimeError("Unable to connect to Modbus device")


    ser = serial.Serial('/dev/ttyAMA0', 115200)
    set_pwm(ser, 0)

    for duty in range(0, 2**16 - 1, 1000):
        set_pwm(ser, duty)
        temp = read_and_average(modbus)
        print(f"PWM duty: {round(100 * duty / (2**16 - 1), 1)}%, temp: {round(temp, 1)}°C")
        time.sleep(0.1)

    modbus.close()


if __name__ == "__main__":
    main()
