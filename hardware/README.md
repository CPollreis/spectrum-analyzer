# Hardware

| Path | Contents |
| --- | --- |
| `DESIGN.md` | Start here: connections, interfaces, pin map, power and mechanical limits |
| `main_board/` | Teensy 4.1, audio input and LED data. 128 x 84 mm, 4 layers, 1 needed |
| `bay_board/` | Fused power and data for 4 LED columns. 90 x 58 mm, 2 layers, 8 needed |
| `notes/` | Calculations, part choices, interface explanations and reading links |
| `MECHANICAL_HANDOFF.md` | History of the CAD handoff. `SPECS.md` is current |

Each board folder has the KiCad 10 project, a schematic PDF, renders and a `fab/` folder with the gerber zip, BOM, placement file and hand-fit list.

Status: rev A, checked in KiCad and independently reviewed. Not yet built or tested.

## Test before trusting
- Denon TAPE OUT level: at most 2.7 Vrms, and unaffected by the volume knob.
- PCM1863 running from its reset defaults without I2C setup.
- 5 V supply starting up with all boards connected.
- Current of one LED column at full white, to set the firmware's 24 A cap.
