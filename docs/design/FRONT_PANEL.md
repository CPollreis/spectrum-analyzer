# Front panel and flush screen: how the design got here

**In short:** the front is solid black acrylic with a 10.1 in screen set into it, glass level with the surface. An earlier version hid the screen behind clear acrylic painted black. This page records both versions, and why the design changed.

**Status, 2026-12-23:** designed and checked in CAD. Not cut or built yet.

![The whole front, with the screen in the middle](../images/view_flat_front.png)

| Jump to | Answers |
| --- | --- |
| [The problem](#the-problem) | What the front has to do |
| [Versions](#versions) | What changed, and why |
| [Options compared](#options-compared) | Painted clear acrylic or a flush screen |
| [How flush works](#how-flush-works) | Each dimension and its reason |
| [What it costs](#what-it-costs) | Money, and the new weak spot |
| [Checked and not checked](#checked-and-not-checked) | What is proven so far |

Current sizes and mounting parts are in [Enclosure](ENCLOSURE.md#black-acrylic-box-fronts). Cutting steps are in [Cutting and printing](../build/CUTTING_AND_PRINTING.md#5-make-the-black-acrylic-box).

---

## The problem

The display stands on wood blocks, with its power supply underneath. The front has to:

- **Hide** the blocks, supply and cables, so the lights stand out.
- **Show** a screen with the current song.
- **Come off by hand.** The song memory card is behind the screen.
- **Show no screws.**
- **Stay cheap.** The project was over budget.

## Versions

| Version | Front | Why it changed |
| --- | --- | --- |
| 1 (2026-12-22) | Solid black, two panels, seam near the middle | A 10.1 in screen was added in the middle, where the seam was |
| 2 (2026-12-23) | Clear acrylic, painted black behind, with a clear window. Three panels | Caleb prefers how solid black looks, and does not want to paint clear acrylic |
| **3 (2026-12-23, current)** | Solid black, three panels, with the screen flush in a hole | |

**Kept from version 2:** three panels. Both seams sit on riser blocks, away from the screen, and all three fronts and both sides still fit one 24 x 48 in sheet.

## Options compared

| | Clear, painted behind | Solid black, flush screen (chosen) |
| --- | --- | --- |
| Look | One unbroken surface, with the screen 4 mm behind it | Solid black, with the screen as part of the surface |
| Finishing | Mask a window, then paint five pieces | None |
| Cutting | Straight cuts for the fronts | Straight cuts, plus one accurate hole |
| Main risk | Light leaks, scratched paint, tape pulling the paint off | A cracked strip beside the hole, or an uneven gap |
| Touch | Blocked by the acrylic | The glass can be reached. Touch is not planned yet |

**The trade:** version 3 swaps painting work for one hole that has to be accurate.

## How flush works

![Close-up of the lower left corner of the screen](../images/screen_flush.png)

The screen is fixed to the frame, not to the panel. The panel slides over it, so the panel comes off with no cables attached.

| Choice | Value | Why |
| --- | --- | --- |
| Screen position | 4 mm further forward than version 2 | That was 3 mm of acrylic plus a 1 mm gap. Now both front faces are level |
| Hole | 241 x 149 mm | The whole 239 x 147 mm glass passes through |
| Gap | 1 mm all round | Lets the panel slide on and off without touching the glass |
| Hole corners | 2 mm radius | A sharp inside corner is where acrylic tends to crack. At 2 mm the corner still clears the glass |
| Adjustment | 1 mm up or down, and free to slide sideways | The gap can be evened out by moving the screen, not by cutting again |
| Bracket | 4 mm deeper | It carries the screen at its new position |

**Side benefit:** moving the screen forward leaves 4 mm more room behind it for the plugs, whose real size is not known yet.

## What it costs

| Change | CAD, before tax and shipping |
| --- | --- |
| Clear sheet to black sheet | +$31.02 ($36.98 to $68.00) |
| No spray can | -$12.99 |
| **Total** | **+$18.03** |

**The new weak spot:** the panel is 161 mm high and the hole is 149 mm, so only 6 mm of acrylic is left above and below the screen. Support those strips while cutting, and carry the panel by its ends.

## Checked and not checked

**Checked in CAD**

- No overlaps between the riser, front, screen and frame parts.
- Every tape pad still has full contact on both faces.

**Not checked yet**

- [ ] The real glass size, and the depth of both plugs. The model uses the maker's sizes, and the plugs are assumed
- [ ] One panel pin in scrap wood
- [ ] A test hole in scrap acrylic
- [ ] Whether the 6 mm strips survive cutting and handling
- [ ] How even the 1 mm gap looks on the real unit

**Add photos here** once the hole is cut and the panel is on.

---

**Back to:** [Enclosure](ENCLOSURE.md)
