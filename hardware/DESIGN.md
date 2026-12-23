# Electronics design contract

Status: frozen for layout, 2026-12-21. Circuit detail, calculations and BOM: `notes/audio_power.md`. Pin map and footprint detail: `notes/teensy_interfaces.md`. Where a note disagrees with this file, this file wins.

## Decisions (Caleb, 2026-12-21)

| Topic | Choice |
| --- | --- |
| Audio tap | Denon UDRA-M7 OUT section, TAPE pair (MD pair is an equivalent spare). Line level RCA. Confirmed from a rear panel photo. Do not use PRE OUT, it is a mono subwoofer output. |
| Controller | Teensy 4.1, socketed on the main board. Firmware in C++, written by Caleb. |
| LED power | Main data board plus 8 identical fused bay boards, one per 4 columns. |
| Audio input | Designed on the main board, with calculations written up for review. |

DAC: FiiO K11 R2R (confirmed by Caleb), listed at 2.7 Vrms on RCA line out. It feeds the Denon CD input.

## System connections

```mermaid
flowchart LR
  PC["PC"] -->|USB digital audio| DAC["FiiO K11 R2R DAC"]
  DAC -->|"RCA stereo, line level, CD IN"| AMP["Denon UDRA-M7 receiver"]
  AMP -->|speaker wire L| SPL["Left speaker"]
  AMP -->|speaker wire R| SPR["Right speaker"]
  AMP -->|"OUT: TAPE L/R, shielded RCA stereo"| ADC

  subgraph MAIN["Main board (bay 5 tray)"]
    ADC["Input network and stereo ADC"] -->|I2S| MCU["Teensy 4.1: FFT and LED frames"]
    MCU -->|"32 data lines, 3.3 V"| BUF["5 V buffers"]
  end

  BUF -->|"8 Cat5e cables, 4 data pairs each"| BAY["8 bay boards"]
  BAY -->|"5 V, data, GND x 4 per bay"| LED["32 columns x 20 WS2812B"]
  MAINS["AC mains"] --> PSU["Enclosed 5 V supply, outside the frame"]
  PSU -->|"2 trunks, 10 AWG, fused at the supply"| BAY
  PSU -->|"5 V, fused at the supply"| MAIN
```

## Interfaces

### J_BAYn: main board to bay board (RJ45, straight Cat5e patch cable, max 1.5 m)
Not Ethernet. Silkscreen must say "LED DATA, NOT ETHERNET".

| T568B pair | Pins (signal, return) | Use |
| --- | --- | --- |
| 2 | 1, 2 | column 1 of the bay, GND |
| 3 | 3, 6 | column 2 of the bay, GND |
| 1 | 5, 4 | column 3 of the bay, GND |
| 4 | 7, 8 | column 4 of the bay, GND |

- 5 V CMOS levels, series resistor at the main board so driver plus resistor is about 100 ohm.
- No 5 V supply on this cable.
- At the bay board the four returns are joined as GND_SIG, which meets power GND through 2.2 ohm in series with a 0.2 A PPTC, the pair bypassed by 100 nF. This keeps LED return current off the data cable, even if a trunk ground comes loose.
- Series resistors: 75 ohm at the main board, 100 ohm at each bay output (was 47, changed 2026-12-22 for less overshoot at the first LED and less current into the buffer if a column GND comes loose). Jack shields go to GND on the main board only.
- Bay board receives with 74AHCT125 powered from the bay 5 V. 10k pulldown on each input. 330 ohm in series at each buffer input limits fault current through the data cable if a trunk is reversed.
- Before first power-up of each bay: meter the trunk polarity, then fit the fuse, then plug in the data cable.

### Bay board power
- 5 V trunk pigtail (14 AWG) to a 2-pole terminal rated at least 10 A, then one 5 A mini blade fuse, SMAJ5.0A, a 5 A e-fuse, bulk capacitance, power LED. Pigtail at most 150 mm.
- The fuse is 5 A, not 7.5 A (Caleb, 2026-12-22), because a partial short in one column could draw about 7 A without opening a 7.5 A fuse. A fault near 5.5 A can still persist.
- E-fuse U2, TI TPS25974L (rev B, Caleb, 2026-12-22). Values are calculated from the datasheet, not bench tested:
  - Trips near 5.0 A (about 4.5 to 5.4 A) after about 8 ms, and in under 1 us on a hard short. It also cuts off above about 5.8 V.
  - Stays off until the 5 V supply is switched off for about 10 s. Tripped looks like LED2 on, LED1 off.
  - F1 stays as the backup, because a failed e-fuse can short. U2 does not block reversed 5 V, so F1, D1 and the meter check still matter.
