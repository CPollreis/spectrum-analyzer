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
- Series resistors: 75 ohm at the main board, 47 ohm at each bay output. Jack shields go to GND on the main board only.
- Bay board receives with 74AHCT125 powered from the bay 5 V. 10k pulldown on each input. 330 ohm in series at each buffer input limits fault current through the data cable if a trunk is reversed.
- Before first power-up of each bay: meter the trunk polarity, then fit the fuse, then plug in the data cable.

### Bay board power
- 5 V trunk pigtail (14 AWG) to a 2-pole terminal rated at least 10 A, then one 7.5 A mini blade fuse, SMAJ5.0A, bulk capacitance, power LED. Pigtail at most 150 mm.
- Four 3-pole column outputs (5V, DATA, GND), at least 3 A per contact, 20 AWG to the strip.
- Load: 20 LEDs x 60 mA = 1.2 A per column, 4.8 A per bay, 38.4 A total, all worst case.

### Audio
- Two panel-mount RCA jacks in the I/O plate, short shielded leads to a locking header: L, L_SHIELD, R, R_SHIELD.
- Load on the Denon at least 20 kohm. Must take 2.7 Vrms without clipping.
- ADC: TI PCM1863DBTR (3.3 V, I2C address 0x4A). It replaces the PCM1861, which is out of stock. Its reset defaults match the format below, so by the datasheet it should run without I2C setup (untested).
- Teensy is I2S1 master: MCLK 23 (256 fs), BCLK 21 (64 fs), LRCLK 20, data in 8. Standard I2S format, ADC is slave.

### Main board power
- 5 V input terminal, fuse, reverse/surge protection, Schottky to Teensy VIN. The Teensy VUSB-VIN trace must be cut.
- ADC runs from its own filtered 3.3 V regulator, not the Teensy 3.3 V pin.
- Four 74AHCT541 buffers (one-way, so they cannot drive 5 V into the Teensy). Output enable is active low.
- Teensy pins are not 5 V tolerant. Buffer enable and I2C pull-ups go to 3.3 V. The enable is held off by a divider from the buffers' own 5 V (10k over 20k, about 3.3 V), so it is valid as soon as the buffers have power.
- No control knob (Caleb, 2026-12-21). Brightness is set in firmware.
- I2C header for future add-ons, a different connector family from the audio header so the plugs cannot be swapped.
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
- Two 10 AWG trunks (bays 1 to 4, bays 5 to 8), each with a 25 A fuse at the supply. The main board has its own 18 AWG pair with a 3 A fuse.
- Firmware must cap total LED current at 24 A.
- Power entry (Caleb, 2026-12-21): high-current panel connectors on the back, so the frame unplugs. Trunks enter on a power plate behind bay 4, centre x = 830. Fuses are reached by unscrewing a back panel.

Connector set approved by Caleb, 2026-12-21. The CAD fits it with an I/O plate 166 mm wide. Test fit real parts before cutting.

| Connector | Part | Basis |
| --- | --- | --- |
| LED trunks, 2 | Anderson SB50 housing (red and blue. Not black with gray, which mate. Test that the two colours refuse each other) with 5953 contacts for 10 to 12 AWG | Catalog: 50 A CSA. About 10 C rise at 19 A on 10 AWG, read from the chart |
| Main board 5 V, 1 | Anderson Powerpole PP15 pair, red and black, 1332 contacts for 16 to 20 AWG, plus two 1399G6 short spacers to fill the 2x2 block, in a 1470G1 snap-in panel shell with one 110G9 retaining pin | Catalog drawing. Cannot mate with an SB50 |
| Audio, 2 | Neutrik NF2D-B type D-size RCA with isolation washers | Neutrik drawing NF2D |
| USB, 1 | Adafruit 3258 panel-mount micro-USB extension | Adafruit drawing, read by the CAD session. Neutrik NAUSB-W is too deep |

## Mechanical
- Cavity 45 mm high. Studs hang down 13 mm, so keep total stack under 28 mm above the floor. Both board types: parts at most 18 mm above the board, on 5 mm standoffs.
- Main board: parts at most 16.6 mm above the board in the strip 13.7 to 28.3 mm back from the front edge, where the trunk B channel crosses. Solder tails under 5 mm.
- Main board: 128 x 84 mm. Four M3 holes at (+/-36, +/-36) mm from board centre, which land on the existing tray slots (slots are 12 x 3.4 mm, 18 x 12 mm grid). Bays 1 to 4 RJ45s on the left short edge, 5 to 8 on the right, each back to front. Push the right-hand jacks toward the front to leave room for the audio section, and keep the strip in front of the Teensy clear for pins 31 and 32. Teensy USB and audio header face the back edge.
- Bay board: at most 90 x 58 mm, four M3 holes, screwed to the 6 mm MDF floor. RJ45 and trunk terminal on the rear long edge, column terminals on the front long edge, nothing needing access from the short edges. Rib flanges leave 192 mm of clear floor in bays 2 to 7.
- The main board tray fills bay 5, so the bay 5 board sits next to the bay 6 board in bay 6. Both are on trunk B.
- Trunk connectors go on a new power plate behind bay 4. Audio, USB and main board power stay on the I/O plate behind bay 5. Current positions are in `SPECS.md` and `cad/`, which the CAD session owns.

## Fabrication limits
Main board 4 layers (signal, GND, power, signal), bay board 2 layers. JLCPCB standard process, 1 oz, tracks and gaps at least 0.15 mm, vias at least 0.3 mm drill. Prefer parts in stock at LCSC, hand-solderable where possible (0603 or larger, no leadless packages).
