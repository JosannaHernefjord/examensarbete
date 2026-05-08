import hw_lib
import time
import csv

PT1000_ADDRESS = 207


# Run through temperature values 0-200
# DUT can only read temperatures in range [-40 to 160]
def main():
    pico = hw_lib.pico()
    dut = hw_lib.dut()

    pico.set_dut_power(True)
    time.sleep(3)
    dut.connect()

    with open("pt1000_delete_test.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Duty", "Temperature"])

        print("Staring test...")
        for d in range(297, 700):
            duty = d / 1000
            pico.set_pt1000_pwm(duty)
            temp = dut.read_pt1000(PT1000_ADDRESS)
            print(f"Duty: {duty}, Temperature: {temp}")

            writer.writerow([duty, temp])
            time.sleep(0.5)

    dut.disconnect()
    pico.set_dut_power(False)


if __name__ == "__main__":
    main()
