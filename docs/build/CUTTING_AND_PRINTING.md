# Cutting, printing and finishing

**Do next:** print the three parts for the fit check below.

| Part | Job |
| --- | --- |
| 1 | [Printed fit check](#1-printed-fit-check) |
| 2 | [Cut the MDF](#2-cut-the-mdf) |
| 3 | [Print the parts](#3-print-the-parts) |
| 4 | [Finish the acrylic](#4-finish-the-acrylic) |
| 5 | [Make the black acrylic box](#5-make-the-black-acrylic-box) |

---

## 1. Printed fit check

![LED channel standing in the printed jig](../images/fit_check.png)

**Goal:** prove that one LED channel, its wires and its plug fit, before cutting 32 slots.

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

This does not test a real stack of rows or the MDF slot edges. Check those on the coupon and the first real column.

---

## 2. Cut the MDF

![The 17 MDF frame pieces](../images/mdf_parts.png)

Files are in `cad/cut/`: 6 mm MDF, exact size, no kerf compensation.

1. Cut `coupon.dxf`. Check the stud, M4 and M3 holes. A channel tail with 3 wires in front and 6 behind must pass the slot.
2. Cut `sheet_1` to `sheet_3` as each comes [off hold](STATUS.md#on-hold-do-the-check-first). Together they hold all 17 frame pieces.
3. Cut `backwall_1` and `backwall_2`. Straight saw cuts work, and the 4 bottom notches can be sawn by hand.
4. Countersink the holes (table below).
5. Paint the frame black. Paint the back wall matte black on both faces and all edges, front face flat, not satin.

**MDF to buy:** two 2 x 4 ft panels for the sheets (half a panel spare), plus one 2 x 4 ft panel for each back wall piece.

| Plate | Countersink | Why |
| --- | --- | --- |
| Bottom plates | Underside, every M4 and M3 screw | Nothing may stick out under the base |
| Top plates | Top face | Row 1 sits directly on it |
| Top plates | Underside, at the 16 stop and latch holes | Their screws come up from below |

**Do not drill the 8 holes in each back wall piece yet.** Row heights add up errors, so drill after the stack is measured.

`mock_combs.dxf` is no longer needed.

### Test the grommets

1. Pass the six real 5 V wires through a printed `grommet`.
2. Pass the real micro-USB plug and audio cables through a printed `grommet_io`.

Both must fit before `sheet_2` is cut.

---

## 3. Print the parts

Printer: Bambu Lab P1S. Files are in `cad/print/`.

### Try one first

| Part | Test |
| --- | --- |
| `wall_clip` | Grip and snap force on a printed spacer |
| `wall_stop`, `wall_latch` | On `top_1`, with a scrap of 6 mm MDF |
| `cover_right` | It is 251.3 mm long. Check in the slicer that it fits the plate |
| `proposed_panel_pin` | In scrap 2x6 |

### How many

![Every printed part](../images/parts_print.png)

**LED channels:** black PETG Basic, on their backs as exported, no supports. About 430 g in total, 13 g per column.

| Part | Count |
| --- | --- |
| `led_lower`, `led_upper` | 30 each |
| `led_lower_left`, `led_lower_right`, `led_upper_left`, `led_upper_right` | 1 each |

**Frame**

| Part | Count |
| --- | --- |
| `rib` | 7 |
| The four `upright_*` files | 1 each. Use the current files, they have pockets for the channel fingers |
| `standoff` | 36 |
| `tray`, `trunk_channel`, `grommet`, `grommet_io` | 1 each |

**Acrylic stack**

| Part | Count |
| --- | --- |
| `spacer` | 558 |
| `lock_ring` | 31 |

**Enclosure**

| Part | Count |
| --- | --- |
| `cover_left`, `cover_mid`, `cover_right` | 1, 6, 1. Flat, flutes up, no supports |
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

![Fronts, backing and side pieces](../images/enclosure_box.png)

**On hold:** the fronts, backing and block 3 wait until a real screen is measured with both cables in. See [Status](STATUS.md#on-hold-do-the-check-first).

What it is and why: [Enclosure](../design/ENCLOSURE.md#black-acrylic-box-fronts). It is drawn by `cad/riser_cut.py`.

**Cut**

1. Test one `proposed_panel_pin` in scrap 2x6.
2. Have the shop saw the three fronts from one clear 24 x 48 in cast sheet (`proposed_skin_fronts.dxf`), and cut the leftover in half.
3. Laser one side from each half (`proposed_skin_sides.dxf`).
4. Cut the backing (`proposed_backing_*.dxf`).
5. Cut block 3 to 125 mm deep.

**Black layer**

1. Try the black film or paint on a scrap first. Tape it to MDF for a day, and check that no light shows through.
2. Mask the window on the back of the middle panel: 218.6 x 137.4 mm. Seen from the front, its lower left corner is 368.7 mm from the left edge and 11.8 mm up. **From the back, measure the 368.7 from the right.**
3. Black out the back of all three fronts and both sides.

**Fit**

1. Put the riser blocks in their final place. Drill the pin holes in blocks 1, 2, 4 and 5 through the backing boards, so they line up.
2. Seal and paint the MDF and end blocks. Tape does not hold on bare MDF or dusty wood, so try a taped scrap for a day.
3. Tape each front to its backing: one 25 mm strip at z = 8 to 33, one 12 mm strip along the bottom edge. Both miss the pins and finger grips.
4. Tape two black ribbon tabs per panel to the backing, in the cutouts at the top edge.

**All tape must be 1 mm thick.**

---

**Next:** [Assembly](ASSEMBLY.md)
