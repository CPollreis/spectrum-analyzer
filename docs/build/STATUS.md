# Status

**Do next:** print `cad/print/slot_jig.stl` and `cad/print/slot_jig_wall.stl`. They are for the [printed fit check](CUTTING_AND_PRINTING.md#1-printed-fit-check).

Updated 2026-12-23.

## Done

- [x] All 20 acrylic rows are in hand
- [x] Frame, wiring and enclosure are modeled in CAD
- [x] Both boards are designed (main board rev C, bay board rev B) and pass KiCad's checks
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
| Anything in the [song screen list](#waiting-for-the-song-screen) | Measure a real screen with both cables plugged in. Test the ribbon fold |
| Black box backing (`proposed_backing_1`, `proposed_backing_2`) | Also test one panel pin in scrap 2x6 |
| Any black box acrylic | Try the black film or paint and the tape on a scrap |
| Supply box | Dry-fit the real parts |

**Printing and buying**

| Before you | Do this |
| --- | --- |
| Print all LED channels | Pass the printed fit check |
| Print all wall clips, stops and latches | [Try one of each](CUTTING_AND_PRINTING.md#try-one-first) |
| Order the main board | Have a person review rev C (C7 moved, screen connector J14) |
| Order boards | Do the [order checks](../../hardware/README.md#1-order) |
| Buy 12 WAGOs | [Test one](../design/POWER.md#splices) |
| Buy 8 network cables | [Try one](../design/CONTROLLER.md#data-cables) in a bay |

**Powering up**

| Before you | Do this |
| --- | --- |
| Fit any bay fuse | Meter the polarity |
| Light the full display | Add both [current caps](../design/LEDS.md#current-caps) |
| Leave it running | Check the [supply temperature](../design/POWER.md#keep-it-cool) |

### Waiting for the song screen

| Kind | Files or parts |
| --- | --- |
| MDF | `bottom_3`, `front_2`, `front_3`, `proposed_backing_1`, `proposed_backing_2` |
| Sheets that contain them | `sheet_2` (`bottom_3`, `front_2`) and `sheet_3` (`front_3`) |
| Acrylic | `proposed_skin_fronts` and the window in the black layer |
| Wood | Riser block 3, and the pin holes in every block |
| Prints | `proposed_screen_bracket`, `proposed_screen_plate`, `proposed_helper_plate` |

### Not affected by the screen

The other checks on this page still apply.

- **Cut:** `sheet_1`, `backwall_1`, `backwall_2`, `proposed_skin_sides`, and riser blocks 1, 2, 4 and 5 without pin holes.
- **Cut from their own files, not from the sheets:** `bottom_1`, `bottom_2`, `bottom_4`, `bottom_5`, `front_1`, `front_4` and `back_1` to `back_4`.
- **Print:** everything except the three screen parts.

## Open questions

| Topic | Question |
| --- | --- |
| Enclosure | Song screen: layout A is in the CAD. Caleb still has to confirm it. How deep are the real plugs, and how deep is the M2.5 thread in the standoffs? |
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
| Controller | The microSD card is reached from the front, behind the song screen. This replaces the opening in `front_3` (2026-12-23) |
| Enclosure | Black back wall, 2x6 riser, black acrylic box (2026-12-22) |
| Enclosure | A 10.1 in song screen in the middle of the front, behind clear acrylic blacked out from behind (2026-12-23) |
| Testing | A printed fit check replaces the one-bay mock-up (2026-12-23) |
