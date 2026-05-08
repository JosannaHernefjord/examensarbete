import hw_lib
import time

PRESSURE_ADRESS = 216


def main():
    pico = hw_lib.pico()
    dut = hw_lib.dut()

    pico.set_dut_power(False)
    time.sleep(1)

    print("Startning test...")

    pico.set_dut_power(True)
    time.sleep(3)
    dut.connect()

    pico.set_adc_port(PRESSURE_ADRESS, 0.5)
    pressure = dut.read_adc(PRESSURE_ADRESS)

    if 50 < pressure < 55:
        print(f"Test PASSED: {pressure}")
    else:
        print(f"Test FAILED: {pressure}")

    dut.disconnect()
    pico.set_dut_power(False)


if __name__ == "__main__":
    main()
