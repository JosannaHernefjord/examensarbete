import hw_lib as hw
import time

PT1000_ADDRESS = 207
PT1000_PORT = 3


def main():
    pico = hw.pico()
    dut = hw.dut()

    pico.set_dut_power(True)
    time.sleep(3)
    dut.connect()

    print("Startning test...")

    data = ["Resistance,Temperature"]

    for r in range(0, 2000, 2):
        pico.set_pt1000_port(PT1000_PORT, r)
        time.sleep(0.5)
        temp = dut.read_pt1000(PT1000_ADDRESS)
        line = f"{r},{temp}\n"
        print(line)
        data.append(line)

    with open("pt1000_pot.csv", "w") as f:
        f.writelines(data)

    dut.disconnect()
    pico.set_dut_power(False)


if __name__ == "__main__":
    main()
