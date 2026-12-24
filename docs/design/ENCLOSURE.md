# Enclosure (back wall, covers, riser, black box)

**Do next:** print one `proposed_panel_pin` and test it in scrap 2x6. It has to work before the front panels are taped.

**In short:** black parts hide everything except the lights. The frame stands on wood blocks, and a black acrylic box covers the blocks and the supply. A 10.1 in screen sits in a hole in the middle of the front, with its glass level with the acrylic.

![Black box, pin plates, riser blocks and supply box](../images/enclosure_box.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Each part, how it is held and why |
| [Electrical](#electrical) | Air flow and heat |

---

## Mechanical

### Back wall

![Back wall, covers and latches](../images/enclosure_wall.png)

![Stop in front of the wall, latch behind it](../images/enclosure_latch.png)

16 printed PLA tiles, 1 mm thick with 6 mm edges, standing on the top plate behind the rows. The front face is matte black.

| Choice | Why |
| --- | --- |
| Matte black | The lights stand out |
| Clips and latches, no tools to remove | It must come off before any LED channel |
| One lower and one upper tile per bay | They fit the printer. The seam at z = 227.5 hides behind row 11 |
| About 40 `wall_joiner` clips over the tile edges | They join bays 1 to 4 into one half and bays 5 to 8 into the other |
| **Heat is not tested** | PLA softens near 55 C and hangs 13 mm behind the LED channels. Watch one tile during the first full light test. If it bends, print the wall in PETG |
| 5 mm holes for M3 x 10 screws | The clips can shift about 1 mm to meet the spacers |

- **Position:** front face y = 93, 323 mm high, top at z = 380, just below the top of row 20.
- **Clips:** 16 printed clips on its front snap onto the stud spacers, in gaps 1 and 16.
- **Bottom edge:** each bay has a stop in front and a turn latch behind, in an 11 x 12 mm notch in each lower tile.
- **Latch:** arm sideways is locked, arm pointing back is open. It holds only by friction, with 0.1 mm to the wall in the CAD.

### Back panel covers

8 printed covers close the back of the base, one per bay: 1x `cover_left`, 6x `cover_mid`, 1x `cover_right`.

- 3 mm plate with 1.8 mm vertical flutes. They sit between the plates, with the rear face at y = 108.6.
- 32 screws, **M3 x 10.** The rib hole is 8 mm deep, so longer screws bottom out.

### Riser

![Riser blocks and supply box](../images/build_riser.png)

Five blocks of 2x6 (38 x 140 mm), 100 mm tall, with 3 mm rubber pads above and below. The frame sits 106 mm above the shelf.

- **Block centers, x:** 10, 445.5, 909.5, 1373.5, 1838.
- **Block 3 is 125 mm deep, not 140.** It is cut 15 mm shorter at the front, to make room for the screen.
- **Why:** it makes room for the supply box and plugs under the frame.

### Black acrylic box: fronts

![Fronts push in, sides tape on](../images/build_black_box.png)

Three panels of 3 mm solid black acrylic, 458, 927 and 487 mm long and 161 mm high, from 2 mm above the shelf to the top plate. The two seams are 1 mm wide, at x = 445.5 and 1373.5, on blocks 2 and 4.

| Choice | Why |
| --- | --- |
| Solid black acrylic, with a hole for the screen | It looks better, and nothing needs painting. [Full story](FRONT_PANEL.md) |
| Taped to 6 printed pin plates, plus 8 pads that rest on the base | No screws in the front, and no MDF backing |
| 12 printed pins into 8 mm holes, 25 deep, in blocks 1, 2, 4 and 5 | The panels pull off by hand |
| A pin plate at both ends of each panel | Every end is held |
| Two ribbon tabs per panel | Pull them straight forward to remove it |

### Song screen

![Bracket, plate and screen in front of block 3](../images/build_screen.png)

Waveshare 10.1-DSI-TOUCH-A, centered at x = 924. It stays on the frame when the front panel comes off. **Nothing here may be cut or printed until a real screen is measured with both cables plugged in.**

| Part | What it does |
| --- | --- |
| Hole in the middle front | 241 x 149 mm with 2 mm corner radius. 1 mm gap all round the 239 x 147 mm glass |
| `proposed_screen_bracket` | Screwed to block 3. The plate stands in its trough |
| `proposed_screen_plate` | Screwed to four standoffs on the back of the screen. Two magnets hold its top to the bracket's screw heads |
| `proposed_helper_plate` | Holds the ESP32-P4-ETH. Its slots also take another small board |

- **Flush:** the glass front is level with the acrylic front. The panel pulls off over the screen. [Why, and what was tried before](FRONT_PANEL.md).
- **Thin strips:** only 6 mm of acrylic is left above and below the hole. Hold the middle panel by both ends, never by the strips.
- **Border:** about 6 mm of the screen's own glass shows above and below the picture, then the 1 mm gap, then the acrylic.
- **Room in the frame:** `bottom_4` and `bottom_5` have a notch 6 mm deep, and a pocket 12 mm deep for the ribbon plug.
- **To remove it:** tip the top about 4 degrees forward, lift 6 mm and pull it out. The ribbon and power plug stay connected, so move slowly.

### Black acrylic box: sides

One 3 mm solid black piece per end, from the shelf to the top of the upright. It hides the block, base and upright.

- Two 25 x 85 mm strips of foam tape on the end block.
- Three 25 x 25 mm pads of removable tape on the upright, at z = 28, 150 and 360.
- **Peel the pads before lifting the frame.**

### The shelf

IKEA LACK wall shelf, 190 x 26 cm.

- **Load:** the stock shelf is rated 15 kg and the unit is about 43 kg, supply box and front included (the older 39 kg left those out). Caleb reinforced it. That work is not reviewed here.
- **Fit:** the unit is 1866 mm wide, with 17 mm spare at each end, 65 mm in front and 65 mm behind.

---

## Electrical

| Area | Air path |
| --- | --- |
| Supply box | Air comes only from the open back of the riser |
| Bays | 5 x 26 mm slots in the covers of bays 2 to 7 |
| Song screen | About 7.5 W with its helper board (estimate). The space behind it is open to the back of the riser |
| LED channels | The 13 mm behind them is open at the top and both ends. The back wall still reduces the air they get |

### Screen cables

![Screen cables seen from below and behind](../images/screen_cables.png)

| Cable | Route |
| --- | --- |
| Data, 3 thin wires, about 350 mm | J14 on the main board, down the bay 5 floor slot, forward under `bottom_5` and `bottom_4` to the helper |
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
