#include "hardware/i2c.h"
#include "hardware/pwm.h"
#include "hardware/spi.h"
#include "pico/binary_info.h" // IWYU pragma: keep
#include "pico/stdlib.h"      // IWYU pragma: keep
#include <hardware/gpio.h>
#include <stdio.h>

#define BUF_LEN 4
#define PREAMBLE 0xc7

#define COMMAND_BYTES 2
#define PWM_BYTES 2
#define POT_BYTES 2
#define PT1000_BYTES 3
#define RELAY_READ_BYTES 1

#define PWM_COUNTER_WRAP 1000

#define I2C_BASE_ADDR 0x2c
#define I2C_PT1000_01 0b00
#define I2C_PT1000_23 0b01
#define I2C_ADC 0b10

#define SPI_RX_PIN 16
#define SPI_TX_PIN 19
#define SPI_SCK_PIN 18
#define SPI_CSN_PIN 17

#define I2C_SDA_PIN 4
#define I2C_SCL_PIN 5

#define READ_RELAY_PIN(i) (8 + i) // GPIO 8-15
#define READ_RELAY_PINS 8

#define POWER_RELAY_PIN 7

#define PWM_PT1000_PIN 21

static void spi_initialize() {
    // Enable SPI 0 at 1 MHz and connect to GPIOs
    spi_init(spi_default, 1000);
    spi_set_slave(spi_default, true);
    gpio_set_function(SPI_RX_PIN, GPIO_FUNC_SPI);
    gpio_set_function(SPI_SCK_PIN, GPIO_FUNC_SPI);
    gpio_set_function(SPI_TX_PIN, GPIO_FUNC_SPI);
    gpio_set_function(SPI_CSN_PIN, GPIO_FUNC_SPI);

    // Make the SPI pins available to picotool
    bi_decl(bi_4pins_with_func(SPI_RX_PIN, SPI_TX_PIN, SPI_SCK_PIN, SPI_CSN_PIN, GPIO_FUNC_SPI));
}

static void i2c_initialize() {
    i2c_init(i2c_default, 400 * 1000);
    gpio_set_function(I2C_SDA_PIN, GPIO_FUNC_I2C);
    gpio_set_function(I2C_SCL_PIN, GPIO_FUNC_I2C);

    bi_decl(bi_2pins_with_func(I2C_SDA_PIN, I2C_SCL_PIN, GPIO_FUNC_I2C));
}

static void led_init() {
    gpio_init(PICO_DEFAULT_LED_PIN);
    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);
}

static void set_led(bool led_on) {
    gpio_put(PICO_DEFAULT_LED_PIN, led_on);
}

static void power_relay_init() {
    gpio_init(POWER_RELAY_PIN);
    gpio_set_dir(POWER_RELAY_PIN, GPIO_OUT);
}

static void read_relays_init() {
    for (int i = 0; i < READ_RELAY_PINS; i++) {
        gpio_init(READ_RELAY_PIN(i));
        gpio_set_dir(READ_RELAY_PIN(i), GPIO_IN);
        gpio_set_input_enabled(READ_RELAY_PIN(i), false);
        gpio_pull_down(READ_RELAY_PIN(i));
    }
}

static void set_power_relay(bool power_on) {
    gpio_put(POWER_RELAY_PIN, power_on);
}

static void pwm_pt1000_init() {
    gpio_init(PWM_PT1000_PIN);
    gpio_set_function(PWM_PT1000_PIN, GPIO_FUNC_PWM);

    uint slice_num = pwm_gpio_to_slice_num(PWM_PT1000_PIN);
    pwm_set_wrap(slice_num, PWM_COUNTER_WRAP - 1);
}

static void set_pwm_pt1000(uint16_t duty, bool pwm_on) {
    uint slice_num = pwm_gpio_to_slice_num(PWM_PT1000_PIN);
    if (duty > PWM_COUNTER_WRAP) {
        duty = PWM_COUNTER_WRAP;
    }
    pwm_set_chan_level(slice_num, pwm_gpio_to_channel(PWM_PT1000_PIN), duty);
    pwm_set_enabled(slice_num, pwm_on);
}