- Trunk polarity LEDs sit before the fuse: LED2 green means correct, LED3 red means reversed, dark means no power or an open wire. Read them with the data cable unplugged, because with it plugged in LED2 can light through the data ground while the trunk GND is open. They back up the meter check and do not replace it.
- TP1 is a wire loop on GND for a scope ground clip.
- Write the bay and column numbers on the board with a marker before mounting it. There is no printed box for them.
- Four 3-pole column outputs (5V, DATA, GND), at least 3 A per contact, 22 AWG to the strip through one inline JST SM plug per column (SMP-03V-BC and SMR-03V-B, 3 A, 22 AWG at most. Caleb, 2026-12-22).
- **OPEN: column protection.** U2 protects the whole bay, so a partial short in one column can pull up to about 5.4 A through its 3 A plug without a trip. Caleb is asking the human reviewer first (2026-12-22, relayed by the bay board session). No board change until then.
- Load: 20 LEDs x 60 mA = 1.2 A per column, 4.8 A per bay, 38.4 A total, all worst case.

### Audio
- Two inline RCA sockets under the frame (Caleb, 2026-12-22), short shielded leads through the bay 5 floor slot to a locking header: L, L_SHIELD, R, R_SHIELD.
- Load on the Denon at least 20 kohm. Must take 2.7 Vrms without clipping.
- ADC: TI PCM1863DBTR (3.3 V, I2C address 0x4A). It replaces the PCM1861, which is out of stock. Its reset defaults match the format below, so by the datasheet it should run without I2C setup (untested).
- Input clamp zeners D4 to D7 are not fitted (Caleb, 2026-12-22), because their leakage may distort loud signals. The pads stay on the board. Without them, overvoltage protection is D1 plus the 12k series resistors, so line level only.
- Teensy is I2S1 master: MCLK 23 (256 fs), BCLK 21 (64 fs), LRCLK 20, data in 8. Standard I2S format, ADC is slave.

### Main board power
- 5 V input terminal, e-fuse U8 (TI TPS259470A, rev B, Caleb, 2026-12-22), Schottky to Teensy VIN. By the datasheet, U8 blocks reversed 5 V, shuts out more than about 5.9 V, limits near 1.0 A and retries every 0.1 s. Not bench tested. The 3 A blade fuse at the supply is its backup. The Teensy VUSB-VIN trace must be cut.
- ADC runs from its own filtered 3.3 V regulator, not the Teensy 3.3 V pin.
- Four 74AHCT541 buffers (one-way, so they cannot drive 5 V into the Teensy). Output enable is active low.
- Teensy pins are not 5 V tolerant. Buffer enable and I2C pull-ups go to 3.3 V. The enable is held off by a divider from the buffers' own 5 V (10k over 20k, about 3.3 V), so it is valid as soon as the buffers have power.
- No control knob (Caleb, 2026-12-21). Brightness is set in firmware.
- I2C header for future add-ons, a different connector family from the audio header so the plugs cannot be swapped.
- I2C header J11 follows the STEMMA order: 1 SCL, 2 SDA, 3 3.3 V, 4 GND (changed 2026-12-22). Pin 1 is on the right.
- J13 takes a normally open push button for the Teensy Program function. It connects through socket J12 under the Teensy, so the Teensy needs two extra pins soldered to its inner GND and Program holes. Leave both out if the button is not wanted.
- LED1 lights when the board's 5 V is on. USB alone does not power the board.
- The 5 V terminal is on the rear edge, left of the Teensy, with wires entering from the rear.

### Teensy pin map
Columns 1 to 4 of each bay, in order, as routed on the main board. Pins 0 (RX1), 1 (TX1) and 2 are spare, on test pads. This replaces the order in `notes/teensy_interfaces.md`.

| Bay | Pins | Bay | Pins |
| --- | --- | --- | --- |
| 1 | 6, 5, 4, 3 | 5 | 17, 16, 15, 14 |
| 2 | 11, 10, 9, 7 | 6 | 13, 41, 40, 39 |
| 3 | 26, 25, 24, 12 | 7 | 38, 37, 36, 35 |
| 4 | 30, 29, 28, 27 | 8 | 34, 33, 32, 31 |

Other pins: buffer enable 22 (active low), SDA 18, SCL 19, I2S as above.
Traced by script from Teensy pin to LED terminal through both boards. RJ45 pin 1 is nearest the front on the left edge and nearest the back on the right edge.

