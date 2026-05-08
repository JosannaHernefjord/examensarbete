import hw_lib as hw

COMMAND_STR = """Type command:
    1: led on
    2: led off
    3: power relay on
    4: power relay off
    5: Set PT1000 PWM
    6: Set PT1000 Potentiometer
    7: Set ADC POT value
    8: Read relay
> """

def main():
    pico = hw.pico()

    while True:
        command = input(COMMAND_STR)
        try:
            command = int(command)
        except:
            print("Invalid command")

        if command == 1:
            pico.set_led(1)

        if command == 2:
            pico.set_led(0)

        if command == 3:
            pico.set_dut_power(True)

        if command == 4:
            pico.set_dut_power(False)

        if command == 5:
            duty = input("Select duty cycle [0-1] > ")
            try:
                duty = float(duty)
                pico.set_pt1000_pwm(duty)
            except:
                print("Bad input!")

        if command == 6:
            port = input("Select port [0-3] > ")
            resistance = input("Select resistance [0-2000] > ")
            try:
                port = int(port)
                resistance = int(resistance)
                pico.set_pt1000_port(port, resistance)
            except:
                print("Bad input!")

        if command == 7:
            port = input("Select port [0-3] > ")
            frac = input("Select fraction of fullscale [0-1] > ")
            try:
                port = int(port)
                frac = float(frac)
                pico.set_adc_port(port, frac)
            except:
                print("Bad input!")

        if command == 8:
            relay = input("Select relay [0-7] > ")
            try:
                relay = int(relay)
                res = pico.get_relay_status(relay)
                print("Read value:", res)
            except:
                print("Bad input!")

if __name__ == "__main__":
    main()

