# Status

**Do next:** print `cad/print/slot_jig.stl` and `cad/print/slot_jig_wall.stl`. They are for the [printed fit check](CUTTING_AND_PRINTING.md#1-printed-fit-check).

Updated 2026-12-23.

## Done

- [x] All 20 acrylic rows are in hand
- [x] Frame, wiring and enclosure are modeled in CAD
- [x] Both boards are designed (rev B) and pass KiCad's checks
- [x] One lower LED channel passed on the clip jig, with about 1 mm of play

## To do, in order

- [ ] Printed fit check
- [ ] Laser coupon
- [ ] Order the boards
- [ ] Cut the MDF and print the rest
- [ ] Test the boards, then [assemble](ASSEMBLY.md)

The FFT code can start any time: [FFT plan](../../firmware/FFT_PLAN.md).

## On hold: do the check first

**Cutting**

| Before you cut | Do this |
| --- | --- |
| Any MDF | Ask the school lab about bed size, 6 mm MDF and outside material |
| `sheet_1` (top plates) | Pass the printed fit check and the coupon |
| `sheet_2` | Pass real cables through both [printed grommets](CUTTING_AND_PRINTING.md#test-the-grommets) |
| Black box backing | Test one panel pin in scrap 2x6 |
| Supply box | Dry-fit the real parts |

**Printing and buying**

| Before you | Do this |
| --- | --- |
| Print all LED channels | Pass the printed fit check |
| Print all wall clips, stops and latches | [Try one of each](CUTTING_AND_PRINTING.md#try-one-first) |
| Order boards | Do the [order checks](../../hardware/README.md#1-order) |
| Buy 12 WAGOs | [Test one](../design/POWER.md#splices) |
| Buy 8 network cables | [Try one](../design/CONTROLLER.md#data-cables) in a bay |

**Powering up**

| Before you | Do this |
| --- | --- |
| Fit any bay fuse | Meter the polarity |
| Light the full display | Add both [current caps](../design/LEDS.md#current-caps) |
| Leave it running | Check the [supply temperature](../design/POWER.md#keep-it-cool) |

## Open questions

| Topic | Question |
| --- | --- |
| LEDs | Should each column get [its own protection](../design/LEDS.md#open-one-column-is-not-protected-on-its-own)? Waiting for the human reviewer |
| LEDs | How hot do the channels get? Test later, then set the column current |
| Power and audio | Which fuse holders, RCA sockets and USB cables? |
| Frame | Can a bottom plate come off from below, to reach the bay boards? |
| Acrylic | Can the lower stud nut beside a rib be held and tightened? Check before row 1 goes on |

## Settled, do not reopen

| Topic | Decision |
| --- | --- |
| LEDs | TE plugs replace the JST SM and stay above the top plate (2026-12-23) |
| LEDs | No heat test step and no per-column cap for now (2026-12-23) |
| Power | Supply box layout E, with plain blade fuses. E-fuses go on the boards (2026-12-22) |
| Power | TE plugs replace the SB50 and Powerpole. Trunk fuses are 20 A (2026-12-23) |
| Audio | Denon TAPE OUT (2026-12-21). FFT sizes 4096 and 1024 (2026-12-22) |
| Controller | No brightness knob (2026-12-21). No Program button (2026-12-22) |
| Acrylic | 9 mm thick, no more measuring (2026-12-23) |
| Frame | All cables go through the floor. No I/O plate (2026-12-22) |
| Enclosure | Black back wall, 2x6 riser, black acrylic box (2026-12-22) |
| Testing | A printed fit check replaces the one-bay mock-up (2026-12-23) |