### System power
- 5 V 40 A supply (MEAN WELL LRS-200-5) in its own enclosure outside the frame, set to 5.10 V, never above 5.3 V.
- Supply box (Caleb, 2026-12-22): Hammond 1444-1273 aluminum, 12 x 7 x 3 in, with bottom plate 1434-127. It is sold unvented, so drill vent holes low and high, away from the mains terminals. Earth the box, the bottom plate and the supply's FG terminal to the inlet earth.
- Supply box layout E: approved by Caleb, 2026-12-22. Supply label up, pushed to the left end, terminals facing right. Mains runs along the back strip, 5 V along the right end, with an insulating divider between them. Positions are in `cad/riser_proposed.sculta`. Do not cut the box before the parts are dry-fitted.
- Fusing (Caleb, 2026-12-22): e-fuses go on the bay boards only. The supply box keeps blade fuses, 2 x 25 A for the trunks and 3 A for the main board, with no circuit board in the box. The 5 A mains fuse stays a normal fuse.
- Mains inlet (Caleb, 2026-12-22): Schurter DD11.0114.1111, C14 with lit 2-pole switch and 1-pole fuse, 7 A UL/CSA with its rear cover. The fuse drawer is separate: Schurter 4301.1405, 1-pole. Fuse: 5 A slow-blow, 5 x 20 mm, Littelfuse 0218005.MXP. Not yet tested against the supply's 60 A cold start surge.
  - Cutout 47.1 x 28.1 mm, corner radius 1 mm, two 3.4 mm holes 56 mm apart. Depth behind the panel 33.1 mm plus connectors. Terminals are 4.8 x 0.8 mm quick connect, not 6.3 mm.
- Two 10 AWG trunks (bays 1 to 4, bays 5 to 8), each with a 25 A fuse at the supply. The main board has its own 18 AWG pair with a 3 A fuse.
- Supply position (Caleb, 2026-12-22): in the riser space under the frame, bays 1 and 2, so the 5 V run is well under 1 m of 10 AWG. If it ever moves, these limits apply, measured from the supply terminals to the plugs under bay 4 (calculated, not measured):
  - 10 AWG trunks: up to 2.0 m. Expect about 4.55 V at the farthest bay with the caps active, including up to 0.07 V in the rev B e-fuse, against the 4.5 V its buffer needs.
  - Over 2.0 m and up to 3.0 m: 8 AWG from the supply box to the plugs under bay 4. Trunks inside the frame stay 10 AWG. Over 3.0 m: recalculate.
  - 18 AWG main board feed: fine up to 3.0 m.
  - Keep the supply at 5.10 V. These limits replace the 1.5 m in `notes/audio_power.md`.
- Trunk to pigtail splices, 16 in total (5V and GND for 8 boards), decided 2026-12-22 on price, as delegated by Caleb:
  - Bays 1 to 4, 7 and 8 (12 joints): WAGO 221-613, one per joint. Trunk in, trunk out and the 14 AWG pigtail (at the end of a trunk, one port stays empty). Rated 30 A UL, 20 to 10 AWG, strip 12 to 14 mm.
  - Bay 6 (4 joints, boards 5 and 6): solder, adhesive heat shrink, and a cable tie on each side. The column plugs hang in the same space.
  - Price: about 1.67 to 1.96 CAD each, 20 to 24 CAD for 12 before shipping, against about 76 CAD for the SB50 set (DigiKey and Mouser, 2026-12-22).
  - Before buying 12, try one with the real 10 AWG wire: it must go fully in, the lever must close, and it must hold a firm pull. Check the bend space too, because the CAD check assumed 25 to 35 mm and left out the network cables and pigtails. If it fails, solder all 16 the same way as bay 6.
- Firmware must cap total LED current at 24 A, and each bay at 3.75 A (75% of its 5 A fuse).
- Power entry (Caleb, 2026-12-22, replaces the back panel version of 2026-12-21): all 5 V wires pass through one grommet in the floor of bay 4, x = 858, and end in loose plugs in the riser space, so the frame still unplugs. Fuses are reached by unscrewing a back panel.

Connector set approved by Caleb, 2026-12-21. Since 2026-12-22 all connectors are loose cable plugs under the frame and the I/O plate is gone. Test fit real parts before cutting.

| Connector | Part | Basis |
| --- | --- | --- |
| LED trunks, 2 | Anderson SB50 housing (red and blue. Not black with gray, which mate. Test that the two colours refuse each other) with 5953 contacts for 10 to 12 AWG | Catalog: 50 A CSA. About 10 C rise at 19 A on 10 AWG, read from the chart |
| Main board 5 V, 1 | Anderson Powerpole PP15 pair, red and black, 1332 contacts for 16 to 20 AWG, as a loose cable plug. The 1470G1 panel shell, spacers and pin are no longer used | Catalog drawing. Cannot mate with an SB50 |
| Audio, 2 | Inline (cable) RCA sockets, shells insulated with heat shrink. Replaces the Neutrik NF2D-B panel jacks | Part not chosen |
| USB, 1 | Short micro-USB male to female cable plus a 1.5 m extension, both with data wires. Replaces the Adafruit 3258 panel cable | Parts not chosen |

## Timing: LED refresh and audio delay
Calculated, not measured. This explains why each column has its own data line.

