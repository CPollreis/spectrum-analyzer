# Enclosure (back wall, covers, riser, black box)

**Do next:** print one `proposed_panel_pin` and test it in scrap 2x6. It has to work before the backing is cut.

**In short:** black parts hide everything except the lights. The frame stands on wood blocks, and a black acrylic box covers the blocks and the supply.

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
- **Why:** it makes room for the supply box and plugs under the frame.

### Black acrylic box: fronts

![Fronts push in, sides tape on](../images/build_black_box.png)

Two panels of 3 mm black acrylic, 922 and 951 mm long and 161 mm high, from 2 mm above the shelf to the top plate. The only seam is 1 mm wide at x = 909.5, on block 3.

| Choice | Why |
| --- | --- |
| Taped to 6 mm MDF backing, in four pieces | No screws in the front |
| 12 printed pins into 8 mm holes, 25 deep, in the blocks | The panels pull off by hand |
| Pins at both ends of each backing board | Every end is held |
| Two ribbon tabs per panel | Pull them straight forward to remove it |

### Black acrylic box: sides

One 3 mm piece per end, from the shelf to the top of the upright. It hides the block, base and upright.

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
| LED channels | The 13 mm behind them is open at the top and both ends. The back wall still reduces the air they get |

Test the supply before leaving it on: see [Keep it cool](POWER.md#keep-it-cool).

---

**Next:** build it. Open [Status](../build/STATUS.md).
