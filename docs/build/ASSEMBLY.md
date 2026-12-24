# Assembly

**Do next:** check that every part you need is [off hold](STATUS.md#on-hold-do-the-check-first). Then do step 1.

![Exploded view of the whole unit](../images/view_exploded.png)

| Stage | Steps |
| --- | --- |
| 1 | [Build the base](#build-the-base), 1 to 11 |
| 2 | [Stack the rows](#stack-the-rows), 12 to 17, two people |
| 3 | [Fit an LED channel](#fit-an-led-channel), 18 to 20, once per column |
| 4 | [Close the back](#close-the-back), 21 and 22 |
| 5 | [Put it on the shelf](#put-it-on-the-shelf), 23 to 26, two people |

**How to read the pictures:** yellow is the part this step adds or talks about. Red arrows show which way it moves. Where a step has colored wires, the labels say what each one is.

**Two rules:**
- Finish and test everything in the base first. Row 1 buries it.
- Do not skip step 9, the polarity check. A reversed trunk can damage a bay board and its LEDs, even with the fuse fitted.

---

## Build the base

### 1. Screw the ribs to the bottom plates

![Seven ribs going onto the bottom plates](../images/build_ribs.png)

**You need:** 8 bottom plates, 7 ribs, 42x M4 x 12 flat-head

1. Lay out `bottom_1` to `bottom_8` in order, left to right.
2. Stand one rib across each seam.
3. Screw up from below, 6 screws per rib, 3 in each plate. The screws cut their own thread: drive them slowly and stop when snug.

### 2. Fit the tray and the two grommets

![Tray and grommets going into bays 4 and 5](../images/build_tray.png)

**You need:** `tray`, `grommet`, `grommet_io`, 4x M3 x 12 and 4x M3 x 16 flat-head, 8 nuts

1. Tray in bay 5: M3 x 12.
2. Power grommet in the bay 4 slot: M3 x 16, up through the floor.
3. USB and audio grommet in the bay 5 slot: M3 x 16, up through the floor.

### 3. Pass the cables through the floor

![Power, USB and audio cables passing up through the floor](../images/build_cables.png)

**You need:** six 5 V wires, USB tail, 2 audio cables, 4 mm cable ties

1. Pass the USB tail and audio cables through `grommet_io` before their connectors are fitted. The micro-USB plug itself passes.
2. Pass the six bare 5 V wires through the power grommet. Tie them to its comb.
3. Now crimp the contacts and fit the plugs outside. They do not pass through the slot.

### 4. Fit the boards

![Bay boards and main board going onto their standoffs](../images/build_boards.png)

**You need:** 1 main board, 8 bay boards, 36 standoffs, 36x M3 x 16 flat-head and nuts

1. Main board on the tray, 4 screws up through the tray.
2. Bay boards on the floor, 4 screws each. Boards 5 and 6 both go in bay 6.
3. **Leave every bay fuse out.**

### 5. Connect the column wires

![Three wires from each column terminal](../images/build_pigtails.png)

**You need:** 32 three-wire pigtails, 22 AWG

1. Cut each one long enough to reach 80 mm above its slot.
2. Crimp the contacts on, but leave the housings off. Label each wire 5V, DATA or GND, and sleeve each contact.
3. Connect one to every column terminal now. Trunk B later crosses about 7 mm above some of them in bay 6.

### 6. Plug the data cables into the main board

![Eight data cables from the main board](../images/build_data.png)

**You need:** 8 Cat5e patch cables

1. Plug in the main board end only.
2. Run each cable to its bay board, through the rib openings.
3. Leave the bay board ends unplugged.

### 7. Fit the trunk channel

![Trunk channel over the main board](../images/build_trunk_channel.png)

**You need:** `trunk_channel`, 2 cable ties

1. Lay it over the main board, from rib 4 to rib 5.
2. Feed the trunk B wires through it.
3. Tie both ends to the ribs.

### 8. Connect the trunks

![Trunk A in red, trunk B in blue, main board feed in green](../images/power_trunks.png)

**You need:** 12 WAGO splices, 4 soldered joints, 14 AWG pigtails

1. Red: trunk A feeds bays 1 to 4.
2. Blue: trunk B feeds bays 5 to 8.
3. Green: the main board feed goes to J9.
4. Splice a short pigtail to each bay board.

Close-up of one bay:

![Splices and cables in bay 4](../images/power_bay4.png)

How to make each splice: [Splices](../design/POWER.md#splices).

### 9. Check the polarity

![Meter probes on the GND and 5V screws](../images/board_bay_meter.png)

**You need:** multimeter

1. Turn the 5 V supply on.
2. Meter every bay board here. The reading must be **positive**, about 5 V. A minus sign means the wires are swapped.
3. Turn the supply off. Keep it off until step 13.

### 10. Fit the fuses and the data cables

![Fuse F1 and the data jack on a bay board](../images/build_fuses.png)

**You need:** 8x 5 A mini blade fuses

1. Fit a fuse in F1 on every bay board.
2. Plug in the bay board end of every data cable.
3. Check that every network plug has clicked in. The trunk channel partly covers the bay 4 and bay 8 latches on the main board.

### 11. Fit the wall stops and latches

![Stop and latch at the back edge of a top plate](../images/build_latches.png)

**You need:** 8 stops with M3 x 12 flat-head, 8 latches with M3 x 16 flat-head, washers and lock nuts

1. Stop: screw up through the top plate into the stop.
2. Latch: screw up through the top plate, then washer and lock nut on top. The arm should turn stiffly.

---

## Stack the rows

### 12. Close the base

![Top plates going onto the ribs](../images/build_top_plates.png)

**You need:** 4 top plates, 42x M4 x 12 flat-head

1. Check that the supply is off.
2. Feed each column pigtail up through its slot.
3. Screw the plates down. The heads must sit flush.

### 13. Fit the plugs and test every column

![Plug housings on the pigtails above the slots](../images/build_housings.png)

**You need:** 32x 1445022-3 housings, a spare strip, multimeter

1. Push the contacts into the housings: 1 = 5V, 2 = DATA, 3 = GND.
2. Turn the supply on. Meter every plug. 5 V and GND must match the strip side.
3. Plug the spare strip into each one. All 32 columns must light.
4. Turn the supply off.

**Stop here if a column fails.** The top plates cannot come off once row 1 is on.

### 14. Fit the uprights

![Upright in two parts, going onto the base end](../images/build_uprights.png)

**You need:** 4 upright parts, 4x M3 x 8 flat-head, 4 thin M3 nuts, 12x M4 x 12 flat-head

1. Join each upright: screw from the inside, countersunk by hand, with the nut in the outside pocket.
2. File the screw tips flush, or the acrylic side pieces will not lie flat.
3. Screw the uprights to the base ends. Do not glue them.

### 15. Fit the studs

![Studs going down into the top plates](../images/build_studs.png)

**You need:** 31 studs, 31 nuts, 31 washers

1. Put each stud in from above.
2. Reach in through the open back and fit the washer and nut under the plate.
3. Set each stud top 336 mm above the plate.

The 7 studs just right of a rib need a slim 13 mm spanner from the side.

### 16. Lay row 1 and lock it

![Row 1 going down over the studs](../images/build_row1.png)

**You need:** 1 row, 31 plain nuts, 31 `nut_shim`, 31 `lock_sleeve`

1. Carry the row on edge or on a plank, **never flat by its ends**.
2. Lower it over the studs. Add a printed washer and a nut to each.
3. Hold the lower nut and tighten to about 1 Nm.
4. Wait a day and tighten again, because PETG settles under load.
5. Drop a lock sleeve over each nut. No nut may stick out above its sleeve.

### 17. Add rows 2 to 20

![A spacer on every stud, then the next row](../images/build_rows.png)

**You need:** 19 rows, 558 spacers, 31 washers, 31 plain nuts, 31 `nut_cap`

1. Row 2 goes straight onto the lock sleeves.
2. Then a spacer on every stud, then the next row. Repeat to row 20. Keep the rows centered between the uprights.
3. Finish with washers and nuts, about 1 Nm, from the middle out. Then push on the caps.

![Nuts and caps on top, anti-tip straps on studs 8 and 24](../images/build_top_nuts.png)

On the 8th and 24th stud from the left (x = 460 and 1388), use an anti-tip strap in place of the washer.

The order on one stud:

![Every part on one stud, in order](../images/acrylic_stack.png)


---

## Fit an LED channel

Do steps 18 to 20 for each column.

### 18. Prepare the strip

![LED strip pressing into the two channel halves](../images/leds_channel.png)

**You need:** 1 LED strip of 20, `led_lower`, `led_upper`, 1445049-3 plug, cable tie

1. Solder about 160 mm of wire to the strip. Trim it on the fit check.
2. Press the strip into both halves.
3. Run the wires down the front of the tail. Cable tie them to its narrow part, with the tie head at the side, so a pull does not reach the solder pads.
4. Turn the wires under the tail and back up behind it, flat and side by side.
5. Fit the plug. The wires enter it from above, with the top of the loop at about z = 102 mm in the CAD.

### 19. Fit the lower half

![Lower half leaning back, tail going down the slot](../images/build_led_lower.png)

1. Push the pigtail to the back of the slot.
2. Lean the lower half back. Feed its tail and wire loop down the slot.
3. Stand it up and push until the fingers click behind the spacers.

![Finger hooked behind a stud spacer](../images/leds_clip.png)


### 20. Fit the upper half and join the plug

![Upper half pushing in above the lower half](../images/build_led_upper.png)

1. Push the upper half in until it clicks.
2. Join the plug behind the channel.
3. Check that no wire is pinched at the slot edge.
4. Test the column.

![Plug joined behind the channel](../images/leds_plug.png)


---

## Close the back

### 21. Fit the back covers

![Printed covers going onto the back](../images/build_panels.png)

**You need:** 8 covers, 32x M3 x 10 button-head

1. Hold each cover between the plates and drive its 4 screws. Stop when snug.

### 22. Snap on the back wall

![Back wall pushing on, shown see-through](../images/build_back_wall.png)

**You need:** 2 back wall halves (8 tiles each, held by `wall_joiner` clips) with 16 clips fitted

1. Turn every latch so its arm points back.
2. Push the wall straight on until the clips snap onto the spacers.
3. Turn every latch sideways to lock it.

![Stop in front of the wall, latch behind it](../images/enclosure_latch.png)


---

## Put it on the shelf

### 23. Set out the riser and supply box

![Five riser blocks and the supply box on the shelf](../images/build_riser.png)

**You need:** 5 riser blocks with rubber pads, the closed supply box

1. Place the blocks at the positions in [Riser](../design/ENCLOSURE.md#riser).
2. Put the supply box between blocks 1 and 2.

### 24. Lift the frame on

![Lifting the frame at ribs 2 and 6](../images/build_lift.png)

**You need:** 2 people, 2 webbing straps, 8 rubber feet

1. Mark ribs 2 and 6 (x = 445.5 and 1373.5). Put the straps under the base there.
2. Put the rubber feet at the front and back edges, clear of the straps.
3. Lift it onto the blocks. **Never lift by the ends, the acrylic or the studs.**
4. Fix both anti-tip straps to the wall or heavy furniture before leaving it standing.

### 25. Plug it in from behind

![Plugs under bay 4, seen from behind](../images/power_under.png)

1. Join trunk plugs A and B. Match the [labels](../design/POWER.md#label-the-plugs).
2. Join the main board plug.
3. Join the USB extension and the RCA cables.

### 26. Fit the song screen

![Bracket, plate and screen in front of block 3](../images/build_screen.png)

**You need:** the screen, `proposed_screen_plate` with 2 magnets glued in, 4 short screws for the standoffs, the helper board and 3 cables. Fit the bracket and helper plate to block 3 before step 23.

1. Power off. Screw the plate to the four lower standoffs. Check the screw length first, so they do not press on the screen.
2. Plug in the ribbon and the power pair. Follow the [ribbon rules](../design/ENCLOSURE.md#screen-cables).
3. Check that the data cable has its 1k resistor in the helper's TX wire. **It is required,** it keeps noise out of the audio. Then plug the ribbon and data cable into the helper.
4. Stand the plate in the bracket's trough and tip the top back until the magnets hold.

### 27. Fit the black acrylic box

![Side pieces and front panels going on](../images/build_black_box.png)

**You need:** 3 fronts with their pin plates and pads, 2 side pieces, 12 pins, tape

1. Tape on the side pieces.
2. Push the pins of the left and right fronts into the holes in the blocks.
3. Hold the middle front by both ends, never by the thin strips at the screen. Guide it over the screen and check the 1 mm gap all round before pushing its pins in.
4. If the gap is uneven, take the panel off and move the screen: sideways in its trough, or up and down at the plate screws.

---

## Take it apart

| To reach | Do this |
| --- | --- |
| Bay fuses | Remove that bay's cover (4 screws). Use a short screwdriver on the shelf |
| Back wall | Turn its four latches so the arms point back, then pull it straight back. It must come off before any LED channel |
| An LED channel | Take off the back wall and unplug the joint. Pull the upper half straight back, then the lower half, leaning it back to lift out the tail and wire loop |
| Trunk channel, base still open | Cut its two ties and pull out the trunk B wires. Slide it toward the back, then toward bay 6 until its left end clears rib 4, and lift that end out |
| The microSD card | Turn the power off. Pull off the middle front panel. Tip the top of the screen forward, lift it 6 mm and set it down in front, cables still on. Reach in with tweezers and pull the card straight out. Not tried on real parts yet |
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
| On row 1, per stud | Printed washer, nut and printed sleeve |
| On top, per stud | Washer, nut and printed cap |

**Frame**

| Where | Parts |
| --- | --- |
| Ribs and uprights | 96x M4 x 12 flat-head, no inserts (6 per side of each rib, 3 per ledge on the uprights) |
| Boards | 36x M3 x 16 flat-head and nuts: 32 up through the floor for the bay boards, 4 up through the tray |
| Grommets | 4x M3 x 16 flat-head and nuts, up through the floor |
| Tray | 4x M3 x 12 flat-head and nuts |
| Upright joints | 4x M3 x 8 flat-head and thin nuts |

**Enclosure**

| Where | Parts |
| --- | --- |
| Back covers | 32x M3 x 10 button-head, no washers |
| Wall clips | 16x M3 x 10 button-head and washers |
| Wall stops | 8x M3 x 12 flat-head |
| Wall latches | 8x M3 x 16 flat-head, washers and lock nuts |
| Screen bracket and helper plate | 5x 4 mm steel wood screws, 3 flat-head for the bracket. The magnets need steel heads |
| Screen plate | 4x M2.5 screws. Measure the thread depth on the real screen before choosing their length. Also 2x 10 x 3 mm magnets |
| Helper board | 4x M2.5 screws and nuts, and a 1k resistor for its TX wire |

**Electrical**
- 1x main board, 8x bay boards, 8x Cat5e patch cables (1.5 m or shorter).
- 32x TE column plug pairs, 2x TE trunk pairs, 1x TE feed pair.
- Splices: 12x WAGO 221-613, and 4 soldered joints with adhesive heat shrink. See [Splices](../design/POWER.md#splices).
- Wire: 10 AWG for the trunks, 14 AWG for the bay pigtails (150 mm or shorter), 18 AWG for the main board feed, 22 AWG for the columns (insulation 0.89 to 1.52 mm).
- 2x inline RCA sockets, 1x micro-USB male to female cable (about 0.3 m) and 1x 1.5 m extension, both with data wires.
- Cable ties, 4 mm wide or less, including 8 for the bay 6 joints.

**Handling and tape**
- 2x furniture anti-tip straps with an 8 mm hole, 2x webbing lifting straps, 8x stick-on rubber feet about 10 mm tall.
- 1 mm foam double-sided tape, 25 and 12 mm wide, for the black acrylic.
- 1 mm removable mounting tape, for the 6 pads on the uprights.

---

**Next:** [Bring-up](../../firmware/BRINGUP.md) for the firmware tests.
