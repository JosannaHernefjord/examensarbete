import hw_lib
import time

PT1000_ADDRESS = 207


# Basic example test
def main():
    pico = hw_lib.pico()
    dut = hw_lib.dut()

    pico.set_dut_power(True)
    time.sleep(3)
    dut.connect()

    print("Staring test...")

    pico.set_pt1000_pwm(0.5)
    time.sleep(2)
    temp = dut.read_pt1000(PT1000_ADDRESS)

    if 50 < temp < 55:
        print(f"Test PASSED: {temp}")
    else:
        print(f"Test FAILED: {temp}")

    dut.disconnect()
    pico.set_dut_power(False)


if __name__ == "__main__":
    main()
