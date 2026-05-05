import hw_lib

PT1000_ADDRESS = 207

# Basic example test
def main():
    pico = hw_lib.pico()
    dut = hw_lib.dut()

    print("Staring test...")

    pico.set_pt1000_pwm(0.5)
    temp = dut.read_pt1000(PT1000_ADDRESS)

    if temp > 50 or temp < 55:
        print("Test PASSED")
    else:
        print("Test FAILED")


if __name__ == "__main__":
    main()
