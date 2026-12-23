# LEDs

**Do next:** print the slot jig and one lower channel, then run the [printed fit check](../build/CUTTING_AND_PRINTING.md#1-printed-fit-check).

**In short:** 640 LEDs in 32 columns of 20. Each strip clips into a printed channel behind the acrylic. Eight small boards feed four columns each.

![Side cut: acrylic row, strip, channel, back wall, plug and bay board](../images/leds_side.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | How the strips are held, and where the plugs go |
| [Electrical](#electrical) | Current draw, why there are 8 bay boards, protection |
| [Firmware](#firmware) | Pixel order, pin list, current caps |

---

## Mechanical

### The strip

| Item | Value |
| --- | --- |
| Type | WS2812B, 5 V, 60 LED/m, black, no sleeve (IP30) |
| Size | 9.5 mm wide, 1.55 mm thick over an LED, 0.33 mm bare |
| LED pitch | 16.53 mm measured (132.2 over 8 gaps). The label says 16.67 |
| Amount | 3 rolls of 5 m, about 900 LEDs. 640 are used |

### How a strip is mounted

![Strip pressing into the two channel halves](../images/leds_channel.png)

![Finger hooked behind a stud spacer](../images/leds_clip.png)

1. The strip presses into a printed channel, one channel per column, in two halves.
2. Small lips on alternating sides hold it.
3. It rests on a stop at the bottom, which sets the LED height.
4. Spring fingers on the channel snap 1 mm behind the stud spacers, in gaps 3, 8, 11 and 17 (0 is the lowest gap).
5. At the two end columns, the outer fingers snap into pockets in the uprights.

### Why it is mounted that way

| Choice | Why |
| --- | --- |
| Clips and lips, no glue | A strip can come out for repair |
| A stop at the bottom | Every LED lands within about 0.7 mm of its row center |
| Two halves | The lower half has to tilt out through the slot in the top plate |
| Lowest finger in gap 3 | Any lower and the channel cannot tilt out |
| Channel floor 1 mm deeper between LEDs | Leaves room for factory splices in the strip |

### Column plug

The plug joint stands **above** the top plate, behind the channel, in the 13 mm in front of the back wall.

- **Why above:** hanging straight down, it would hit a rib, network plug, data cable or the USB and audio grommet in 17 of 32 columns.
- **Size joined:** about 10.0 x 8.7 x 24.6 mm (catalog, not measured).
- **Position in the CAD:** bottom end 14 mm above the plate, 2.1 mm to the back wall. The latch faces the front or back.
- **Slot fit:** on paper it passes an empty 16 x 10 slot with 0.65 mm to spare per side. It does not pass once the channel tail is in. Not tested.

### Column wires

![Column wires leaving a bay board](../images/build_pigtails.png)

Each set of three wires takes this route (estimated in the CAD):

1. Up in front of its bay board.
2. To the back, just under the top plate and above the power trunks.
3. Up through the left part of its slot.

| Columns | Length, terminal to plug, no slack |
| --- | --- |
| Most | 164 to 230 mm |
| 17, 18, 19, 20 | 400, 349, 301, 251 mm |

Columns 17 to 20 are longer because their board sits in bay 6, so the wires pass through rib 5.

---

## Electrical

### Current draw

| Load | Worst case, full white |
| --- | --- |
| One LED | 60 mA (not verified for this strip) |
| One column, 20 LEDs | 1.2 A |
| One bay, 80 LEDs | 4.8 A |
| All 640 LEDs | 38.4 A |

Firmware keeps the real numbers lower: 3.75 A per bay and 24 A in total.

### Why the electronics are split into 1 main board and 8 bay boards

![One main board and eight bay boards](../images/controller_data.png)

| Reason | What it gives |
| --- | --- |
| Heavy current stays off the main board | 38.4 A goes from the trunks straight to the bays. Only data crosses the main board |
| Each bay has its own fuse and e-fuse | A short takes out 4 columns, not all 32 |
| The 5 V buffer sits close to the strips | The data signal is cleaned up right before the LEDs |
| All 8 boards are identical | One design to check, and any board fits any bay |

**The split does not make the LEDs faster.** Speed comes from giving each column its own data line.

### Why each column has its own data line

WS2812B data speed is fixed at 30 us per LED, plus a 300 us gap per frame. Fewer LEDs per line is the only way to go faster.

| Layout | Lines | LEDs per line | Frame time | Highest frame rate |
| --- | --- | --- | --- | --- |
| **One line per column (used)** | 32 | 20 | 0.9 ms | about 1,100 per second |
| One zigzag per bay | 8 | 80 | 2.7 ms | about 370 per second |
| One zigzag for everything | 1 | 640 | 19.5 ms | about 51 per second |

### What is on a bay board

![Bay board with its parts labelled](../images/board_bay.png)

Power flows in this order:

1. 14 AWG pigtail, 150 mm at most, into a 2-pole terminal.
2. **F1**, a 5 A mini blade fuse.
3. **D1**, which conducts if the trunk is reversed, so F1 opens instead of the LEDs dying.
4. **U2**, a 5 A e-fuse (TI TPS25974L).
5. Four column terminals: 1 = 5V, 2 = DATA, 3 = GND.

**5 V in, fuse and lights:**

![Bay board power input circuit](../images/circuit_bay_power.png)

**E-fuse:**

![Bay board e-fuse circuit](../images/circuit_bay_efuse.png)

**Data buffer, one of four:**

![Bay board data buffer circuit](../images/circuit_bay_data.png)

**Data ground link:** if a trunk GND comes loose, this keeps the LED current off the thin data cable.

![Bay board data ground circuit](../images/circuit_bay_return.png)

**Why these parts:**

| Choice | Why |
| --- | --- |
| 5 A fuse, not 7.5 A | A partial short of about 7 A might never open a 7.5 A fuse |
| E-fuse as well as F1 | It trips in about 8 ms near 5 A, and under 1 us on a hard short |
| F1 kept as backup | A failed e-fuse can short, and U2 does not block reversed 5 V |
| 74AHCT125 buffer | The LEDs need at least 3.5 V for a high. The Teensy gives 3.3 V |
| 100 ohm at each output | Less overshoot at the first LED, and less current if a column GND comes loose |

U2 trips between about 4.5 and 5.4 A, and cuts off above about 5.8 V. These are datasheet calculations, not bench tests.

### Read the bay board lights

![LED2 and LED3 beside the fuse](../images/board_bay_meter.png)

Unplug the data cable first. With it plugged in, LED2 can light through the data ground while the trunk GND is open.

| Lights | Meaning |
| --- | --- |
| LED2 green | Polarity is correct |
| LED3 red | Trunk is reversed. Turn off now |
| LED2 on, LED1 off | E-fuse tripped, or F1 blown or missing |
| LED1 on | Bay power is on |
| All dark | No power, or an open wire |

**To reset a tripped e-fuse:** find the short, then turn the 5 V supply off for about 10 s.

### Column plug parts

TE Micro MATE-N-LOK, 3.0 mm pitch, 32 pairs. 22 AWG wire, insulation 0.89 to 1.52 mm.

| Side | Housing | Contacts (gold, 24 to 20 AWG) |
| --- | --- | --- |
| Bay board | 1445022-3 receptacle | 1-794610-1 sockets |
| Strip | 1445049-3 plug | 1-794612-1 pins |

### Open: one column is not protected on its own

- **Problem:** U2 protects the whole bay. A partial short in one column can pull about 5.4 A without a trip.
- **Limit:** the plug is rated 5 A at most, with 20 AWG. The 22 AWG figure is not confirmed.
- **Decision so far:** Caleb asks the human reviewer first. No board change until then.

### Channel heat

Not tested yet. Caleb will test it and then set the column current. It does not hold up printing or cutting.

| Item | Value |
| --- | --- |
| One white column under the 24 A cap alone | About 6 W, 50 to 90 C above the room (estimate) |
| PETG softens (glass transition) | 68 C |
| PETG bends under load | 65 C at 1.8 MPa, 69 C at 0.45 MPa |
| Suggested cap, not adopted | 0.6 A (3 W) per column |

---

## Firmware

### Pixel order

**index = column x 20 + row**

- Column 0 is leftmost from the front. Column 31 is rightmost.
- Row 0 is the bottom, because the data wire enters there. Row 19 is the top.
- So pixel 0 is bottom left, 19 is top left, 20 is the bottom of column 1, and 639 is top right.

### Pin list

Give OctoWS2811 these 32 pins **in this order**.

| Bay | Columns | Teensy pins | Main board jack |
| --- | --- | --- | --- |
| 1 | 0 to 3 | 6, 5, 4, 3 | J1 |
| 2 | 4 to 7 | 11, 10, 9, 7 | J2 |
| 3 | 8 to 11 | 26, 25, 24, 12 | J3 |
| 4 | 12 to 15 | 30, 29, 28, 27 | J4 |
| 5 | 16 to 19 | 17, 16, 15, 14 | J5 |
| 6 | 20 to 23 | 13, 41, 40, 39 | J6 |
| 7 | 24 to 27 | 38, 37, 36, 35 | J7 |
| 8 | 28 to 31 | 34, 33, 32, 31 | J8 |

**Always pass your own list.** The library's default uses pins 8, 20 and 21, which carry the audio. This list was traced by script through both boards.

### OctoWS2811 settings

| Setting | Value |
| --- | --- |
| LEDs per strip | 20 |
| Number of pins | 32 |
| Color order | `WS2811_GRB` (usual for WS2812B, confirm on the first column) |
| Speed | `WS2811_800kHz` |
| Buffers | Two, 1,920 bytes each, 32-bit aligned |

- The library's `Teensy4_PinList` example shows how to pass a pin list.
- Do not use `AudioInputAnalog` or the ADC library. They use the same timer.
- `show()` waits if the last frame is not finished, so calling it faster than every 0.9 ms stalls your loop.

### Turn the LEDs on

Pin 22 enables all the buffers. **Low = on, high = off.** A resistor holds it off until your code acts.

1. Start OctoWS2811.
2. Set pin 22 as an output, low.
3. Send one all-black frame.

LEDs keep their last color when data stops. After a hang, the old picture stays until step 3 runs again.

### Current caps

Apply **both** to every frame. Eight bays at their own limit would add up to 30 A.

| Limit | Amps | Largest byte sum | Full white would be |
| --- | --- | --- | --- |
| Each bay (80 pixels) | **3.75 A** | 46,792 | 61,200 |
| Whole display (640 pixels) | **24 A** | 297,840 | 489,600 |

1. Add up every R, G and B byte over those pixels. That is the byte sum.
2. Estimated amps = 0.001 x pixels + 0.020 x byte sum / 255.
3. If it is over a limit, scale the brightness down before `show()`.

- Bay b (from 0) is pixels b x 80 to b x 80 + 79.
- **Your choice:** dim only the bay that is over (it looks darker than its neighbors), or dim the whole frame by the worst bay (even brightness).
- The 20 mA per color and 1 mA idle figures are estimates. Measure one column at full white and correct them.

### Brightness

Set in code only. There is no control knob.

---

**Next topic:** [Power](POWER.md)
