import hw_lib
import time

PRESSURE_ADRESS = 216


def main():
    pico = hw_lib.pico()
    dut = hw_lib.dut()

    print("Resetting DUT...")
    pico.set_dut_power(False)
    time.sleep(1)

    print("Starting test...")
    pico.set_dut_power(True)
    time.sleep(3)
    dut.connect()

    for v in range(256):
        frac = v / 255
        pico.set_adc_port(PRESSURE_ADRESS, frac)
        time.sleep(1)
        pressure = 0
        try:
            pressure = dut.read_adc(PRESSURE_ADRESS)
        except:
            print("Modbus error")
        print(f"Resistance: {frac * 1000}, Pressure: {pressure}")

    dut.disconnect()
    pico.set_dut_power(False)


if __name__ == "__main__":
    main()
