# Hardware

| Path | Contents |
| --- | --- |
| `DESIGN.md` | Start here: connections, interfaces, pin map, power and mechanical limits |
| `INTERFACE.md` | For firmware: samples in, pixels out, pin list and bring-up checklist |
| `main_board/` | Teensy 4.1, audio input and LED data. 128 x 84 mm, 4 layers, 1 needed |
| `bay_board/` | Fused power and data for 4 LED columns. 90 x 58 mm, 2 layers, 8 needed |
| `notes/` | Calculations, part choices, interface explanations and reading links |
| `MECHANICAL_HANDOFF.md` | History of the CAD handoff. `SPECS.md` is current |

Each board folder has the KiCad 10 project, a schematic PDF, renders and a `fab/` folder with the gerber zip, BOM, placement file and hand-fit list.

Status: rev B of both boards adds e-fuses and passes KiCad's checks. Rev A was reviewed by AI only. No person has reviewed either board yet. Nothing is built or tested.

## Test before trusting
- Denon TAPE OUT level: at most 2.7 Vrms, and unaffected by the volume knob.
- PCM1863 running from its reset defaults without I2C setup.
- 5 V supply starting up with all boards connected.
- Current of one LED column at full white, to set the firmware's 24 A total cap and 3.75 A cap per bay.
- Main board e-fuse: 5 V reaches the +5V test point, and the board stays off with a current-limited supply reversed. Do it before fitting the Teensy.
- Bay e-fuse: no trip at the 3.75 A bay cap (uncapped full white is about 4.8 A and may trip it, because it can trip from about 4.5 A), trip on a deliberate short, reset after 10 s off. Do it on one bay first.
- Trunk voltage at each bay under load, to catch a poor splice that a no-load reading would miss.
