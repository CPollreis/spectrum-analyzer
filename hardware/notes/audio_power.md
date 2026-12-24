# Audio and power calculations

**Looking for a decision?** Open the design topic instead: [Audio](../../docs/design/AUDIO.md), [LEDs](../../docs/design/LEDS.md), [Power](../../docs/design/POWER.md) or [Controller](../../docs/design/CONTROLLER.md). This file holds the math behind them.

| I want the math for | Go to |
| --- | --- |
| ADC choice and wiring | [Section 1](#1-adc) |
| Audio input, levels, hum | [Section 2](#2-audio-input-network) |
| Main board power | [Section 3](#3-main-board-power) |
| Bay board, fuse, e-fuse, copper | [Section 4](#4-bay-board) |
| Supply, wire, voltage drop | [Section 5](#5-system-wiring) |
| What is not proven yet | [Section 6](#6-still-to-verify) |

- **UNVERIFIED** means no primary source was found.
- The design topics win where they disagree with this file.
- Part numbers are in each board's `fab/` folder.

## Values in use

| Item | Value |
| --- | --- |
| ADC | TI PCM1863DBTR, 3.3 V only |
| Input divider | 12k / 22k, 22.5k load, clips at 4.5 Vrms at the RCA |
| ADC regulator | TPS7A2033PDBVR behind 4.7 ohm + 10 uF |
| Main input | TPS259470A e-fuse, SS14 to VIN |
| Bay input | 5 A mini blade in Keystone 3568, SMAJ5.0A, then TPS25974L e-fuse at 5.0 A |
| GND_SIG link | 2.2 ohm in series with a 0.2 A PPTC, bypassed by 100 nF |

---

## 1. ADC

### 1.1 Why the PCM1863

- **PCM1861** also fits, but LCSC had 0 to 2 pieces on 2026-12-21. The PCM1863 is the same family, with the same analog front end. Only pins 19 to 25 differ.
- **PCM1808** needs a clean 5 V analog rail, which we do not have [2]. Our 5 V also feeds 640 PWM LEDs. The PCM1863 runs from a 3.3 V regulator and is specified at 80 dB PSRR.
- **Reset defaults are already what we want** [1]: input VINL1/VINR1 single-ended (reg 0x06, 0x07 = 0x41), 0 dB gain (0x01 = 0x00), I2S 24-bit (0x0B = 0x44), slave with clock autodetect (0x20 = 0x01), powered up (0x70 = 0x70). UNVERIFIED on hardware.
- It also allows pseudo-differential inputs (CMRR 56 dB typ), used below against ground-loop hum.

### 1.2 PCM1863 pin connections (TSSOP-30, 0.5 mm pitch)

| Pin | Name | Connect to |
| --- | --- | --- |
| 1 | VINL2/VIN1M | AIN_L_N (left shield sense, section 2) |
| 2 | VINR2/VIN2M | AIN_R_N (right shield sense) |
| 3 | VINL1/VIN1P | AIN_L_P (left signal) |
| 4 | VINR1/VIN2P | AIN_R_P (right signal) |
| 5 | Mic Bias | No connect |
| 6 | VREF | 1 uF to GND, nothing else |
| 7 | AGND | GND |
| 8 | AVDD | +3V3A, 100 nF + 10 uF to GND |
| 9 | XO | No connect |
| 10 | XI | GND. The datasheet ORs XI with SCKI and gives no unused-pin rule: GND is a judgment call, UNVERIFIED. This is a 1.8 V pin, never drive it at 3.3 V |
| 11 | LDO | 100 nF + 10 uF to GND. Internal 1.8 V output, do not load it |
| 12 | DGND | GND |
| 13 | DVDD | +3V3A, 100 nF + 10 uF |
| 14 | IOVDD | +3V3A, 100 nF + 10 uF |
| 15 | SCKI | Teensy 23 (MCLK1) through 33 ohm at the Teensy |
| 16 | LRCK | Teensy 20 (LRCLK1) through 33 ohm at the Teensy |
| 17 | BCK | Teensy 21 (BCLK1) through 33 ohm at the Teensy |
| 18 | DOUT | Teensy 8 (IN1) through 33 ohm at the ADC |
| 19 | GPIO3/INTC | No connect, test point optional |
| 20, 21, 22 | GPIO2, GPIO1, MISO/GPIO0 | 10k each to GND. GPIO0 resets as a digital mic input, so it should not float. 10k is safe if firmware later makes any of them an output |
| 23 | MOSI/SDA | Teensy 18 (SDA) |
| 24 | MC/SCL | Teensy 19 (SCL) |
| 25 | MS/AD | GND: write address 0x94, so 7-bit address **0x4A** |
| 26 | MD0 | GND: selects I2C |
| 27, 28, 29, 30 | VINL4, VINR4, VINL3, VINR3 | **No connect.** Datasheet: "Do not connect unused analog input pins" |

- I2C pull-ups: 4.7k to the **Teensy 3.3 V** pin, one pair for the whole bus. Do not also fit pull-ups on the display module header.
- Teensy pins 23, 21, 20, 8, 18, 19 are confirmed from the PJRC pinout card [3].
- Timing: at 44.1 kHz, 64 fs, half a BCK period is 177 ns. The i.MX RT1060 needs 15 ns data setup [4]; the PCM1808 output delay is 40 ns max, and the PCM186x is the same class. Margin is large.
- The ADC and Teensy lose power together because both come from the same 5 V input. This is only true once the VUSB-VIN trace is cut.

Optional firmware, none of it needed for first sound:

| Write (page 0) | Effect |
| --- | --- |
| 0x06 = 0x50 and 0x07 = 0x50 | Differential VIN1P/VIN1M and VIN2P/VIN2M, for hum rejection |
| 0x01, 0x02 = 0x0C | +6 dB gain, recovers the level lost in differential mode |

---

## 2. Audio input network

### 2.1 Source

- Tap: Denon UDRA-M7 **TAPE OUT** (MD OUT is an equal alternative). K11 R2R feeds the Denon CD IN at 2.7 Vrms, confirmed on FiiO's parameter page [5].
- UNVERIFIED: that TAPE OUT passes CD IN at unity gain, and its output impedance. Assume it may be a passive tap, so do not go below 20k load.
- Check on the bench: play a 0 dBFS 1 kHz sine and measure AC volts at TAPE OUT, unloaded and then with a 22k resistor across it. Expect at most 2.7 Vrms. Source impedance = 22k x (V_open / V_loaded - 1).

### 2.2 Schematic, one channel (left shown, right identical)

```
J_AUDIO.1 L ----+---- R1 12k ----+--------+--------+---- C2 2.2uF ---- AIN_L_P (pin 3)
                |                |        |        |
             D1 IO1           R2 22k   C1 330pF  DZ1/DZ2 back to back
                |                |        |        |
               GND              GND      GND      GND

J_AUDIO.2 L_SH -+---- R3 12k ----+--------+-------------- C4 2.2uF ---- AIN_L_N (pin 1)
                |                |        |
   R5 10 ohm // C5 100nF      R4 22k   C3 330pF
                |                |        |
               GND              GND      GND
```

- J_AUDIO pin order: 1 L, 2 L_SHIELD, 3 R, 4 R_SHIELD.
- D1 is one TPD2E007 for both channels: IO1 = L, IO2 = R, pin 3 = GND. Place it at the connector.
- DZ1/DZ2: two BZT52C3V0, anodes joined, one cathode to the node and the other to GND. On the board the four zeners are D4 to D7, and they are **not fitted**.
- Do **not** clamp the ADC pins to the 3.3 V rail with BAT54S. At full scale the PCM1863 pin swings +/-2.97 V around 1.65 V, which is below ground and above AVDD by design. Rail clamps would distort. Its absolute range is -1.7 V to +5.0 V.

### 2.3 Calculations (PCM1863: 20k typ input, 2.1 Vrms full scale)

| Quantity | Result |
| --- | --- |
| Shunt leg | 22k // 20k = 10.48k |
| Load on the Denon | 12k + 10.48k = **22.5k**. If the ADC input is 20% low (16k): 21.3k |
| Gain | 10.48 / 22.48 = **0.466** (-6.6 dB) |
| Level at the ADC for 2.7 Vrms | 1.26 Vrms, 1.78 V peak |
| Clipping level at the RCA | 2.1 / 0.466 = **4.51 Vrms**, margin **4.4 dB**. Range 4.0 to 5.0 dB for a 24k to 16k ADC input |
| Low corner | 1 / (2 pi x (20k + 7.76k) x 2.2 uF) = **2.6 Hz**. The ADC also has a 1 Hz digital high-pass |
| High corner | R = 12k // 22k // 20k = 5.59k. With 330 pF: **86 kHz** (-0.23 dB at 20 kHz). With an assumed 225 pF of zener capacitance added: 51 kHz (-0.6 dB) |
| Thermal noise | 5.59k over 20 kHz = 1.4 uVrms, below the ADC noise of about 10.5 uVrms (106 dB SNR) |

- The 20% input tolerance is an assumption: the datasheet gives only a typical value.
- Differential mode: one-sided signal against a 4.2 Vrms full scale, so 2.7 Vrms reads -10.5 dBFS. Add 6 dB of PGA gain.
- Match R1/R3 and R2/R4 with 1% parts. Mismatch, not the ADC, will limit hum rejection: expect about 34 dB worst case.

### 2.4 Protection

- ESD: TPD2E007 is bidirectional, 14 V breakdown, +/-13.5 V maximum, 15 pF, IEC 61000-4-2 level 4 [6]. A 3.8 V peak signal does not touch it. A 5 V unidirectional TVS here would clip every negative half cycle.
- Overvoltage: the pin must stay within +/-3.35 V AC of its 1.65 V bias. A 12 V fault gives about 0.8 mA through R1. The zener pair should clamp near 2.6 to 3.1 V at that current. This is an estimate: the zener is specified only at 5 mA (2.85 to 3.15 V). UNVERIFIED, test with a bench supply.
- Zener leakage is 10 uA max at 1 V, against about 160 uA of signal current at 2.7 Vrms. Real leakage is normally far lower. They protect against faults only, and are left out for this reason.
- This does not make a speaker-level connection acceptable. Line level only.

### 2.5 Shields and hum

- Insulate the RCA shells. Do not bond them to each other or anything else.
- Each shield reaches GND only through its own 10 ohm // 100 nF. Loop current then drops its voltage across 10 ohm instead of along the signal shield, and the N inputs sense that voltage so differential mode can subtract it.
- The likely loop is PC earth, USB to the K11, RCA to the Denon, RCA to this board, USB back to the PC. It closes only while the Teensy USB is plugged into the same PC. If it hums, unplug that first. A line-level audio isolation transformer in the RCA lead is the last resort.
- One solid GND plane, no split. Keep the ADC and this network at the audio header, away from the LED buffers and RJ45s, and do not route LED data across it.
- Use short shielded leads from the jacks to J_AUDIO, with each shield on its own pin.

---

## 3. Main board power

```
J_PWR +5V -- U8 TPS259470A e-fuse ------------- +5V_MAIN --+
                                                                +-- C 100uF, 10uF, 100nF
                                                                +-- LED buffers (74AHCT541)
                                                                +-- D3 SS14 ---- Teensy VIN (10uF + 100nF)
                                                                +-- R 4.7 ohm -- U_LDO TPS7A2033 -- +3V3A
```

- **U8 (rev B)**, calculated from the TPS25947 datasheet, not measured:
  - R60 3.3k sets the limit near 1.0 A (about 0.85 to 1.15). C36 10 nF allows short peaks for about 8 ms. After a fault it retries every 0.11 s.
  - R57 510k, R58 75k and R59 150k turn it on above about 3.9 V and shut it off above about 5.9 V (worst case 6.1 V).
  - C37 3.3 nF slows the start, so the output capacitors charge gently.
  - Input survives -15 to 28 V. R57 must stay at 350k or more for reversed input.
  - 28 mohm typ, 45 max: about 0.02 V at 0.5 A.
- **C7** was 1000 uF, now 100 uF. The larger value had no calculation behind it. Rev C moved it 20 mm to the right, out of the way of the microSD card.
- **J14 (rev C)** carries data and ground to the screen, no 5 V. Calculated, not measured:
  - R61 and R62 (1k) limit the current into an unpowered side to about 3.3 mA per wire.
  - R63 (100 ohm) keeps the screen's supply current out of the main board ground. With 48 mV between the two grounds (screen at 1.5 A on 2 m, main board at 0.24 A on 3 m, 18 AWG), about 0.5 mA flows. With a plain wire it would be hundreds of mA.
  - C38 (100 nF) gives the data edges a short return path.
  - If the screen loses its own ground wire, R63 limits the current to 51 mA at most, or 0.26 W, just over its 0.25 W rating.
- **D3 / Teensy VIN**: allowed range is **3.6 to 5.5 V** [3]. Worst case: 5.0 - 0.02 (U8) - 0.45 (D3) = 4.5 V. OK. D3 stops USB power feeding the LED rail, but it does not stop 5 V reaching the PC. **The VUSB-VIN trace must still be cut**, as PJRC states.
- With the trace cut, the Teensy does not run from USB alone. The 5 V supply must be on to program it.
- **TPS7A2033**: IN 1, GND 2, EN 3 (tie to IN), NC 4, OUT 5. Input 1.6 to 6.0 V, output capacitance 1 to 200 uF, PSRR 92 dB at 1 kHz [10]. Chosen over the LP5907, which allows only 10 uF at the output and the ADC needs more than 30 uF.
- LDO input filter: 4.7 ohm with 10 uF, 3.4 kHz corner. Drop is 0.12 V at 25 mA, leaving about 1.4 V of headroom.
- ADC current: 18 mA AVDD + 6.2 mA IOVDD typ [1].

Load estimate on U8 (UNVERIFIED until measured): Teensy 100 mA, AHCT input current 32 x 1.5 mA = 48 mA max, cable charging about 15 mA, ADC 25 mA, display and encoder 50 mA. Total about 240 mA, design limit 500 mA.

Decoupling: 100 nF at every buffer VCC pin, 10 uF per pair of buffers, 100 nF + 10 uF at each ADC supply pin.

---

## 4. Bay board

```
J_TRUNK +5V -- F1 5A mini blade -- +5V_FUSED (D1 SMAJ5.0A to GND) -- U2 e-fuse -- +5V_BAY --+
                                               +-- D2 SS14 to GND, C7 10uF
                                               +-- C1 1000uF/16V, C2 10uF, C3 100nF
                                               +-- R 1k -- green LED -- GND
                                               +-- U1 74AHCT125 (100nF at pin 14)
                                               +-- J_COL1..4 pin 1

RJ45 signal n -- U1 nA, with 10k to GND.  U1 nY -- 100 ohm -- J_COLn pin 2.  nOE all to GND.
RJ45 pins 2, 6, 4, 8 = GND_SIG -- 2.2 ohm -- PPTC 0.2A -- GND, with 100 nF from GND_SIG to GND.
```

The channel to pin table is in [Controller](../../docs/design/CONTROLLER.md#cable-to-the-bay-boards). U1 pin 7 is GND and pin 14 is VCC.

- **Fuse changed to 5 A on 2026-12-22** (was 7.5 A). The Littelfuse 297 table lets a fuse carry 110% for at least 100 h and take up to 600 s at 135%, so a 7 A partial short may never open a 7.5 A fuse. A 5 A fuse opens within 600 s at 6.75 A. Full white is 4.8 A, 96% of 5 A, so firmware caps each bay at 3.75 A. Listed values are 129 mV drop at rated current and 17.75 mohm (LCSC), so about 67 to 97 mV at 3.75 A.
- **E-fuse U2 (rev B).** Calculated from the TPS2597 datasheet, not measured:
  - Trip current is about 5750 / R19. 1.15k gives 5.0 A, about 4.5 to 5.4 A.
  - Trip delay is 1.52 V x C8 / 2 uA. 10 nF gives about 7.6 ms (4.7 to 11.6). A hard short trips near 10 A in about 0.55 us.
  - R16, R17 and R18 turn it on above about 3.7 V and cut it off above about 5.8 V.
  - C9 slows start-up to about 0.8 V/ms, so C1 charges at about 0.8 A.
  - It adds 9.8 mohm typ, 18.3 max: 47 to 88 mV at 4.8 A.
- **Receiver confirmed.** 74AHCT125: 4.5 to 5.5 V supply, VIH 2.0 V, VIL 0.8 V, inputs rated to 7 V absolute regardless of VCC, so a live data cable into an unpowered bay is safe [11]. 10k pulldown leaves inputs at a defined low with the cable out.
- **WS2812B limits**: VDD 3.5 to 5.3 V, data high at least 0.7 VDD [12]. 3.3 V data would miss that at 5 V, so the 5 V buffer is required. Never set the supply above 5.3 V.
- **Series resistor, 100 ohm at the bay output** (was 47 ohm until 2026-12-22)**.** AHCT125 output resistance is at most about 55 ohm low and 88 ohm high (from VOL 0.44 V and VOH 3.8 V at 8 mA), so expect 25 to 40 ohm typ (UNVERIFIED). Use 75 ohm at the main board to reach about 100 ohm in total.
- **Bulk**: 1000 uF 16 V, 28 mohm, 10 x 16 mm. A 4.8 A step drops about 0.13 V across its ESR. All eight bays plus the main board present 9000 uF to the supply at start. LRS-200 publishes no capacitive load limit: UNVERIFIED, test the start-up.
- **D1**: if the trunk is reversed, D1 conducts forward and opens the fuse instead of killing 80 LEDs. It may fail short, which is safe.

### Why the 2.2 ohm link needs a PPTC
In normal use a 100 to 150 mV ground shift puts about 50 to 70 mA through it. If a bay loses its trunk GND wire, all its LED current tries to return through this link and the Cat5e. A bare 2.2 ohm 0.25 W part could then see up to 11 W inside a printed and MDF frame. A 1206L020 PPTC (0.20 A hold, 0.42 A trip, 24 V, 0.65 to 2.6 ohm [13]) limits it.

### Copper (IPC-2221, 1 oz, 10 C rise)
I = 0.048 x dT^0.44 x A^0.725 on outer layers, constant 0.024 for inner layers. The formula is the commonly published fit, not checked against the standard itself: UNVERIFIED.

| Current | Outer width | Inner width | Use |
| --- | --- | --- | --- |
| 1.2 A | 0.39 mm | 1.0 mm | Column output: draw 2 mm |
| 3 A | 1.4 mm | 3.6 mm | |
| **5 A** | **2.8 mm** | **7.2 mm** | Bay trunk, fuse, bulk: draw **at least 6 mm**, pour where possible |
| 7.5 A | 4.8 mm | 12.6 mm | Above the 5 A fuse rating, so a 6 mm trace survives until the fuse opens |

Bay bottom layer: solid GND. Use no thermal relief on J_TRUNK and F1 pads, or at least four 1.5 mm spokes. For any 5 A layer change, use at least ten 0.3 mm vias.

---

## 5. System wiring

### 5.1 Supply and firmware cap

- Worst case: 640 x 60 mA = 38.4 A plus 0.5 A for the main board = 38.9 A. The 60 mA per LED is UNVERIFIED for this strip.
- **LRS-200-5**: 40 A, 200 W, adjustable 4.5 to 5.5 V, 150 mVp-p ripple, overload at 110 to 140%, OVP at 5.75 to 6.75 V [14]. It carries full white even if the firmware hangs. Set it to **5.10 V** at light load, measured with a meter.
- LRS-350-5 (60 A) is the alternative if the supply box runs warm. It adds nothing electrically.
- **Firmware cap: 24 A total**, 60% of the supply. The formula is in [LEDs](../../docs/design/LEDS.md#current-caps).

### 5.2 Fuses and wire

| Run | Load, worst case | Fuse at the supply | Wire |
| --- | --- | --- | --- |
| Trunk A, bays 1 to 4 | 19.2 A | **20 A** ATO blade | 10 AWG, + and - |
| Trunk B, bays 5 to 8 | 19.2 A | **20 A** ATO blade | 10 AWG, + and - |
| Main board | 0.5 A | **3 A** blade | 18 AWG, own pair back to the supply |
| Bay pigtail | 4.8 A | 5 A blade and 5 A e-fuse on the bay board | 14 AWG, **at most 150 mm** |
| Column | 1.2 A | None beyond the bay fuse and e-fuse | 22 AWG |

- The trunk fuse is 20 A to suit the TE trunk plugs, rated 19 A. With the 3.75 A bay cap a trunk carries 15 A. The 19.2 A worst case is uncapped.
- The 14 AWG pigtail ahead of the bay fuse is protected only by the trunk fuse. Keep it short and sleeved.
- Fuse holders go within 150 mm of the supply positive terminal.
- Join all returns at the supply -V terminal. Do not run the main board return through a trunk.
- Leave the supply -V isolated from mains earth. Bonding it adds another path for the hum loop.

### 5.3 Voltage drop to the farthest bay

Worked example at full white, from before the power entry moved to the floor of bay 4: entry at x = 1025 mm, 1.0 m from supply to frame, 10 AWG = 3.28 mohm/m. The current length limits are in [Power](../../docs/design/POWER.md#fuses-and-wire).

| Segment | Drop, both conductors |
| --- | --- |
| Supply to frame, 1.0 m at 19.2 A | 126 mV |
| Trunk A to bay 1, 0.91 m tapering 19.2 / 14.4 / 9.6 / 4.8 A | 71 mV |
| Pigtail, 150 mm at 4.8 A | 12 mV |
| Bay fuse | 86 mV |
| Bay e-fuse, worst case (rev B) | 88 mV |
| Terminals and board (estimate) | 30 mV |
| **At the bay 1 output** | **413 mV**, so 4.69 V from 5.10 V |
| 22 AWG column lead, 0.4 m | 51 mV |

- Under the 24 A cap spread evenly this falls to about 0.2 V. AHCT125 needs 4.5 V, so there is about 0.19 V of margin at full white.
- Each extra metre costs 126 mV at full white.

### 5.4 Mains

LRS supplies have exposed screw terminals, so the supply needs its own earthed box. The parts are in [Power](../../docs/design/POWER.md#mains-side).

---

## 6. Still to verify

1. TAPE OUT level and impedance (section 2.1).
2. LRS-200 start into 9000 uF.
3. PCM1863 running from reset defaults. The I2C lines are routed, so firmware can configure it if needed.
4. Zener clamp voltage at 1 mA (section 2.4), only if D4 to D7 are ever fitted.
5. Keystone 3568 current rating. The sheet gives 15 to 30 A for its blade parts, but no figure was tied to 3568.

---

## 7. Sources

1. TI PCM186x datasheet SLAS831D: https://www.ti.com/lit/ds/symlink/pcm1861.pdf
2. TI PCM1808 datasheet SLES177B: https://www.ti.com/lit/ds/symlink/pcm1808.pdf
3. PJRC Teensy 4.1 page and pinout card: https://www.pjrc.com/store/teensy41.html, https://www.pjrc.com/teensy/card11a_rev4_web.pdf
4. NXP i.MX RT1060 datasheet, SAI timing: https://www.pjrc.com/teensy/IMXRT1060CEC_rev0_1.pdf
5. FiiO K11 R2R parameters: https://fiio.com/k11r2r_parameters
6. TI TPD2E007 datasheet: https://www.ti.com/lit/ds/symlink/tpd2e007.pdf
7. AOS AO3401A datasheet: https://www.aosmd.com/pdfs/datasheet/AO3401A.pdf
8. Bourns MF-MSMF datasheet, via LCSC C210834
9. Littelfuse SMAJ datasheet, via LCSC C83329
10. TI TPS7A20 datasheet: https://www.ti.com/lit/ds/symlink/tps7a20.pdf
11. TI SN74AHCT125 datasheet SCLS264R: https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf
12. WorldSemi WS2812B datasheet: https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf
13. Littelfuse 1206L datasheet, via LCSC C207035
14. MEAN WELL LRS-200 specification: https://www.meanwell.com/Upload/PDF/LRS-200/LRS-200-SPEC.PDF
