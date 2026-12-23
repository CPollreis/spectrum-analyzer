# Spectrum Analyzer

**Do next:** open [Status](docs/build/STATUS.md). It gives one next step.

A physical audio spectrum analyzer: 32 columns by 20 rows of acrylic, lit by 640 LEDs.

![Frame render](cad/render/frame_iso.png)

## How it works

1. The Denon receiver sends audio to the main board.
2. The Teensy turns it into 32 column heights.
3. Eight bay boards send data and 5 V to the LEDs, four columns each.
4. The LEDs light the acrylic rows from behind.

## Design: pick a topic

Each topic has the same sections: **Mechanical, Electrical, Firmware**. A section is left out if the topic has none.

| Topic | Mechanical | Electrical | Firmware |
| --- | --- | --- | --- |
| [LEDs](docs/design/LEDS.md) | [Mounting, plugs](docs/design/LEDS.md#mechanical) | [Current, why 8 bay boards](docs/design/LEDS.md#electrical) | [Pixel order, current caps](docs/design/LEDS.md#firmware) |
| [Power](docs/design/POWER.md) | [Supply box, cables](docs/design/POWER.md#mechanical) | [Fuses, wire, plugs](docs/design/POWER.md#electrical) | [Limits](docs/design/POWER.md#firmware) |
| [Audio](docs/design/AUDIO.md) | [Sockets](docs/design/AUDIO.md#mechanical) | [Input, converter, hum](docs/design/AUDIO.md#electrical) | [Samples, FFT settings](docs/design/AUDIO.md#firmware) |
| [Controller](docs/design/CONTROLLER.md) | [Mounting, data cables](docs/design/CONTROLLER.md#mechanical) | [Board power, buffers](docs/design/CONTROLLER.md#electrical) | [Pins, timing](docs/design/CONTROLLER.md#firmware) |
| [Acrylic](docs/design/ACRYLIC.md) | [Rows, studs, finish](docs/design/ACRYLIC.md#mechanical) | | |
| [Frame](docs/design/FRAME.md) | [Base, ribs, coordinates](docs/design/FRAME.md#mechanical) | [Where boards sit](docs/design/FRAME.md#electrical) | |
| [Enclosure](docs/design/ENCLOSURE.md) | [Back wall, riser, black box](docs/design/ENCLOSURE.md#mechanical) | [Air flow](docs/design/ENCLOSURE.md#electrical) | |

## Build: pick a job

| Job | Guide |
| --- | --- |
| Print, cut and finish parts | [Cutting and printing](docs/build/CUTTING_AND_PRINTING.md) |
| Order and test the boards | [Boards](hardware/README.md) |
| Put it together | [Assembly](docs/build/ASSEMBLY.md) |
| Write the FFT | [FFT plan](firmware/FFT_PLAN.md) |
| Get code running on real hardware | [Bring-up](firmware/BRINGUP.md) |

## Rebuild the CAD

Needs Python 3 and `sculta` on your PATH.

1. Edit `cad/common.sculta` (part shapes) or `cad/build.py` (positions and cut parts).
2. Run `python3 -I cad/build.py`.
3. Run `python3 -I cad/viewer.py`, then open `cad/viewer.html`.

- **Do not hand edit** `cad/frame.sculta`, `cad/cut/`, `cad/print/` or `cad/render/`. They are generated.
- The riser and black box use `cad/riser_check.py` and `cad/riser_cut.py`.
