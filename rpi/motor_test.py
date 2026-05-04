from pymodbus.client import ModbusSerialClient

SLAVE_ID = 15
MOTOR_ADDR = 106

def write_motor_pos(modbus, pos):
    result = modbus.write_register(MOTOR_ADDR, pos, slave=SLAVE_ID)
    if result.isError():
        print("Modbus error:", result)

def main():
    client = ModbusSerialClient(
        port="/dev/ttyUSB0",   # or "COM3"
        baudrate=19200,
        parity="E",
        stopbits=1,
        bytesize=8,
        timeout=1
    )

    # Connect to the device
    if not client.connect():
        raise RuntimeError("Unable to connect to Modbus device")

    while(True):
        pos = input(f"Type posisiton value to write to motor (0-{2**16-1}), or -1 to quit: ")
        if int(pos) < 0:
            break
        write_motor_pos(client, int(pos))

    client.close()

if __name__ == "__main__":
    main()
