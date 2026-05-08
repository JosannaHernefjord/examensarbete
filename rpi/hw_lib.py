import time
import spidev
from pymodbus.client import ModbusSerialClient


def _signed16ToInt(signed16):
    if (1 << 15) & signed16:  # If bit 16 is set
        return -1 * ((signed16 ^ 0xFFFF) + 1)  # Return 2's complement
    else:
        return signed16  # Nothing to do, return original value


class dut:
    def __init__(self, modbus_device: str = "/dev/ttyUSB0", slave: int = 15) -> None:
        self.slave = slave
        self.modbus = ModbusSerialClient(
            port=modbus_device,
            baudrate=19200,
            parity="E",
            stopbits=1,
            bytesize=8,
            timeout=1,
        )
        self.modbus_access_errors = 0

    def __del__(self):
        self.disconnect()

    def connect(self) -> None:
        if not self.modbus.connect():
            raise RuntimeError("Unable to connect to Modbus device")

    def disconnect(self):
        if self.modbus.is_socket_open():
            self.modbus.close()

    def read_pt1000(self, address: int) -> float:
        result = self.modbus.read_holding_registers(
            address=address, count=1, slave=self.slave
        )
        if result.isError():
            print("Modbus error: ", result)
            self.modbus_access_errors += 1
            return -1000
        else:
            value = result.registers[0]
            return _signed16ToInt(value) / 100

    def read_adc(self, address: int) -> float:
        result = self.modbus.read_holding_registers(
            address=address, count=1, slave=self.slave
        )
        if result.isError():
            print("Modbus error: ", result)
            self.modbus_access_errors += 1
            return -1000
        else:
            value = result.registers[0]
            return _signed16ToInt(value) / 1000


class pico:
    _command_map = {
        "led_on": 1,
        "led_off": 2,
        "power_relay_on": 3,
        "power_relay_off": 4,
        "set_pt1000_pwm": 5,
        "disable_pt1000_pwm": 6,
        "set_pt1000_pot": 7,
        "disable_pt1000_pot": 8,
        "set_adc_pot": 9,
        "read_relays": 10,
    }
    _duty_cycle_max_value = 1000

    def __init__(self, spi_bus: int = 1, spi_device: int = 0) -> None:
        self.spi = spidev.SpiDev()
        self.spi.open(spi_bus, spi_device)
        self.spi.max_speed_hz = 1000
        self.spi.mode = 0

    def set_led(self, enable: int) -> None:
        if enable:
            self._send_command("led_on")
        else:
            self._send_command("led_off")

    def set_adc_port(self, adc_port: int, fraction_of_fullscale: float) -> None:
        if fraction_of_fullscale > 1 or fraction_of_fullscale < 0:
            raise RuntimeError(
                f"fraction_of_fullscale must be in range [0 - 1], but {fraction_of_fullscale} was provided"
            )
        value = int(255 * fraction_of_fullscale)
        self._send_command("set_adc_pot")
        self._send_adc_value(adc_port, value)

    def set_pt1000_pwm(self, duty: float) -> None:
        if duty > 1 or duty < 0:
            raise RuntimeError(f"duty must be in range [0 - 1], but {duty} was provided")
        value = int(self._duty_cycle_max_value * duty)
        self._send_command("set_pt1000_pwm")
        self._send_pt1000_pwm_value(value)

    def set_dut_power(self, enable: bool) -> None:
        if enable:
            self._send_command("power_relay_on")
        else:
            self._send_command("power_relay_off")

    def set_pt1000_port(self, port: int, resistance: int) -> None:
        if resistance < 0 or resistance > 2000:
            raise RuntimeError(f"resistance must be in range [0 - 2000], but {resistance} was provided")
        if port > 3 or port < 0:
            raise RuntimeError(f"pt1000 port must be in range [0-3], but {port} was provided")
        value = int((resistance / 2000) * (255 * 2))
        self._send_pt1000_value(port, value)

    def get_relay_status(self, relay_number: int) -> bool:
        self._send_command("read_relays")
        time.sleep(0.01)
        response = self.spi.xfer2([0x55])
        return (response[0] >> relay_number) & 1

    # Private methods
    def _send_command(self, command: str) -> None:
        self.spi.xfer2([0xc7]) # Preamble
        self.spi.xfer2([self._command_map[command]])

    def _send_pt1000_value(self, port: int, value: int):
        self._send_command("set_pt1000_pot")
        self.spi.xfer2([port & 0xFF])
        msb = 0
        lsb = 0
        if value > 255:
            msb = value - 255
            lsb = 255
        else:
            msb = 0
            lsb = value
        self.spi.xfer2([lsb & 0xFF])
        self.spi.xfer2([msb & 0xFF])

    def _send_adc_value(self, pot_num: int, value: int):
        self.spi.xfer2([pot_num & 0xFF])
        self.spi.xfer2([value & 0xFF])

    def _send_pt1000_pwm_value(self, value: int):
        value &= 0xFFFF
        msb = value >> 8
        lsb = value & 0xFF
        self.spi.xfer2([msb])
        self.spi.xfer2([lsb])
