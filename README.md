# Gaming mouse V1

A wireless gaming mouse designed from scratch: the circuit, the board, a 3D-printable shell and a first hardware-test program.

> **Status: designed, not built.** The board has not been ordered and the shell has not been printed. It passes KiCad's checks, but nothing here has been tested on real hardware.

![3D view of the circuit board](docs/board.png)

## The board

48 × 90 mm, two layers, drawn in KiCad 10.

| Job | Part |
|---|---|
| Processor and radio | Raytac MDBT50Q-1MV2 (Nordic nRF52840) |
| Motion sensor | PixArt PAW3395 |
| Battery charging | Microchip MCP73871, charging from USB-C |
| 3.0 V main supply | Torex XC6220B301 |
| 1.9 V sensor supply | TI TLV70019 |
| USB protection | USBLC6-2SC6 and SMAJ5.0A |
| Left and right click | Omron D2FC-F-7N |
| Scroll wheel | Alps EC10E1220501, 24 steps per turn |
| Other controls | Two side buttons, DPI button, scroll click, on/off switch |
| Programming | Tag-Connect TC2030 pads on the back |

- [Schematic (PDF)](docs/schematic.pdf)
- [Parts list (CSV)](docs/bom.csv)
- [Top view](docs/board-top.png) and [routing on both sides](docs/routing.png)

KiCad's rule checks report no errors, no unconnected pins and no differences between schematic and board. They do give seven warnings: five footprints differ from their library copies, and two are about the ground pins of the charging chip. Two custom rules allow tighter spacing at the sensor cutout (0.45 mm) and the USB-C locating holes (about 0.2 mm). **Confirm both with the board maker before ordering.**

Tracks were routed with FreeRouting, then checked in KiCad.

## The shell

![Shell from several angles, with the board inside](shell-cad/v8/preview.png)

Two printed parts, about 62 × 118 × 39 mm, a 24 mm scroll wheel, two side buttons, a DPI button, and a slider that brings the on/off switch to the bottom. A Python script builds them in FreeCAD and reads the hole and switch positions from the KiCad board, so the script can be rerun when the board changes. See [shell-cad](shell-cad/README.md).

## The firmware

A Zephyr program for checking a newly built board: buttons, wheel, sensor connection and battery reading. **It is not mouse firmware yet.** It doesn't move the cursor or use the radio. See [firmware](firmware/README.md).

## Open it

Open `GAMING-MOUSE-V1.kicad_pro` in KiCad 10. The project's own symbols and footprints are in `lib`, along with the 3D models that KiCad doesn't supply.

## Check it

```
python tools/check.py
```

This reruns KiCad's checks, compares the firmware's 14 pins and the parts list with the schematic, and runs the button and wheel tests. It changes nothing. It needs KiCad 10, and a C compiler for the last part.

## Still to do

This is a digital design for now. No parts have been bought and nothing has been printed, so the steps that need real parts come later.
- Check the height between the sensor lens and the board with real parts. The shell uses 3.4 mm, from PixArt's drawing for a sensor with the same lens.
- Buy and test a battery. A 502535 pack (3.7 V, 400 mAh) with a protection board should fit the shell and the charger.
- Test a full charge. The mouse and the battery share the 100 mA from USB, so charge with the mouse switched off. The switch turns off the 3.0 V supply; it doesn't cut the battery off completely.
- Order a board and run the hardware test.
- Write the real firmware: tracking, USB mouse and wireless.

## Credits

The PAW3395 footprint comes from [badjeff/paw3395-pcb](https://github.com/badjeff/paw3395-pcb), under the CERN-OHL-P v2 licence included beside it. Other downloaded symbols, footprints and 3D models belong to their makers and stay under their terms.
