# Power

**Do next:** when the parts arrive, dry-fit the supply box. **Do not cut the box before that.**

**In short:** one 5 V 40 A supply in a metal box under the frame. Two thick trunks feed the LEDs. A thin pair feeds the main board.

![Trunk A in red, trunk B in blue, main board feed in green](../images/power_trunks.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Box layout, cable routes, splices |
| [Electrical](#electrical) | Fuses, wire sizes, connectors, mains |
| [Firmware](#firmware) | The current limits the code must keep |

---

## Mechanical

### Where the supply sits

![Supply box and plugs under the frame, seen from behind](../images/power_under.png)

In the riser space under bays 1 and 2, between riser blocks 1 and 2, 15 mm from the wall.

| Choice | Why |
| --- | --- |
| Outside the frame | No mains wiring goes inside the MDF and printed frame |
| Right under the frame | The 5 V run is well under 1 m, so little voltage is lost |
| Power enters through the floor of bay 4 | The frame unplugs from below, and no connectors show at the back |

### Supply box layout (layout E)

![Inside the supply box](../images/power_box.png)

Box: Hammond 1444-1273, 305 x 178 x 76 mm, open side up, on 6 mm stick-on feet. The 1434-127 plate is the lid. 3D positions are in `cad/riser_proposed.sculta`.

| Item | Position, in mm |
| --- | --- |
| Supply | Label up, on the floor of the box, pushed left and to the front (5 off the front wall), terminals facing right |
| Mains inlet | Upright on the left end, switch on top. Center 35 from the back edge, 38 above the box underside |
| 5 V exit | 25 hole in the right end. Center 20 from the back edge, 50 above the shelf. Grommet with 20 bore, flange 32 at most |
| Divider | Rigid UL94 V-0, 89 x 72, from the back wall forward, right of the supply (x = 358). 10 x 5 notch for the grommet flange |

**Inlet cutout:** 28.1 wide x 47.1 high, corner radius 1. Two 3.4 holes 56 apart vertically. 33.1 deep behind the panel, plus connectors.

### Wire the box

1. Keep mains left of the divider and 5 V right of it.
2. Put an extra insulating sleeve on the mains wires and tie them low along the back strip.
3. Run the 5 V wires 15 mm straight out of the terminals, then bend at 20 mm inside radius or more.
4. Tie the blade fuse holders down. In the model they are 1.6 mm from a minus wire.
5. Lead the 5 V wires out behind riser block 2, to the plugs under bay 4.

**Mains cord:** it leaves toward the wall, with 50 mm from the socket center. Measure the plug's strain relief. Keep the box and cord at least 300 mm from the RCA sockets.

### Keep it cool

- Drill 4 mm vents low in the front wall (centers 11 mm above the shelf) and high in the back wall.
- No vents on the ends, or within 30 mm of the inlet.
- All the air comes from the open back of the riser. There is no gap under the front.
- **Test:** check the supply temperature after an hour at full load, before leaving it on.

### Open the box

The gap to the frame is about 23 mm, so the lid only comes off with the box out.

1. Unplug everything.
2. Pull off the left front panel.
3. Slide the box out the front. It clears block 2 by 3.7 mm.

### Cable routes

| Cable | Route |
| --- | --- |
| Floor slot | 16 x 41 mm in `bottom_3`, center x = 858, y = 33, lined by the printed `grommet`. Wires front to back: B GND, B 5 V, feed 5 V, feed GND, A GND, A 5 V |
| Tails | About 200 mm below the floor, ending in loose plugs on the shelf between blocks 2 and 3. Reach them from behind |
| Trunk A, bays 1 to 4 | Above the rear edge of the boards, from bay 4 to bay 1 |
| Trunk B, bays 5 to 8 | Over the front of the main board in a printed channel held by the ribs, then to the rear in bay 6 |

- Three cable ties on the grommet comb take any pull.
- Both trunks are tied at each rib, through the 5 mm holes beside the opening.
- **Tight spot:** the 10 AWG wire has about 17 mm of height to turn above the grommet. Check a real wire.

### Label the plugs

Label both halves: "A: BAYS 1-4", "B: BAYS 5-8", "MAIN BOARD", "5 V DC".

A and B can plug into each other. That is harmless, because both carry the same 5 V, but only the labels tell them apart.

### Splices

![Splices in bay 4](../images/power_bay4.png)

16 joints connect the trunks to the bay boards: 5 V and GND for 8 boards.

| Bays | Joint | Why |
| --- | --- | --- |
| 1 to 4, 7, 8 | 12x WAGO 221-613, stacked in pairs on the floor | Chosen on price. Rated 30 A UL, 20 to 10 AWG |
| 6 (boards 5 and 6) | 4 soldered joints with adhesive heat shrink, a cable tie on each side | Two boards share this bay, and trunk B stays uncut |

- They sit beside the power terminal in bays 1 to 3, 7 and 8, and right of the board in bay 4. Keep the column wires clear of them.
- Each WAGO takes trunk in, trunk out and the pigtail. At the end of a trunk, one port stays empty.

**Test one WAGO before buying 12:**

1. Strip the real 10 AWG wire 12 to 14 mm. It must go fully in.
2. Close the lever and pull firmly. It must hold.
3. Check the bend space in a bay, with the network cable and pigtail in place. The CAD leaves only 7 to 10 mm of bend radius.

If it fails, solder all 16.

---

## Electrical

### The supply

MEAN WELL LRS-200-5, 5 V 40 A.

| Choice | Why |
| --- | --- |
| 40 A | Covers the 38.9 A worst case, even if the firmware hangs |
| Set to **5.10 V** | Makes up for voltage lost in the wires |
| Never above 5.3 V | That is the WS2812B limit |
| Minus not joined to mains earth | Joining it adds another path for audio hum |

### Fuses and wire

| Run | Worst case | Fuse at the supply | Wire | Longest run to the plugs |
| --- | --- | --- | --- | --- |
| Trunk A | 19.2 A | 20 A blade | 10 AWG pair | 2.0 m |
| Trunk B | 19.2 A | 20 A blade | 10 AWG pair | 2.0 m |
| Main board | 0.5 A | 3 A blade | 18 AWG pair | 3.0 m |

| Choice | Why |
| --- | --- |
| 20 A trunk fuse | Suits the trunk plugs, which are rated 19 A |
| E-fuses on the boards only | The supply box keeps plain blade fuses and no circuit board |
| Fuse holders within 150 mm of the supply | Leaves little unfused wire |
| Bay pigtail 150 mm at most, sleeved | Only the trunk fuse protects it |
| All returns joined at the supply minus | The main board return stays out of the LED trunks |

- **At 2.0 m:** about 4.55 V at the farthest bay with the caps on. Its buffer needs 4.5 V.
- **From 2.0 to 3.0 m:** use 8 AWG up to the plugs. Inside the frame stays 10 AWG. Over 3.0 m, recalculate.

### Power plugs

All are loose cable plugs under the frame. **Sockets go on the supply side.**

| Use | TE part | Rating |
| --- | --- | --- |
| Trunks A and B, 2 pairs | Universal MATE-N-LOK: 1-480698-0 plug, 1-480699-0 cap, contacts 350922-3 (pin) and 350923-3 (socket), 12 to 10 AWG | 19 A at 10 AWG (TE 108-1031) |
| Main board, 1 pair | Mini-Universal MATE-N-LOK: 172165-1 plug, 172233-1 cap, contacts 770987-1 (pin) and 770988-1 (socket), 22 to 18 AWG | |

- A trunk pair is about 24 x 16.6 x 43.2 mm joined. The 24 is scaled from a catalog drawing.
- Confirm by hand that the main board plug does not mate with a trunk plug.

### Mains side

**If you have not wired mains before, have someone qualified check it.**

| Part | Choice |
| --- | --- |
| Inlet | Schurter DD11.0114.1111: C14, lit 2-pole switch, 1-pole fuse, 7 A UL/CSA with its rear cover |
| Fuse drawer, bought separately | Schurter 4301.1405, 1-pole |
| Fuse | 5 A slow-blow, 5 x 20 mm, Littelfuse 0218005.MXP. Not tested against the supply's 60 A cold start surge |
| Terminals | 4.8 x 0.8 mm quick connect, not 6.3 mm |
| Earth | Join the box, the lid plate and the supply's FG terminal to the inlet earth |

---

## Firmware

The code must cap the LEDs at **24 A in total** and **3.75 A per bay**.

| Cap | Why |
| --- | --- |
| 24 A total | 60% of the supply, so it runs cooler and less voltage is lost |
| 3.75 A per bay | 75% of the 5 A bay fuse, and below the 4.5 A where the e-fuse can trip |
| Both together | Four bays at 3.75 A put 15 A on a trunk, inside the 19 A plug rating |

The formula and byte sums are in [LEDs, current caps](LEDS.md#current-caps).

---

**Next topic:** [Audio](AUDIO.md)
