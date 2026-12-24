# Frame

**Do next:** print one `top_1` and screw it to one `rib`. The M4 screws must cut a firm thread.

**In short:** a hollow printed base holds the electronics. Printed ribs split it into 8 bays. The acrylic stands on top between two printed uprights.

![Exploded view of the whole unit](../images/view_exploded.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Sizes, coordinates, materials |
| [Electrical](#electrical) | Which board goes where, and the room it has |

---

## Mechanical

### Materials

| Choice | Why |
| --- | --- |
| 6 mm printed plates, 8 on top and 8 below | Uses filament in hand. No MDF, primer or laser cutting (Caleb, 2026-12-23) |
| Every plate seam sits on a rib | Each plate is 243 mm or shorter, so it fits the printer |
| PETG for the ribs, top plates and `bottom_1`, `bottom_2` | They carry the clamped studs, or sit over the warm supply box |
| PLA for the cool parts | It is in hand. It softens near 55 C, so keep it away from the LED channels and supply |
| No heat-set inserts | M4 screws cut into 3.5 mm holes, M3 into 2.6 mm holes |
| Printed ribs, uprights and mounts | Complex shapes, within the 256 mm printer limit |

### Coordinates used everywhere

![x to the right, y to the back, z up](../images/frame_coords.png)

- **x = 0** is the left end of the acrylic, seen from the front.
- **y = 0** is the acrylic front. y grows toward the back.
- **z = 0** is the underside of the base.
- **Bays** are numbered 1 to 8 from the left. Each holds 4 columns.

### Inside the base

| Feature | Position, in mm |
| --- | --- |
| Cavity | z 6 to 51 (45 high), y -14 to 104 |
| Rib centers, x | 213.5, 445.5, 677.5, 909.5, 1141.5, 1373.5, 1605.5 |
| Rib opening for cables | y 2 to 62, z 17.5 to 39.5 |
| Clear floor between ribs | 192 in bays 2 to 7 |
| LED slots | 16 x 10, at x = 25 + 58k, y = 79.5 |
| Song screen | x 802.5 to 1045.5 at the front. `bottom_4` and `bottom_5` are notched 6 mm there, and 12 mm from x = 823.5 to 930 |

### Uprights

![Upright in two parts](../images/build_uprights.png)

Solid black, 7 mm thick beside the acrylic, 2 mm clear of each end.

**Tight spot:** each is made of two parts, joined by screws at z = 232, beside row 10. Only 2 mm is left to the acrylic there, so the screws must be countersunk by hand. See [Assembly](../build/ASSEMBLY.md#stack-the-rows).

### Weight and tipping

- **About 43 kg in total** (estimate): acrylic rows 26.5, prints 4.8, supply, electronics and screen 4.8, steel 4.4, riser and black box 2.9.
- About 37 kg of that is carried by the frame when it is lifted.
- **Strength, calculated, not tested:** with the lifting load doubled, the plate screws press on the PETG at about 11 MPa and the ribs see under 2 MPa. PETG is good for roughly 45 MPa.
- It tips forward at about 15 degrees, or with a 5.7 kg pull at the top. That is from an older, lighter version.
- **So:** two anti-tip straps go to the wall before it is left standing.

---

## Electrical

### Where the boards sit

![Board positions by bay](../images/frame_boards.png)

| Board | Place |
| --- | --- |
| Main board | Bay 5, on the tray |
| Bay boards 1, 2, 3, 4, 7, 8 | Their own bays. Board 4 sits left of center, to leave room for the floor slot and splices |
| Bay boards 5 and 6 | Both in bay 6, because the main board fills bay 5 |

### Room for each board

| | Main board | Bay board |
| --- | --- | --- |
| Size | 128 x 84 mm | 90 x 58 mm |
| M3 holes | (+/-36, +/-36) from the center | (5, 4.5), (85, 4.5), (5, 53.5), (85, 53.5) from the rear left corner, seen from above |
| Tallest part above the board | 18 mm. Only 16.6 mm in the strip 13.7 to 28.3 mm back from the front edge, under the trunk B channel | 18 mm |
| Rear edge | USB, audio, 5 V | Network jack, trunk terminal |
| Front edge | Kept clear for pins 31 and 32 | Column terminals |

- Both sit on 5 mm standoffs. Main board solder tails stay under 5 mm.
- **Height limit:** the studs end 27 mm above the floor (z = 33). A bay board is 24.6 mm tall in total, so it fits.

### Reach the fuses

Unscrew that bay's back cover (4 screws). No wires are fixed to the covers.

---

**Next topic:** [Enclosure](ENCLOSURE.md)
