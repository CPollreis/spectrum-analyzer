# Assembly

**Do next:** check that every part you need is [off hold](STATUS.md#on-hold-do-the-check-first). Then start with the grommets.

| Stage | Job |
| --- | --- |
| 1 | [Build and test the base](#build-the-base) |
| 2 | [Stack the rows](#stack-the-rows), two people |
| 3 | [Put it on the shelf](#put-it-on-the-shelf), two people |

**Two rules:**
- Finish and test everything in the base first. Row 1 buries it.
- Do not skip the polarity check. A reversed trunk can damage a bay board and its LEDs, even with the fuse fitted.

---

## Build the base

All of this happens before the top plates go on.

**A. Cables through the floor**

1. Screw both grommets into `bottom_3`.
2. Pass the USB tail and audio cables through `grommet_io` before their connectors are fitted. The micro-USB plug itself passes.
3. Thread the six bare 5 V wires through the power grommet and tie them to its comb.
4. Crimp the contacts and fit the plugs outside. The plugs do not pass through the slot.

**B. Boards**

1. Fit the boards. **Leave every bay fuse out.**
2. Make 32 three-wire pigtails, each long enough to reach 80 mm above its slot.
3. Crimp their contacts on, but leave the housings off. Label each wire 5V, DATA or GND, and sleeve each contact.
4. Connect one to every column terminal now. Trunk B later crosses about 7 mm above some of them in bay 6.

**C. Data cables and trunks**

1. Plug the network cables into the main board only.
2. Fit the trunk channel over the main board. Feed the trunk B wires through it and tie both ends to ribs 4 and 5.
3. Connect the trunks to the bay boards.

**D. Polarity check**

1. Turn the 5 V supply on.
2. Meter every bay's trunk terminal. 5 V and GND must match the labels.
3. Turn the supply off. Keep it off until the pigtail housings are on.

**E. Close the base**

1. Fit the bay fuses.
2. Plug in the bay board ends of the network cables.
3. Check that every network plug has clicked in. The trunk channel partly covers the bay 4 and bay 8 latches on the main board.
4. Fit the wall stops: M3 x 12 flat-head up through the top plate into a heat-set insert.
5. Fit the wall latches: M3 x 16 flat-head, washer and lock nut on top. The arm should turn stiffly.

---

## Stack the rows

**A. Top plates and LED test**

1. With the supply off, feed the pigtails up through the slots and screw the top plates down. The screw heads must sit flush.
2. Push each pigtail's contacts into a 1445022-3 housing.
3. Turn the supply on and meter every pigtail plug. 5 V and GND must match the strip side.
4. Plug a spare strip into each one. All 32 columns must light.
5. Turn the supply off.

**Stop here if a column fails.** The top plates cannot come off once row 1 is on.

**B. Uprights and studs**

1. Join each upright with M3 x 8 flat-head screws from the inside, countersunk by hand. A thin nut sits in the outside pocket.
2. File the screw tips flush, or the acrylic side pieces will not lie flat.
3. Fit the uprights to the base ends. Do not glue them.
4. Fit the studs from above, with the nut and washer under the plate, reached through the open back. Set each stud top 336 mm above the plate.

The 7 studs just right of a rib need a slim 13 mm spanner from the side.

**C. Rows**

1. Lay row 1. Add a washer and thin nut to each stud.
2. Hold the lower nut and tighten to about 1 Nm. Put a lock ring on each.
3. Add spacers and rows up to row 20, centered between the uprights. Carry each row on edge or on a plank, **never flat by its ends**.
4. Fit washers and dome nuts to about 1 Nm, from the middle out. On the 8th and 24th stud from the left (x = 460 and 1388), use an anti-tip strap in place of the washer.

**D. Finish**

1. Fit the [LED channels](#fit-an-led-channel) and test them.
2. Fit the back panels with their covers, then the front strips.
3. Snap on the back wall.
4. Fit the black acrylic box last.

---

## Fit an LED channel

**A. Prepare the strip**

1. Solder about 160 mm of wire to the strip. Trim it on the fit check.
2. Press the strip into both halves.
3. Run 5V, DATA and GND down the front of the tail. Cable tie them to its narrow part, with the tie head at the side, so a pull does not reach the solder pads.
4. Turn the wires under the lower end of the tail and back up behind it. Keep them flat, side by side, in one layer. They enter the 1445049-3 plug from above, with the top of the loop at about z = 102 mm in the CAD.

**B. Fit it**

1. Push the pigtail to the back of the slot.
2. Lean the lower half back, feed its tail and wire loop down the slot, stand it up and push it in until the fingers click.
3. Fit the upper half.
4. Join the plug behind the channel. Check that no wire is pinched at the slot edge.

The plug pins are 1 = 5V, 2 = DATA, 3 = GND, the same order as the bay board terminal.

---

## Put it on the shelf

1. Lift with two people, using webbing straps under the base at ribs 2 and 6 (x = 445.5 and 1373.5). Mark both spots. **Never lift by the ends, the acrylic or the studs.**
2. Put the rubber feet at the front and back edges, clear of the lifting straps.
3. Fix both anti-tip straps to the wall or heavy furniture before leaving it standing.

---

## Take it apart

| To reach | Do this |
| --- | --- |
| Bay fuses | Remove that back panel (8 screws, which also hold two printed covers). Use a short screwdriver on the shelf |
| Back wall | Turn its four latches so the arms point back, then pull it straight back. It must come off before any LED channel |
| An LED channel | Take off the back wall and unplug the joint. Pull the upper half straight back, then the lower half, leaning it back to lift out the tail and wire loop |
| Trunk channel, base still open | Cut its two ties and pull out the trunk B wires. Slide it toward the back, then toward bay 6 until its left end clears rib 4, and lift that end out |
| Teensy Program button | About 74 mm in from the back opening. A thin non-metal stick can reach it. Only needed if the firmware hangs |
| The whole frame, off the riser | Unplug A, B, the feed, audio and USB. Peel the upright tape pads on the [side pieces](../design/ENCLOSURE.md#black-acrylic-box-sides) first |

---

## Parts and fasteners

Printed parts are counted in [CUTTING_AND_PRINTING.md](CUTTING_AND_PRINTING.md#how-many). Plug part numbers are in [LEDs](../design/LEDS.md#column-plug-parts) and [Power](../design/POWER.md#power-plugs).

**Acrylic stack**

| Where | Parts |
| --- | --- |
| Studs | 31x M8, 360 mm |
| Under the top plate, per stud | Nut and washer |
| On row 1, per stud | Washer and thin nut (4 mm) |
| On top, per stud | Washer and dome nut |

**Frame**

| Where | Parts |
| --- | --- |
| Ribs and uprights | 96x M4 x 12 flat-head and M4 heat-set inserts (6 per side of each rib, 3 per ledge on the uprights) |
| Boards | 36x M3 x 16 flat-head and nuts: 32 up through the floor for the bay boards, 4 up through the tray |
| Grommets | 4x M3 x 16 flat-head and nuts, up through the floor |
| Tray | 4x M3 x 12 flat-head and nuts |
| Upright joints | 4x M3 x 8 flat-head and thin nuts |

**Enclosure**

| Where | Parts |
| --- | --- |
| Back panels and covers | 32x M3 x 16 button-head, no washers, and inserts |
| Wall clips | 16x M3 x 12 button-head, washers and heat-set inserts |
| Wall stops | 8x M3 x 12 flat-head and inserts |
| Wall latches | 8x M3 x 16 flat-head, washers and lock nuts |

**Electrical**
- 1x main board, 8x bay boards, 8x Cat5e patch cables (1.5 m or shorter).
- 32x TE column plug pairs, 2x TE trunk pairs, 1x TE feed pair.
- Splices: 12x WAGO 221-613, and 4 soldered joints with adhesive heat shrink. See [Splices](../design/POWER.md#splices).
- Wire: 10 AWG for the trunks, 14 AWG for the bay pigtails (150 mm or shorter), 18 AWG for the main board feed, 22 AWG for the columns (insulation 0.89 to 1.52 mm).
- 2x inline RCA sockets, 1x micro-USB male to female cable (about 0.3 m) and 1x 1.5 m extension, both with data wires.
- Cable ties, 4 mm wide or less, including 8 for the bay 6 joints.

**Handling and tape**
- 2x furniture anti-tip straps with an 8 mm hole, 2x webbing lifting straps, 8x stick-on rubber feet about 10 mm tall.
- 1 mm foam double-sided tape, 25 and 12 mm wide, for the black acrylic and front strips.
- 1 mm removable mounting tape, for the 6 pads on the uprights.

---

**Next:** [Bring-up](../../firmware/BRINGUP.md) for the firmware tests.
