# Boards

**Do next:** settle the open [column protection](../docs/design/LEDS.md#open-one-column-is-not-protected-on-its-own) question. It is the last design question before ordering.

**Status:** the main board is at rev C and the bay board is at rev B. Both pass KiCad's checks. Nothing is ordered, built or tested. Rev B went to a human reviewer. Nobody has reviewed main board rev C yet.

| Board | What it does | Size | Needed |
| --- | --- | --- | --- |
| `main_board/` | [Teensy](../docs/design/CONTROLLER.md), [audio input](../docs/design/AUDIO.md), LED data | 128 x 84 mm, 4 layers | 1 |
| `bay_board/` | [Fused power and data](../docs/design/LEDS.md#electrical) for 4 columns | 90 x 58 mm, 2 layers | 8 |

| Main board | Bay board |
| --- | --- |
| ![Main board 3D](../docs/images/board_main_3d.png) | ![Bay board 3D](../docs/images/board_bay_3d.png) |
| ![Main board top](main_board/main_board_top.png) | ![Bay board top](bay_board/bay_board_top.png) |
| ![Main board bottom](main_board/main_board_bottom.png) | ![Bay board bottom](bay_board/bay_board_bottom.png) |

Each folder has the KiCad 10 project, a schematic PDF, renders and a `fab/` folder with the order files.

---

## 1. Order

**First order:** 5 main boards (rev C) with 2 assembled, and 5 bay boards (rev B) with all 5 assembled. JLCPCB Economic assembly, top side only.

1. Upload the gerber zip, BOM and `*_jlcpcb.csv` placement file from each `fab/` folder.
2. Leave main board D4 to D7 unfitted.
3. In the JLCPCB preview, check pin 1 of every chip. Main board U8 and bay board U2 matter most. Check main board J14 too: its three small pads must sit on the Teensy side. Its placement angle has never been checked in the preview.

**Do not replace the `*_jlcpcb.csv` files with a fresh KiCad export.** They hold rotation fixes for U1 to U6 and D1 (main board) and U1 (bay board). The e-fuses need none.

Through-hole parts are in the hand-fit lists. You solder those.

---

## 2. Test the main board

![Main board with its parts labelled](../docs/images/board_main.png)

1. Leave the Teensy out. Connect a current-limited 5 V supply. The +5V test point must read 5 V.
2. Reverse the supply. The board must stay off.
3. [Cut the VUSB-VIN trace](../docs/design/CONTROLLER.md#cut-the-vusb-vin-trace) and fit the Teensy.
4. Check that the ADC runs without setup, using its [status registers](../docs/design/AUDIO.md#adc-status-registers).
5. Measure the Denon TAPE OUT. It must be 2.7 Vrms at most, and the volume knob must not change it.

## 3. Test one bay board

![Bay board with its parts labelled](../docs/images/board_bay.png)

1. Run it at the 3.75 A cap. The e-fuse must not trip.
2. Short an output on purpose. The e-fuse must trip.
3. Turn 5 V off for 10 s. It must work again.
4. Measure one column at full white. Use it to correct the [current caps](../docs/design/LEDS.md#current-caps).

Uncapped full white is about 4.8 A and may trip the e-fuse. That is expected.

## 4. Test the whole system

1. Turn on 5 V with all boards connected. The supply must start.
2. Measure the trunk voltage at each bay under load. A poor splice only shows up under load.

---

**Need a calculation?** [Audio and power](notes/audio_power.md), [Teensy](notes/teensy_interfaces.md).
