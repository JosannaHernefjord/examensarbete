import time
from pymodbus.client import ModbusSerialClient

def signed16ToInt(signed16):
    if (1 << 15) & signed16: # If bit 16 is set
        return -1 * ((signed16 ^ 0xffff) + 1) # Return 2's complement
    else:
        return signed16 # Nothing to do, return original value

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

    # Read holding registers
    # address = register address (zero-based!)
    # count = number of registers to read
    # slave = slave ID
    for _ in range(60):
        result = client.read_holding_registers(
            address=207,
            count=1,
            slave=15
        )

        if result.isError():
            print("Modbus error:", result)
        else:
            value = result.registers[0]
            print("Measured temp:", signed16ToInt(value) / 100, "°C")

        time.sleep(1)

    client.close()

if __name__ == "__main__":
    main()
