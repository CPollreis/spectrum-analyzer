# Acrylic rows

**Do next:** check one row's outline against `reference/acrylic_row.dxf`.

**In short:** 20 clear rows are stacked on 31 threaded studs, with printed spacers between them. All 20 are in hand, with no spare.

This topic is mechanical only. The light comes from the [LEDs](LEDS.md).

---

## Mechanical

### One row

![One acrylic row from above](../images/acrylic_row.png)

| Item | Value |
| --- | --- |
| Size | 1848 x 75 mm (86 with the stud tabs) |
| Thickness | **9 mm.** The PDF says 10, 9 is correct |
| Columns | 32, each 50 mm wide with 8 mm gaps (58 mm pitch) |
| Stud holes | 31, 9 mm diameter, 58 mm pitch, 54 mm from each end, 78 mm behind the front edge |
| Weakest spot | 3.5 mm of acrylic on each side of every stud hole |

### How the stack is held

![Every part on one stud, in order](../images/acrylic_stack.png)

From bottom to top, on each stud:

1. Nut and washer under the top plate.
2. Row 1, then a 0.8 mm printed washer (`nut_shim`) and a plain 6.5 mm nut.
3. A printed `lock_sleeve` round that nut, 7.6 mm tall. Row 2 rests on it.
4. Rows 2 to 20, with a 7.6 mm printed spacer in each of the other 18 gaps.
5. Washer, plain nut and a printed `nut_cap`.

| Choice | Why |
| --- | --- |
| 7.6 mm spacers | With 9 mm rows they give a 16.6 mm row pitch, close to the 16.53 mm LED pitch |
| Studs behind the front | The front face stays clear |
| 2 mm gap at each end | The acrylic can grow when warm |
| Plain nuts and printed caps | One pack of 100 nuts covers all 93. No thin or dome nuts to buy |
| Nut 6.5 mm tall at most (DIN 934) | ISO 4032 nuts are 6.8 mm and would lift row 2 |
| Stud top 336 mm above the top plate | It just fits inside the cap |

Spacers and lock sleeves follow `row_t` in `cad/common.sculta`. The build was checked from 8.7 to 9.3 mm.

### The front finish

Frost only the 50 x 9 mm fronts. The slot walls stay clear and smooth. The steps are in [Finish the acrylic](../build/CUTTING_AND_PRINTING.md#4-finish-the-acrylic).

### If a row has to be replaced

1. State **9 mm** in the order.
2. Ask the shop to leave out the two text lines in the DXF ("SOLIDWORKS Educational Product...").
3. Order it clear. Do not pay for frosting.
4. Ask for polished edges including the slot walls, protective film left on, and rows packed flat and fully supported.
5. Ask what they supply: cast or extruded, and the thickness tolerance.

---

**Next topic:** [Frame](FRAME.md)
