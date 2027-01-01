# Mouse shell

A test-fit model, not a finished design. All sizes are at the top of `make_shell_v8.py`. The curves are original; nothing is traced or imported from another product.

To rebuild it (about a minute), run this in this folder:

    & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" make_shell_v8.py

The script reads the KiCad board without changing it and replaces the files in `v8`. If the board changes, also export a new `board-routed.step` from KiCad, with the origin at the board's bottom-left corner.

| File in `v8` | What it is |
|---|---|
| `shell.FCStd` | FreeCAD model with the shell, base and board |
| `top_shell.stl`, `base.stl` | For printing |
| `top_shell.step`, `base.step` | For editing in other CAD programs |
| `check_report.txt` | Fit, overlap and wall thickness results |

## Measure before a final print

| Setting | Now | Why |
|---|---|---|
| `LENS_TO_PCB` | 3.4 mm | **Critical.** It sets the height of the whole board and is an assumption. Measure it with the real sensor and lens |
| `SENSOR_OPEN` | 9 × 12 mm | Copy the opening from the lens datasheet |
| `WHEEL_D`, `WHEEL_W` | 24 × 6 mm | No wheel chosen yet. It needs a shaft that fits the encoder |
| `SW_H` | 7.35 mm | Measure a real main switch |
| `FOOT_T` | 0.8 mm | Use the thickness of the feet you buy |
| `USB_OPEN` | 12.8 × 6.8 mm | Check it against your cable's plastic grip |
| `PILOT_D` | 1.6 mm | Test M2 screws in your material first |

## Known limits

- The check report finds no overlaps, but a few spots of the top shell are thin: 0.57 mm at the thinnest, against 1.6 mm normally.
- Side buttons, DPI button, wheel support, battery space and feet recesses are not done.
- Button feel, hook strength and hinge life are not calculated.

## Printing

- Use PETG or nylon rather than PLA, because the buttons and hooks bend.
- **Base:** flat side down, no supports.
- **Top shell:** open side down, with tree supports inside. The chin and tail may need them too. Keep supports out of the button gaps.
- Print the base first, and check that the board, lens and USB-C fit.

## Assembly

1. Put the lens and board on the base, then fit two M2 × 5 screws at the front, from above.
2. Press the shell on until the two front hooks click.
3. Fit two M2 × 10 screws at the rear, from below.

Keep metal, including the battery, away from the antenna: right side, 28 to 54 mm from the rear.
