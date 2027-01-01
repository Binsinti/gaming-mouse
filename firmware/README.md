# GAMING-MOUSE-V1 hardware test

Checks the buttons, scroll wheel, sensor connection and battery reading on a newly built board. Results appear on a serial port over USB-C. It does not act as a mouse, so it won't move the cursor.

## Before the first power-up

Do these with a multimeter, before connecting the battery:

1. No power: check there is no short from VBUS, SYS, 3V0 or +1V9 to GND.
2. Power from USB with a current limit if you can (about 100 mA). Leave the battery off.
3. Check 3V0 reads about 3.0 V and +1V9 reads about 1.9 V. **If +1V9 is above 2.1 V or 3V0 is above 3.3 V, unplug at once:** those are the sensor's absolute limits.
4. Check the battery wire polarity before connecting it: J3 pin 1 (square pad) is BAT+.

## Build

Built and checked with Zephyr 4.1.0 and Zephyr SDK 0.17.0. Follow Zephyr's Getting Started guide, then from this folder:

```
west build -p
```

The board definition is in `boards/custom/gaming_mouse_v1`.

## Load it onto the board

You need an SWD debug probe (a J-Link, or an nRF52840 DK used as a probe) and a Tag-Connect TC2030-NL cable for J2. J2 is on the back of the board. The board must be powered while you do this.

```
west flash
```

A new Raytac module may be locked. If so, run `west flash --recover`, which erases it first.

## Run the test

1. Plug in USB-C and open the new serial port in any terminal (PuTTY, VS Code Serial Monitor). Any speed works. The program waits for the terminal to signal it is connected (DTR on).
2. The sensor and battery are checked straight away.
3. Press every button and turn the wheel.

| Type | To |
|---|---|
| `s` | Test the sensor again |
| `b` | Read the battery again |
| `h` | Run all the checks again |

## What a good board does

| Part | Expected |
|---|---|
| SW9-SW14 | One `pressed` and one `released` line per click, with the right name |
| Wheel | One line per click of the wheel, 24 per full turn, `+1` one way and `-1` the other |
| Sensor | `SENSOR PASS` |
| Battery | Close to a multimeter reading. Without a battery the number means nothing |

If SW9 or SW10 shows `pressed` while untouched and `released` when clicked, the switch uses its normally closed contact and the wiring needs changing.

## Limits

- The sensor test only reads the ID. It does **not** test tracking: PixArt's startup settings are not in the PDF in this project.
- The sensor's register addresses, expected ID (0x51 / 0xAE) and SPI mode are commonly used values, not confirmed from a PixArt document. If you see `CHECK` or `FAIL`, consider that as well as the soldering.
- Bluetooth/2.4 GHz, charging and sleep current are not tested.
- The USB ID is Zephyr's test ID. Don't ship a product with it.

## PC test

`tests/test_input_logic.c` tests the debounce and wheel decoding without hardware:

```
cc -Isrc tests/test_input_logic.c -o input_test
```
