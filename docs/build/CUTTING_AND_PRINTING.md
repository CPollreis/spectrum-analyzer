# Cutting, printing and finishing

**Do next:** print the three parts for the fit check below.

| Part | Job |
| --- | --- |
| 1 | [Printed fit check](#1-printed-fit-check) |
| 2 | [Choose the filament](#2-choose-the-filament) |
| 3 | [Print the parts](#3-print-the-parts) |
| 4 | [Finish the acrylic](#4-finish-the-acrylic) |
| 5 | [Make the black acrylic box](#5-make-the-black-acrylic-box) |

---

## 1. Printed fit check

![LED channel standing in the printed jig](../images/fit_check.png)

**Goal:** prove that one LED channel, its wires and its plug fit, before printing the 8 top plates.

**Print** (white is fine, no supports):
- `slot_jig.stl`, 110 x 52 x 164 mm, standing
- `slot_jig_wall.stl`, flat
- one `led_lower`

**Also get:** a 10-LED strip piece with three 22 AWG wires, a three-wire pigtail, and one sample TE column plug pair.

1. Measure the printed slot. File it to 16.0 x 10.0 mm if it is small.
2. Rest the jig on two equal stacks of books, 60 mm or taller, with the slot between them.
3. Put the tail down the slot with 3 wires in front and 6 behind, then take it out. Do this five times.
4. Stand the joined plug behind the channel, with the wall in its groove.
5. Lift the wall out and unplug the joint by hand.

**Pass if:**
- [ ] No wire is pinched or scraped
- [ ] The plug comes apart by hand
- [ ] The channel has 0.5 mm of play or less

**Too much play?** Tighten the hooks 0.5 mm or add foam tape.

This does not test a real stack of rows. Check that on the first real column.

---

## 2. Choose the filament

![The 16 printed plates of the base](../images/base_tiles.png)

Weights are sliced in Bambu Studio and include 10% waste. **Buy only one spool: black PETG.**

| Filament | Parts | Needs |
| --- | --- | --- |
| White PETG, 1 spool | Ribs, `bottom_1`, `bottom_2`, tray, trunk channel, grommets, standoffs, latches, panel pins, screen holder parts | 0.89 kg |
| Translucent PETG, 1 spool | `top_1` to `top_8` | 0.92 kg |
| Black PETG, 1 spool | All LED channels, `spacer`, `lock_sleeve`, `nut_shim`, `wall_clip`, `wall_stop` | 0.92 kg |
| PLA, any color | `bottom_3` to `bottom_8`, uprights, covers, back wall, `wall_joiner`, `pin_plate_*`, `panel_pad`, `nut_cap` | 2.6 kg |

- **All three PETG spools are nearly used up.** Print the jigs in PLA. If PETG runs short, `bottom_1` can wait for more, but do not swap the ribs, top plates or LED channels to PLA.
- **Black look:** use black PLA for the uprights, covers, back wall and caps if there is enough. Otherwise paint them flat black.
- **Paint the upper face of every top plate flat black.** It shows through the clear rows.
- **Do not mix PLA and PETG in one part.** They do not stick to each other.

### Test the grommets

1. Pass the six real 5 V wires through a printed `grommet`.
2. Pass the real micro-USB plug and audio cables through a printed `grommet_io`.

Both must fit before `bottom_4` and `bottom_5` are printed.

---

## 3. Print the parts

Printer: Bambu Lab P1S. Files are in `cad/print/`.

### Try one first

| Part | Test |
| --- | --- |
| One M4 and one M3 screw in a `rib` | The thread is firm, also after five times in and out |
| `lock_sleeve`, `nut_shim`, `nut_cap` | On a real M8 nut. The nut must stay below the top of the sleeve |
| `backwall_l1`, `backwall_u1` | Lie flat, and joined by `wall_joiner` clips |
| `wall_clip` | Grip and snap force on a printed spacer |
| `wall_stop`, `wall_latch` | On `top_1`, with `backwall_l1` |
| `backwall_l8` | It is 251.4 mm long. Check in the slicer that it fits the plate |
| `proposed_panel_pin` | In scrap 2x6 |

### How many

![Every printed part](../images/parts_print.png)

**LED channels:** black PETG Basic, on their backs as exported, no supports. About 430 g in total, 13 g per column.

| Part | Count |
| --- | --- |
| `led_lower`, `led_upper` | 30 each |
| `led_lower_left`, `led_lower_right`, `led_upper_left`, `led_upper_right` | 1 each |

**How to print**

| Part | Orientation and settings |
| --- | --- |
| Top plates, `bottom_1`, `bottom_2` | As exported, 5 walls, 25% infill. The walls carry the stud nuts |
| Ribs | On their side, 4 walls, 25%, with support (about 9 g each) |
| Uprights | Flat, outside face with the nut pockets down, 4 walls, 25%, no support. Not standing as exported |
| Panel pins | Head down, no support |
| Grommets | As exported, with support (about 2.5 g each) |
| Everything else | As exported, 3 walls, 15%, no support |

About 140 hours of printing in total (estimate).

**Frame**

| Part | Count |
| --- | --- |
| `rib` | 7 |
| `top_1` to `top_8`, `bottom_1` to `bottom_8` | 1 each |
| The four `upright_*` files | 1 each. Use the current files, they have pockets for the channel fingers |
| `standoff` | 36 |
| `tray`, `trunk_channel`, `grommet`, `grommet_io` | 1 each |

**Acrylic stack**

| Part | Count |
| --- | --- |
| `spacer` | 558 |
| `lock_sleeve`, `nut_shim`, `nut_cap` | 31 each |

**Enclosure**

| Part | Count |
| --- | --- |
| `cover_left`, `cover_mid`, `cover_right` | 1, 6, 1. Flat, flutes up, no supports |
| `backwall_l1` to `l8`, `backwall_u1` to `u8` | 1 each |
| `wall_joiner` | about 40 |
| `pin_plate_left`, `_a`, `_b`, `_right` | 1, 2, 2, 1 |
| `panel_pad` | 8 |
| `wall_clip` | 16 |
| `wall_stop`, `wall_latch` | 8 each |
| `proposed_panel_pin` | 12 |
| `proposed_screen_bracket`, `proposed_screen_plate`, `proposed_helper_plate` | 1 each. **On hold** until a real screen is measured |

---

## 4. Finish the acrylic

![One row: the front edge is the one to frost](../images/acrylic_row.png)

Frost only the 50 x 9 mm fronts. The slot walls must stay clear and smooth.

**Test on offcuts first:**

1. Sand one front with 220, then 400 grit.
2. Sand a second one the same way and add a matte clear spray labelled safe for acrylic. Keep a third one clear.
3. Compare them lit from behind.
4. Look again after a day. Solvent spray can crack laser-cut edges.

**Then do the rows:**

1. Stack them with no gaps, film still on. Mask the slots.
2. Sand all the fronts together with an orbital sander.
3. If the spray won, apply several thin coats.

The method is from [this video](https://youtu.be/vpWOu1kNCAI), 12:35 to 13:55. It uses 400 to 600 ml for 28 columns. The grit and spray type are not confirmed.

---

## 5. Make the black acrylic box

![Fronts, pin plates and side pieces](../images/enclosure_box.png)

**On hold:** the fronts and block 3 wait until a real screen is measured with both cables in. See [Status](STATUS.md#on-hold-do-the-check-first).

What it is and why: [Enclosure](../design/ENCLOSURE.md#black-acrylic-box-fronts). It is drawn by `cad/riser_cut.py`.

**Cut**

1. Test one `proposed_panel_pin` in scrap 2x6.
2. Cut the three fronts from one solid black 24 x 48 in cast sheet, 3 mm (`proposed_skin_fronts.dxf`), and cut the leftover in half. Leave the film on.
3. Laser one side from each half (`proposed_skin_sides.dxf`).
4. Cut block 3 to 125 mm deep.

**Screen hole, middle panel**

1. Measure the real glass first. The hole is the glass plus 1 mm on every side: 241 x 149 mm for the maker's 239 x 147 mm.
2. Mark it. Seen from the front, its lower left corner is 357.5 mm from the left edge and 6 mm up. **From the back, measure the 357.5 from the right.**
3. Laser the hole if the panel (927 x 161 mm) fits the machine. By hand: drill a 4 mm hole in each corner, so the corners are round, then cut between them and file to the line. Practise on a scrap.
4. Support the 6 mm strips above and below the hole while cutting. They are the weak spot.

**Fit**

1. Put the riser blocks in their final place. Drill the pin holes in blocks 1, 2, 4 and 5 through the pin plates, so they line up.
2. Paint the blocks. Tape does not hold on dusty wood, so try a taped scrap for a day.
3. Tape a pin plate to both ends of each front, and the pads between them, 1 mm above the underside of the base. Keep tape off the pin heads.
4. Tape two black ribbon tabs per panel to the pin plates, at the top edge.

**All tape must be 1 mm thick.**

---

**Next:** [Assembly](ASSEMBLY.md)