static void set_digital_pot(uint8_t device, uint8_t pot, uint8_t value) {
    uint8_t payload[2] = {pot, value};
    i2c_write_blocking(i2c_default, I2C_BASE_ADDR | device, payload, 2, true);
}

static uint8_t read_relays() {
    uint8_t result = 0;
    for (int i = 0; i < READ_RELAY_PINS; i++) {
        gpio_set_input_enabled(READ_RELAY_PIN(i), true);
        result = result | (gpio_get(READ_RELAY_PIN(i)) << i);
        gpio_set_input_enabled(READ_RELAY_PIN(i), false);
    }
    return result;
}

int main() {
    // Enable UART so we can print
    stdio_init_all();

    spi_initialize();
    led_init();
    power_relay_init();
    read_relays_init();
    pwm_pt1000_init();
    i2c_initialize();

    uint8_t out_buf[BUF_LEN];
    uint8_t in_buf[BUF_LEN];

    // Initialize output buffer
    for (int i = 0; i < BUF_LEN; i++) {
        out_buf[i] = 0x55;
    }

    printf("Starting main loop\n");

    while (true) {
        // Write the output buffer to MISO, and at the same time read from MOSI.
        spi_write_read_blocking(spi_default, out_buf, in_buf, COMMAND_BYTES);

        if (in_buf[0] != PREAMBLE) {
            printf("[ERROR] Bad command preamble: %d\n, expected %d", in_buf[0], PREAMBLE);
            continue;
        }

        printf("Received control byte %d\n", in_buf[1]);

        switch (in_buf[1]) {
            case 1: { // led on
                set_led(true);
                break;
            }
            case 2: { // led off
                set_led(false);
                break;
            }
            case 3: { // power relay on
                set_power_relay(true);
                break;
            }
            case 4: { // power relay off
                set_power_relay(false);
                break;
            }
            case 5: { // set pt1000_pwm
                spi_write_read_blocking(spi_default, out_buf, in_buf, PWM_BYTES);
                uint16_t duty = (in_buf[0] << 8) + in_buf[1];
                printf("Received PWM duty cycle %d\n", duty);
                set_pwm_pt1000(duty, true);
                break;
            }
            case 6: { // disable pt1000_pwm
                set_pwm_pt1000(0, false);
                break;
            }
            case 7: { // set pt1000_pot
                spi_write_read_blocking(spi_default, out_buf, in_buf, PT1000_BYTES);
                switch (in_buf[0]) {
                    case 0: {
                        set_digital_pot(I2C_PT1000_01, 0, in_buf[1]);
                        set_digital_pot(I2C_PT1000_01, 1, in_buf[2]);
                        break;
                    }
                    case 1: {
                        set_digital_pot(I2C_PT1000_01, 2, in_buf[1]);
                        set_digital_pot(I2C_PT1000_01, 3, in_buf[2]);
                        break;
                    }
                    case 2: {
                        set_digital_pot(I2C_PT1000_23, 0, in_buf[1]);
                        set_digital_pot(I2C_PT1000_23, 1, in_buf[2]);
                        break;
                    }
                    case 3: {
                        set_digital_pot(I2C_PT1000_23, 2, in_buf[1]);
                        set_digital_pot(I2C_PT1000_23, 3, in_buf[2]);
                        break;
                    }
                }
                printf("Setting PT1000 PORT %d to value %d\n", in_buf[0], in_buf[1] + in_buf[2]);
                break;
            }
            case 8: { // disable pt1000_pot
                break;
            }
            case 9: { // set ADC
                spi_write_read_blocking(spi_default, out_buf, in_buf, POT_BYTES);
                set_digital_pot(I2C_ADC, in_buf[0], in_buf[1]);
                printf("Setting ADC POT %d to value %d\n", in_buf[0], in_buf[1]);
                break;
            }
            case 10: { // read relays
                out_buf[0] = read_relays();
                printf("Sending relay read value %d\n", out_buf[0]);
                spi_write_read_blocking(spi_default, out_buf, in_buf, RELAY_READ_BYTES);
                out_buf[0] = 0x55;
                break;
            }
            default: {
                break;
            }
        }

        printf("Reached end of main loop\n");
    }
}