### Time to send one LED frame
WS2812B data speed is fixed. The only way to send a frame faster is to send fewer LEDs per line, using more lines at once.

- One bit = 1.25 us. One LED = 24 bits (8 each for green, red and blue).
- Time per LED = 24 x 1.25 us = 30 us
- Frame time = LEDs per line x 30 us + 300 us reset gap
- Highest frame rate = 1 / frame time

| Layout | Data lines | LEDs per line | Data time | Frame time | Highest frame rate |
| --- | --- | --- | --- | --- | --- |
| **One line per column (used)** | 32 | 20 | 20 x 30 us = 0.6 ms | 0.9 ms | about 1,100 per second |
| One zigzag per bay | 8 | 80 | 80 x 30 us = 2.4 ms | 2.7 ms | about 370 per second |
| One zigzag for everything | 1 | 640 | 640 x 30 us = 19.2 ms | 19.5 ms | about 51 per second |

The Teensy sends all 32 lines at the same time, so 32 columns take as long as one. The bay boards do not make this faster. They clean up the signal and deliver fused power.

### Delay from sound to light
Assumes the suggested starting point: 44,100 samples per second, a 4096-point FFT, and a new FFT every 512 samples. These are firmware choices and can change.

- FFT block length = 4096 / 44,100 = 92.9 ms
- Delay from the block = about half its length = 46 ms, because a Hann window weights the middle most
- Time between FFTs = 512 / 44,100 = 11.6 ms, or about 86 per second
- Bin spacing = 44,100 / 4096 = 10.8 Hz

| Step | Delay |
| --- | --- |
| FFT block | about 46 ms |
| Wait for the next FFT | 0 to 11.6 ms |
| FFT math | about 0.5 ms (estimate) |
| Send the LED frame | 0.9 ms |
| **Total before smoothing** | **about 47 to 59 ms** |

- FFT size matters most. A 2048-point FFT halves the block delay to about 23 ms, but its bins are 21.5 Hz wide, so bass detail is worse.
- One zigzag for everything would raise the send step from 0.9 to 19.5 ms.
- Smoothing in firmware adds its own delay.

## Mechanical
- Cavity 45 mm high. Studs hang down 13 mm, so keep total stack under 28 mm above the floor. Both board types: parts at most 18 mm above the board, on 5 mm standoffs.
- Main board: parts at most 16.6 mm above the board in the strip 13.7 to 28.3 mm back from the front edge, where the trunk B channel crosses. Solder tails under 5 mm.
- Main board: 128 x 84 mm. Four M3 holes at (+/-36, +/-36) mm from board centre, which land on the existing tray slots (slots are 12 x 3.4 mm, 18 x 12 mm grid). Bays 1 to 4 RJ45s on the left short edge, 5 to 8 on the right, each back to front. Push the right-hand jacks toward the front to leave room for the audio section, and keep the strip in front of the Teensy clear for pins 31 and 32. Teensy USB and audio header face the back edge.
- Bay board: at most 90 x 58 mm, four M3 holes, screwed to the 6 mm MDF floor. RJ45 and trunk terminal on the rear long edge, column terminals on the front long edge, nothing needing access from the short edges. Rib flanges leave 192 mm of clear floor in bays 2 to 7.
- The main board tray fills bay 5, so the bay 5 board sits next to the bay 6 board in bay 6. Both are on trunk B.
- Trunk and main board power plugs hang under bay 4, audio and USB under bay 5. USB continues on an extension to the left end of the shelf. Current positions are in `SPECS.md` and `cad/`, which the CAD session owns.

## Fabrication limits
The `*_jlcpcb.csv` placement files carry JLCPCB rotations, which differ from KiCad's for U1 to U6 and D1 on the main board and U1 on the bay board. The e-fuses (main board U8, bay board U2) need none: KiCad's angles match EasyEDA's part data. A fresh KiCad export needs the U1 to U6 and D1 corrections again. Check pin 1 in the JLCPCB preview. Through-hole parts are in the hand-fit lists, not in the assembly files.

First order (Caleb, 2026-12-22): 5 main boards with 2 assembled, and 5 bay boards with all 5 assembled. JLCPCB Economic assembly, top side only. Main board D4 to D7 stay unfitted. Order rev B of both boards. Check pin 1 of main board U8 and bay board U2 in the JLCPCB placement preview.

Main board 4 layers (signal, GND, power, signal), bay board 2 layers. JLCPCB standard process, 1 oz, tracks and gaps at least 0.15 mm, vias at least 0.3 mm drill. Prefer parts in stock at LCSC, hand-solderable where possible (0603 or larger, no leadless packages). Exception: the e-fuses, bay board U2 and main board U8, are 2 x 2 mm leadless parts that JLCPCB places. They cannot be reworked with an iron.
