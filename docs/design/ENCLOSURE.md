# Enclosure (back wall, covers, riser, black box)

**Do next:** print one `proposed_panel_pin` and test it in scrap 2x6. It has to work before the backing is cut.

**In short:** black parts hide everything except the lights. The frame stands on wood blocks, and a black acrylic box covers the blocks and the supply. A 10.1 in screen shows the song through a clear window in the middle of the front.

![Black box, backing, riser blocks and supply box](../images/enclosure_box.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Each part, how it is held and why |
| [Electrical](#electrical) | Air flow and heat |

---

## Mechanical

### Back wall

![Back wall, covers and latches](../images/enclosure_wall.png)

![Stop in front of the wall, latch behind it](../images/enclosure_latch.png)

6 mm MDF, painted matte black, standing on the top plate behind the rows.

| Choice | Why |
| --- | --- |
| Matte black | The lights stand out |
| Clips and latches, no tools to remove | It must come off before any LED channel |
| Two pieces, 903.75 and 961.75 mm long | The 0.5 mm seam at x = 895 hides behind column 16 |
| 5 mm holes for M3 screws | The clips can shift about 1 mm to meet the spacers |

- **Position:** front face y = 93, 323 mm high, top at z = 380, just below the top of row 20.
- **Clips:** 16 printed clips on its front snap onto the stud spacers, in gaps 1 and 16.
- **Bottom edge:** each bay has a stop in front and a turn latch behind, in one of four 11 x 12 mm notches per piece.
- **Latch:** arm sideways is locked, arm pointing back is open. It holds only by friction, with 0.1 mm to the wall in the CAD.

### Back panel covers

8 printed covers over the low MDF panels: 1x `cover_left`, 6x `cover_mid`, 1x `cover_right`.

- 3 mm plate with 1.8 mm vertical flutes. The rear face is at y = 114.6, inside the black side pieces (y = 120).
- They share the 32 back panel screws. **Use M3 x 16.** The rib hole is 8 mm deep and this leaves 7 mm in it, so longer screws bottom out.

### Riser

![Riser blocks and supply box](../images/build_riser.png)

Five blocks of 2x6 (38 x 140 mm), 100 mm tall, with 3 mm rubber pads above and below. The frame sits 106 mm above the shelf.

- **Block centers, x:** 10, 445.5, 909.5, 1373.5, 1838.
- **Block 3 is 125 mm deep, not 140.** It is cut 15 mm shorter at the front, to make room for the screen.
- **Why:** it makes room for the supply box and plugs under the frame.

### Black acrylic box: fronts

![Fronts push in, sides tape on](../images/build_black_box.png)

Three panels of 3 mm clear acrylic with a black layer on the back, 458, 927 and 487 mm long and 161 mm high, from 2 mm above the shelf to the top plate. The two seams are 1 mm wide, at x = 445.5 and 1373.5, on blocks 2 and 4.

| Choice | Why |
| --- | --- |
| Clear acrylic, black from behind | The screen shows through a window in the black layer, with no hole in the front |
| Taped to 6 mm MDF backing, in four pieces | No screws in the front |
| 12 printed pins into 8 mm holes, 25 deep, in blocks 1, 2, 4 and 5 | The panels pull off by hand |
| Pins at both ends of each backing board | Every end is held |
| Two ribbon tabs per panel | Pull them straight forward to remove it |

### Song screen

![Bracket, plate and screen in front of block 3](../images/build_screen.png)

Waveshare 10.1-DSI-TOUCH-A, centered at x = 924. It stays on the frame when the front panel comes off. **Nothing here may be cut or printed until a real screen is measured with both cables plugged in.**

| Part | What it does |
| --- | --- |
| Window in the black layer | 218.6 x 137.4 mm, 1 mm larger than the picture on every side |
| `proposed_screen_bracket` | Screwed to block 3. The plate stands in its trough |
| `proposed_screen_plate` | Screwed to four standoffs on the back of the screen. Two magnets hold its top to the bracket's screw heads |
| `proposed_helper_plate` | Holds the ESP32-P4-ETH. Its slots also take another small board |

- **Bezel:** 12.5 mm of black above and below the picture area.
- **Room in the frame:** `bottom_3` has a notch 6 mm deep, and a pocket 12 mm deep for the ribbon plug. `front_2` and `front_3` stop beside the screen.
- **To remove it:** tip the top about 4 degrees forward, lift 6 mm and pull it out. The ribbon and power plug stay connected, so move slowly.

### Black acrylic box: sides

One 3 mm piece per end, black from behind like the fronts, from the shelf to the top of the upright. It hides the block, base and upright.

- Two 25 x 85 mm strips of foam tape on the end block.
- Three 25 x 25 mm pads of removable tape on the upright, at z = 28, 150 and 360.
- **Peel the pads before lifting the frame.**

### The shelf

IKEA LACK wall shelf, 190 x 26 cm.

- **Load:** the stock shelf is rated 15 kg and the unit is about 39 kg. Caleb reinforced it. That work is not reviewed here.
- **Fit:** the unit is 1866 mm wide, with 17 mm spare at each end, 65 mm in front and 65 mm behind.

---

## Electrical

| Area | Air path |
| --- | --- |
| Supply box | The front backing has a 384 x 84 mm opening in front of it. Air comes only from the open back of the riser |
| Bays | 5 x 26 mm slots in the covers sit over the MDF vents. Bay 5 has slots but no vents behind them |
| Song screen | About 7.5 W with its helper board (estimate). The space behind it is open to the back of the riser |
| LED channels | The 13 mm behind them is open at the top and both ends. The back wall still reduces the air they get |

### Screen cables

![Screen cables seen from below and behind](../images/screen_cables.png)

| Cable | Route |
| --- | --- |
| Data, 3 thin wires, about 350 mm | J14 on the main board, down the bay 5 floor slot, forward under `bottom_3` to the helper |
| 5 V pair, 18 AWG, twisted, about 700 mm in total | Supply box, under the frame, to a TE plug left of block 3, then to the screen. Never through bay 5 |
| Ribbon, about 200 mm | One soft 45 degree fold beside its plug, then down to the helper |

- **Fold the ribbon once,** with an inside radius of 1 mm or more. Never crease it or fold its stiff end.
- **Check which side the contacts face** at both ends of the ribbon before powering on. The fold turns it over.
- **Audio:** the screen, helper, ribbon and 5 V pair stay more than 100 mm from the audio wires and RCA sockets. The data cable shares the floor slot with the shielded audio cables, about 4 to 6 mm away.
- **Data cable:** twist its 3 wires, about one turn every 20 mm. Keep it 3 mm or more from the audio cables and never tie it to them. Keep it 20 mm from J10 and from any audio wire with its shield stripped back.
- **Required: a 1k resistor** in the helper's TX wire, at the helper end, under heat shrink. It keeps noise out of the audio.
- **If the audio picks up noise,** change to a shielded data cable, with its shield connected only at J14 pin 1.

Test the supply before leaving it on: see [Keep it cool](POWER.md#keep-it-cool).

---

**Next:** build it. Open [Status](../build/STATUS.md).
