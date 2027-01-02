# Mouse shell

A test-fit model, not a finished design. All sizes are at the top of `make_shell_v8.py`. The curves are original; nothing is traced or imported from another product.

To rebuild it (about three minutes), run this in this folder:

    & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" make_shell_v8.py

The script reads the KiCad board without changing it and replaces the files in `v8`. If the board changes, also export a new `board-routed.step` from KiCad, with the origin at the board's bottom-left corner.

| File in `v8` | What it is |
|---|---|
| `shell.FCStd` | FreeCAD model with the shell, base and board |
| `top_shell.stl`, `base.stl`, `wheel.stl`, `power_slider.stl`, `side_buttons.stl`, `dpi_button.stl` | For printing |
| `top_shell.step`, `base.step`, `wheel.step`, `power_slider.step`, `side_buttons.step`, `dpi_button.step` | For editing in other CAD programs |
| `check_report.txt` | Fit, overlap and wall thickness results |

## Measure before a final print

| Setting | Now | Why |
|---|---|---|
| `LENS_TO_PCB` | 3.4 mm | **Critical.** It sets the height of the whole board and is an assumption. Measure it with the real sensor and lens |
| `SENSOR_OPEN` | 9 × 12 mm | Copy the opening from the lens datasheet |
| `AXLE_HEX` | 1.6 mm | The six-sided hole in the Alps encoder's 3D model is 1.72 mm. Test the fit with the real encoder |
| `SW_H` | 7.35 mm | Measure a real main switch |
| `SIDE_KNOB` | 23.95 mm | Where the side switches' knobs end, from their 3D model. It sets the 0.1 mm gap to the buttons |
| `CLICK_TOP` | 7.3 mm | Height of the scroll click switch, from its part name. The wheel's axle rests just above it |
| `BATTERY` | 25 × 37 × 6 mm | Room for the battery, including its protection board. Measure yours before you print |
| `PWR_TRAVEL` | 2.0 mm | Room for the on/off switch's lever. It moves 1.6 ± 0.2 mm (MSK12C02 datasheet, section 4.2), so this leaves 0.2 mm spare |
| `FOOT_T` | 0.8 mm | Use the thickness of the feet you buy |
| `USB_OPEN` | 12.8 × 6.8 mm | Check it against your cable's plastic grip |
| `PILOT_D` | 1.6 mm | Test M2 screws in your material first |

## Known limits

- The check report finds no overlaps, but a few spots of the top shell are thin: about 0.5 mm at the thinnest, against 1.6 mm normally.
- The wheel's axle turns the encoder on the right. Its left end rests on the scroll click switch and is guided by a small fork. To click, the axle has to tilt about 1 degree in the encoder's hole. The encoder's product page gives no limit for tilt, and the tilt puts a sideways load on its shaft. Test this with the real parts. If it binds, the axle needs a flexible joint at the encoder.
- No battery has been chosen. The board charges at about 100 mA (R3, 10 kΩ) and stops after about 6 hours, so about 400 mAh is a sensible size. Check that your battery allows this, and test a full charge.
- Feet recesses are not done.
- The two side buttons sit 0.5 mm apart inside the shell, so clean up the print there.
- Button feel, hook strength and hinge life are not calculated.

## Printing

- Use PETG or nylon rather than PLA, because the buttons and hooks bend.
- **Base:** flat side down, no supports.
- **Top shell:** open side down, with tree supports inside. The chin and tail may need them too. Keep supports out of the button gaps.
- **DPI button:** standing up, on its wide end.
- **Wheel:** flat on its left side, with supports. The axle is only 1.6 mm thick, so resin or a metal axle may be needed.
- Print the base first, and check that the board, lens and USB-C fit.

## Assembly

1. Hook the power slider onto the board's left edge, with its notch over the switch's lever. Lower the board, lens and slider onto the base together, so the slider's pad drops into its slot, then fit two M2 × 5 screws at the front, from above.
2. Put each side button through its opening from the inside, and glue only the pad at its end onto the peg in the wall. The rest has to stay free, because the thin strip next to the pad bends when you press.
3. Tape the battery to the ribs under the roof, and solder its wires to J3. Check the polarity first.
4. Turn the shell upside down and drop the DPI button into its tube, rim last. Its higher edge goes towards the rear.
5. Lower the board and base onto the upside-down shell, so the fork slides over the wheel's axle. Press until the two front hooks click.
6. Fit two M2 × 10 screws at the rear, from below.

Keep metal, including the battery, away from the antenna: right side, 28 to 54 mm from the rear.
