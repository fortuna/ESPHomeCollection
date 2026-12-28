# LCDWIKI E32R28T

Look for **E32R28T**, **ILI9341** and **RTP** on the package. This board pairs
an ESP32-WROOM-32E with a 2.8-inch 240×320 TN display and XPT2046 resistive
touch. The E32N28T lacks touch and the [E32R28T-1](https://www.lcdwiki.com/2.8inch_ESP32-32E-7789)
uses an ST7789P3 display.

[Board package](board.yaml) · [Offline demo](demo.yaml) ·
[Package usage](../../README.md#usage) · [Running demos](../../README.md#trying-out-the-demos) ·
[Development](../../CONTRIBUTING.md)

## Try the demo

The demo turns on the backlight and runs LVGL in landscape at 320×240. Tap Red,
Green or Blue to light the matching channel of the rear LED. Press BOOT to turn
it off. With an external speaker connected, tap **Test speaker** for a short
tone. The amplifier stays off between tests.

The top right shows battery terminal voltage every ten seconds. USB power can
produce a reading with no battery attached. The bottom line shows the last tap
in screen pixels and raw touch units.

## Touch calibration

The defaults estimate the panel edges from [LCDWIKI's calibration example,
figure 3.21](https://www.lcdwiki.com/res/E32R28T/2.8inch_E32R28T_E32N28T_ESP32-32E_Demo_Instructions.pdf#page=29).
The [calibration sketch](https://github.com/Bodmer/TFT_Touch/blob/02142affb1aee0934d9220bb5be046ec126bf39d/Examples/TFT_Touch_Calibrate_v2/TFT_Touch_Calibrate_v2.ino)
places its targets 30 pixels inside the edges. The package swaps the axes and
extrapolates those readings to the full screen.

To tune another panel, tap near all four corners with the stylus. Use the demo's
**Raw** readings, which already include the axis swap. X should increase to the
right and Y down. Replace the example limits below with the lowest and highest
readings for each axis in your application.

```yaml
touchscreen:
  - id: !extend main_touchscreen
    calibration:
      x_min: 160
      x_max: 3733
      y_min: 267
      y_max: 3903
```

## Hardware notes

The package uses ESPHome's generic `esp32dev` profile with ESP-IDF, 4 MB flash
and no PSRAM. Applications control `display_backlight_light` at startup.

| Component | GPIO wiring |
| --- | --- |
| `main_display` on `display_spi` | SPI2 clock 14, MOSI 13, MISO 12, CS 15, D/C 2. LCD reset shares EN. |
| `main_touchscreen` on `touch_spi` | Software SPI clock 25, MOSI 32, MISO 39, CS 33. PENIRQ 36 is unused. |
| `display_backlight` | Active-high PWM on 21 |
| `status_led` | Common anode, active-low red 22, green 16, blue 17 |
| `boot_button` | Active-low 0 with onboard pull-up |
| `battery_voltage` | ADC1 on 34, scaled by 2 for the 100 kΩ / 100 kΩ divider |
| `speaker_pwm`, `enable_speaker_amp` | PWM on 26 into the analog amplifier, active-low enable on 4. Simple tones only. |

Touch is polled every 25 ms because [Espressif cautions against GPIO36
interrupts with the ADC](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/gpio.html).
SPI3 remains available for the microSD slot (CS 5) and expansion port (CS 27),
which share clock 18, MOSI 23 and MISO 19. The package leaves these pins and
the input-only GPIO35 header free. The demo does not access storage or expansion
devices. The UART header shares GPIO1 and GPIO3 with USB serial logging.

### RGB LED and deep sleep

Leave `hold_state` disabled on `enable_speaker_amp` (GPIO4), as it is in
`board.yaml`. On the tested E32R28T, setting `hold_state: true` on this pin
made ESPHome 2026.11.2 hold all digital GPIOs during deep sleep. The rear LED
glowed green even after the application turned it off. Removing just that
setting kept the LED dark.

The demo's Red, Green and Blue buttons each lit the expected color.
The [LCDWIKI schematic](https://www.lcdwiki.com/res/E32R28T/2.8inch_ESP32-32_Display_Schematic.pdf)
shows three 1 kΩ resistors for LED2. The tested board had different markings.

| Color | GPIO | Series resistor (marking) | Voltage drop in deep sleep with hold enabled |
| --- | --- | --- | --- |
| Red | 22 | 100 Ω (`101`) | 0 mV |
| Green | 16 | 510 Ω (`511`) | 139 mV |
| Blue | 17 | 100 Ω (`101`) | 6 mV |

Those readings imply about **333 µA through the LED alone**. A separate
deep-sleep test without GPIO hold measured 0 mV across all three resistors.

## Verification and references

YAML lint, ESPHome configuration validation and demo compilation passed with
ESPHome 2026.11.2 and ESP-IDF 5.5.6. A separate configuration extended the
touchscreen, backlight and battery sensor and added SPI3 and a second ADC input.
The five published touch samples mapped within one pixel per axis of the
example targets.

The demo worked on an E32R28T with an ESP32-D0WD-V3 revision 3.1 and 4 MB
flash on 2026-12-27. The USB upload verified at 115200 baud. Serial logs
confirmed successful startup, LVGL at 320×240, ADC initialization and live
XPT2046 touch events. LVGL logged one 109 ms operation at startup.

Hardware checks still pending include corner accuracy, the BOOT action,
external speaker output and battery voltage against a meter.

- [LCDWIKI product page and pin assignments](https://www.lcdwiki.com/2.8inch_ESP32-32E_Display)
- [Schematic](https://www.lcdwiki.com/res/E32R28T/2.8inch_ESP32-32_Display_Schematic.pdf)
- [User manual](https://www.lcdwiki.com/res/E32R28T/2.8inch_ESP32-32E_E32R28T_E32N28T_User_Manual.pdf)
- [ESPHome XPT2046 configuration](https://esphome.io/components/touchscreen/xpt2046/)
- [Amazon purchase link (B0G1M5XHDL)](https://www.amazon.com/dp/B0G1M5XHDL)
