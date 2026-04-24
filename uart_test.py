import serial
import time

ser = serial.Serial('/dev/ttyAMA0', 115200)

while True:
    for duty in range(0,2**16 - 1,2000):
        print(f"Writing: {duty}")
        ser.write((str(duty) + "\r\n").encode())
        time.sleep(0.05)
