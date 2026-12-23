# Audio input and power design notes

Date: 2026-12-21. Scope: ADC, audio input network, main board power, bay board, system wiring.
Stock figures are LCSC/JLCPCB on 2026-12-21. "UNVERIFIED" means I found no primary source for it.

## 0. Decisions

| Item | Value | Contract |
| --- | --- | --- |
| ADC | **TI PCM1863DBTR** (C529569, 3035 in stock), 3.3 V only, I2C on pins 18/19 | Change, needs orchestrator approval |
| Contract ADC | PCM1861: rejected, all three LCSC listings have 0 to 2 pieces | Electrically fine, not buyable at LCSC |
| Contract fallback | PCM1808 (C55513, 41k in stock): works, fully specified in section 1.3 | Needs a clean 5 V analog rail, which we do not have |
| Input divider | 12k / 22k, 22.5k load, clips at 4.5 Vrms at the RCA | Meets 20k and 2.7 Vrms |
| ADC regulator | TPS7A2033PDBVR behind 4.7 ohm + 10 uF | As contract |
| Main input | TPS259470A e-fuse, SS14 to VIN | Replaced the PPTC, FET and TVS in rev B, 2026-12-22 |
| Bay fuse | 5 A mini blade in Keystone 3568 | Changed from 7.5 A, 2026-12-22. Backup since rev B |
| Bay e-fuse | TPS25974L, 5.0 A, latches off | Added in rev B, 2026-12-22 |
| GND_SIG link | 2.2 ohm **in series with a 0.2 A PPTC**, both bypassed by 100 nF | Change |
| Bay TVS | SMAJ5.0A after the fuse | Addition |
| Supply | 5 V 40 A (MEAN WELL LRS-200-5), set to 5.10 V | New |
| Firmware cap | 24 A total LED current, 3.75 A per bay | New |

## 1. ADC

### 1.1 Why not PCM1861, and why PCM1863 before PCM1808

- PCM1861 meets the requirement on paper: MD1 = MD0 = low is slave mode with 256/384/512 fs autodetect, 44.1 kHz with 11.2896 MHz SCKI, 64 BCK per frame [1]. Live stock is C2667026: 0, C1520833: 0, C2667047 (-Q1): 2.
- PCM1863 is the same family, datasheet, package and analog front end. Pins 1 to 18 and 26 to 30 match the PCM1861. Only pins 19 to 25 differ (I2C/GPIO in place of mode straps).
- **PCM1863 reset defaults are already the configuration we want** [1]: input VINL1/VINR1 single-ended (reg 0x06, 0x07 = 0x41), 0 dB gain (0x01 = 0x00), I2S 24-bit (0x0B = 0x44), slave with clock autodetect (0x20 = 0x01), powered up (0x70 = 0x70). By the register map it should produce audio with no I2C writes. UNVERIFIED on hardware.
- PCM1808 needs VCC 4.5 to 5.5 V, and its full scale (0.6 VCC) and reference (0.5 VCC) track that pin [2]. Its datasheet gives no PSRR figure. Our 5 V rail also feeds 640 PWM LEDs, and an LDO cannot make 5 V from 5 V. PCM1863 runs from a 3.3 V LDO and is specified at 80 dB PSRR.
- PCM1863 also allows pseudo-differential inputs (CMRR 56 dB typ), used below against ground-loop hum.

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
| 10 | XI | GND. The datasheet ORs XI with SCKI and gives no unused-pin rule: GND is my choice, UNVERIFIED. This is a 1.8 V pin, never drive it at 3.3 V |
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

If PCM1861 stock returns: same footprint, but strap pins 20, 21, 22, 23, 24, 25, 26 to GND (MD6, MD5, MD4, MD2, MD3, MD1, MD0). It could be a drop-in alternative only if 23 and 24 are isolated from I2C. I do not recommend designing for both.

### 1.3 Contract fallback: PCM1808 (use only if PCM1863 is refused)

| Pin | Name | Connect to |
| --- | --- | --- |
| 1 | VREF | 100 nF + 10 uF to GND |
| 2 | AGND | GND |
| 3 | VCC | +5VA, 100 nF + 10 uF. +5VA = +5V_MAIN through 10 ohm with 1000 uF to GND (16 Hz corner, 0.11 V drop at 11 mA max) |
| 4 | VDD | +3V3A, 100 nF + 10 uF |
| 5 | DGND | GND, joined to AGND under the chip |
| 6 | SCKI | Teensy 23 via 33 ohm |
| 7 | LRCK | Teensy 20 via 33 ohm |
| 8 | BCK | Teensy 21 via 33 ohm |
| 9 | DOUT | Teensy 8 via 33 ohm |
| 10 | MD0 | 10k to GND (slave) |
| 11 | MD1 | 10k to GND (slave, 256/384/512 fs autodetect) |
| 12 | FMT | 10k to GND (I2S 24-bit) |
| 13 | VINL | Left network |
| 14 | VINR | Right network |

- Network per channel: 30k series, 12k shunt, 560 pF shunt, 2.2 uF into the pin (60k typ). Load 40k. Gain 0.25. Full scale 3.0 Vpp at VCC = 5 V, so it clips at 4.24 Vrms at the RCA (3.9 dB margin). At VCC = 4.75 V: 4.03 Vrms, 3.5 dB. Corners 1.1 Hz and 37.9 kHz.
- Clamp the pin with BAT54S to GND and +5VA (allowed range is -0.3 V to VCC + 0.3 V).
- KiCad 10 has no PCM1808 symbol: **custom symbol needed**. Footprint Package_SO:TSSOP-14_4.4x5mm_P0.65mm.
- Risk: LED PWM and frame-rate ripple on +5VA is attenuated by only about 12 dB at 60 Hz before it reaches the reference.

## 2. Audio input network

### 2.1 Source

- Tap: Denon UDRA-M7 **TAPE OUT** (MD OUT is an equal alternative). K11 R2R feeds the Denon CD IN at 2.7 Vrms, confirmed on FiiO's parameter page [5].
- UNVERIFIED: that TAPE OUT passes CD IN at unity gain, and its output impedance. The only UDRA-M7 service manual I could reach was a low-resolution preview of the schematic, and its values are not legible. Assume it may be a passive tap, so do not go below 20k load.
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

- J_AUDIO pin order: 1 L, 2 L_SHIELD, 3 R, 4 R_SHIELD (contract order).
- D1 is one TPD2E007 for both channels: IO1 = L, IO2 = R, pin 3 = GND. Place it at the connector.
- DZ1/DZ2: two BZT52C3V0, anodes joined, one cathode to the node and the other to GND.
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

- The 20% input tolerance is my assumption: the datasheet gives only a typical value.
- Differential mode: one-sided signal against a 4.2 Vrms full scale, so 2.7 Vrms reads -10.5 dBFS. Add 6 dB of PGA gain.
- Match R1/R3 and R2/R4 with 1% parts. Mismatch, not the ADC, will limit hum rejection: expect about 34 dB worst case.

### 2.4 Protection

- ESD: TPD2E007 is bidirectional, 14 V breakdown, +/-13.5 V maximum, 15 pF, IEC 61000-4-2 level 4 [6]. A 3.8 V peak signal does not touch it. A 5 V unidirectional TVS here would clip every negative half cycle.
- Overvoltage: the pin must stay within +/-3.35 V AC of its 1.65 V bias. A 12 V fault gives about 0.8 mA through R1. The zener pair should clamp near 2.6 to 3.1 V at that current. This is an estimate: the zener is specified only at 5 mA (2.85 to 3.15 V). UNVERIFIED, test with a bench supply.
- Zener leakage is 10 uA max at 1 V, against about 160 uA of signal current at 2.7 Vrms. Real leakage is normally far lower. If distortion shows on the display, remove DZ1 to DZ4: they protect against faults only.
- This does not make a speaker-level connection acceptable. Line level only.

### 2.5 Shields and hum

- RCA jacks must be the **insulated panel type**. The I/O plate is printed plastic, which helps. Do not bond the shells to anything else.
- Each shield reaches GND only through its own 10 ohm // 100 nF. Loop current then drops its voltage across 10 ohm instead of along the signal shield, and the N inputs sense that voltage so differential mode can subtract it.
- The likely loop is PC earth, USB to the K11, RCA to the Denon, RCA to this board, USB back to the PC. It closes only while the Teensy USB is plugged into the same PC. If it hums, unplug that first. A line-level audio isolation transformer in the RCA lead is the last resort.
- One solid GND plane, no split. Keep the ADC and this network at the audio header, away from the LED buffers and RJ45s, and do not route LED data across it.
- Use short shielded leads from the jacks to J_AUDIO, with each shield on its own pin.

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
- **C7** was 1000 uF, now 100 uF. The larger value had no calculation behind it.
- **D3 / Teensy VIN**: allowed range is **3.6 to 5.5 V** [3]. Worst case: 5.0 - 0.02 (U8) - 0.45 (D3) = 4.5 V. OK. D3 stops USB power feeding the LED rail, but it does not stop 5 V reaching the PC. **The VUSB-VIN trace must still be cut**, as PJRC states.
- With the trace cut, the Teensy does not run from USB alone. The 5 V supply must be on to program it.
- **TPS7A2033**: IN 1, GND 2, EN 3 (tie to IN), NC 4, OUT 5. Input 1.6 to 6.0 V, output capacitance 1 to 200 uF, PSRR 92 dB at 1 kHz [10]. I chose it over LP5907 because LP5907 allows only 10 uF at the output and the ADC needs more than 30 uF.
- LDO input filter: 4.7 ohm with 10 uF, 3.4 kHz corner. Drop is 0.12 V at 25 mA, leaving about 1.4 V of headroom.
- ADC current: 18 mA AVDD + 6.2 mA IOVDD typ [1].

Load estimate on U8 (UNVERIFIED until measured): Teensy 100 mA, AHCT input current 32 x 1.5 mA = 48 mA max, cable charging about 15 mA, ADC 25 mA, display and encoder 50 mA. Total about 240 mA, design limit 500 mA.

Decoupling: 100 nF at every buffer VCC pin, 10 uF per pair of buffers, 100 nF + 10 uF at each ADC supply pin.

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

| Bay column | RJ45 signal / return | U1 in, out, OE |
| --- | --- | --- |
| 1 | 1 / 2 | 2, 3, 1 |
| 2 | 3 / 6 | 5, 6, 4 |
| 3 | 5 / 4 | 9, 8, 10 |
| 4 | 7 / 8 | 12, 11, 13 |

U1 pin 7 is GND and pin 14 is VCC.

- **Fuse changed to 5 A on 2026-12-22** (was 7.5 A). The Littelfuse 297 table lets a fuse carry 110% for at least 100 h and take up to 600 s at 135%, so a 7 A partial short may never open a 7.5 A fuse. A 5 A fuse opens within 600 s at 6.75 A. Full white is 4.8 A, 96% of 5 A, so firmware caps each bay at 3.75 A. Listed values are 129 mV drop at rated current and 17.75 mohm (LCSC), so about 67 to 97 mV at 3.75 A.
- **E-fuse U2 (rev B).** Calculated from the TPS2597 datasheet, not measured:
  - Trip current is about 5750 / R19. 1.15k gives 5.0 A, about 4.5 to 5.4 A.
  - Trip delay is 1.52 V x C8 / 2 uA. 10 nF gives about 7.6 ms (4.7 to 11.6). A hard short trips near 10 A in about 0.55 us.
  - R16, R17 and R18 turn it on above about 3.7 V and cut it off above about 5.8 V.
  - C9 slows start-up to about 0.8 V/ms, so C1 charges at about 0.8 A.
  - It adds 9.8 mohm typ, 18.3 max: 47 to 88 mV at 4.8 A.
- **Receiver confirmed.** 74AHCT125: 4.5 to 5.5 V supply, VIH 2.0 V, VIL 0.8 V, inputs rated to 7 V absolute regardless of VCC, so a live data cable into an unpowered bay is safe [11]. 10k pulldown leaves inputs at a defined low with the cable out.
- **WS2812B limits**: VDD 3.5 to 5.3 V, data high at least 0.7 VDD [12]. 3.3 V data would miss that at 5 V, so the 5 V buffer is required. Never set the supply above 5.3 V.
- **Series resistor, 100 ohm at the bay output** (was 47 ohm until 2026-12-22)**.** AHCT125 output resistance is at most about 55 ohm low and 88 ohm high (from VOL 0.44 V and VOH 3.8 V at 8 mA), so expect 25 to 40 ohm typ (UNVERIFIED). Use 75 ohm at the main board to reach the contract's 100 ohm total.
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

## 5. System wiring

### 5.1 Supply and firmware cap

- Worst case: 640 x 60 mA = 38.4 A plus 0.5 A for the main board = 38.9 A. The 60 mA per LED comes from the contract and is UNVERIFIED for this strip.
- **LRS-200-5**: 40 A, 200 W, adjustable 4.5 to 5.5 V, 150 mVp-p ripple, overload at 110 to 140%, OVP at 5.75 to 6.75 V [14]. It carries full white even if the firmware hangs. Set it to **5.10 V** at light load, measured with a meter.
- LRS-350-5 (60 A) is the alternative if the supply box runs warm. It adds nothing electrically.
- **Firmware cap: 24 A total**, 60% of the supply. Sum the R, G and B bytes over the frame, estimate I = 0.64 A idle + 20 mA x sum / 255, and scale the frame down above 24 A. The idle figure (1 mA per LED) is UNVERIFIED. Measure one column at full white and correct the constant.

### 5.2 Fuses and wire

| Run | Load, worst case | Fuse at the supply | Wire |
| --- | --- | --- | --- |
| Trunk A, bays 1 to 4 | 19.2 A | **25 A** ATO blade | 10 AWG, + and - |
| Trunk B, bays 5 to 8 | 19.2 A | **25 A** ATO blade | 10 AWG, + and - |
| Main board | 0.5 A | **3 A** blade | 18 AWG, own pair back to the supply |
| Bay pigtail | 4.8 A | 5 A blade and 5 A e-fuse on the bay board | 14 AWG, **at most 150 mm** |
| Column | 1.2 A | None beyond the bay fuse and e-fuse | 22 AWG (the JST SM plug takes 22 AWG at most) |

- Use 25 A, not 30 A: the 14 AWG pigtail ahead of the bay fuse is protected only by the trunk fuse. Keep it short and sleeved.
- Fuse holders go within 150 mm of the supply positive terminal.
- Join all returns at the supply -V terminal. Do not run the main board return through a trunk.
- Leave the supply -V isolated from mains earth. Bonding it adds another path for the hum loop.

### 5.3 Voltage drop to the farthest bay

Assumes entry at the I/O plate (x = 1025 mm, near bay 5), 1.0 m from supply to frame, 10 AWG = 3.28 mohm/m, full white.

| Segment | Drop, both conductors |
| --- | --- |
| Supply to I/O plate, 1.0 m at 19.2 A | 126 mV |
| Trunk A to bay 1, 0.91 m tapering 19.2 / 14.4 / 9.6 / 4.8 A | 71 mV |
| Pigtail, 150 mm at 4.8 A | 12 mV |
| Bay fuse | 86 mV |
| Bay e-fuse, worst case (rev B) | 88 mV |
| Terminals and board (estimate) | 30 mV |
| **At the bay 1 output** | **413 mV**, so 4.69 V from 5.10 V |
| 22 AWG column lead, 0.4 m | 51 mV |

- Under the 24 A cap spread evenly this falls to about 0.2 V. AHCT125 needs 4.5 V, so there is about 0.19 V of margin at full white.
- Keep the supply within 1.5 m. Each extra metre costs 126 mV at full white.

### 5.4 Mains

**No mains wiring goes inside the MDF and printed frame.** LRS supplies have exposed screw terminals. Put the supply in its own earthed metal or flame-rated enclosure with a fused IEC C14 inlet, a switch, strain relief and ventilation, with FG tied to earth. Only 5 V crosses to the frame. If Caleb has not wired mains before, have someone qualified check it.

## 6. BOM

Every symbol and footprint named here was checked in the installed KiCad 10 libraries. With the PCM1863 no custom symbol is needed for the parts below. PCM1808 would need one. Two symbols are pin-identical stand-ins: set their value and MPN.

### 6.1 Main board: audio and power only

| Ref | Value | MPN | LCSC | Package | Symbol | Footprint |
| --- | --- | --- | --- | --- | --- | --- |
| U_ADC | PCM1863 | PCM1863DBTR | C529569 | TSSOP-30 | Audio:PCM1862DBT (same pinout, set value to PCM1863) | Package_SO:TSSOP-30_4.4x7.8mm_P0.5mm |
| U_LDO | 3.3 V LDO | TPS7A2033PDBVR | C2862740 | SOT-23-5 | Regulator_Linear:TPS7A20xxxDBV | Package_TO_SOT_SMD:SOT-23-5 |
| D1 | TPD2E007 | TPD2E007DCKR | C464811 | SOT-323 | Power_Protection:TPD2E2U06DCK (same pins: 1 IO1, 2 IO2, 3 GND; set value and MPN to TPD2E007) | Package_TO_SOT_SMD:SOT-323_SC-70 |
| DZ1 to DZ4 | 3.0 V | BZT52C3V0 | C19077395 | SOD-123 | Device:D_Zener | Diode_SMD:D_SOD-123 |
| J_AUDIO | 4-pin locking | B04B-XASK-1(LF)(SN) | C264994 | JST XA 2.5 mm | Connector_Generic:Conn_01x04 | Connector_JST:JST_XA_B04B-XASK-1_1x04_P2.50mm_Vertical |
| R1, R3, R1R, R3R | 12k 1% | 0603WAF1202T5E | C22790 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R2, R4, R2R, R4R | 22k 1% | 0603WAF2202T5E | C31850 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R5, R5R | 10 ohm | 1206W4F100JT5E | C17903 | 1206 | Device:R | Resistor_SMD:R_1206_3216Metric |
| C1, C3 (x4) | 330 pF C0G | CL10C331JB8NNNC | C1664 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| C2, C4 (x4) | 2.2 uF 25 V X7R | GRM21BR71E225KE11L | C77081 | 0805 | Device:C | Capacitor_SMD:C_0805_2012Metric |
| C_VREF | 1 uF 25 V X7R | CL10B105KA8NNNC | C29936 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| C_100n | 100 nF 50 V | CC0603KRX7R9BB104 | C14663 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| C_10u | 10 uF 25 V | CL21A106KAYNNNE | C15850 | 0805 | Device:C | Capacitor_SMD:C_0805_2012Metric |
| R_I2S (x4) | 33 ohm | 0603WAF330JT5E | C23140 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R_I2C (x2) | 4.7k | 0603WAF4701T5E | C23162 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R_FILT | 4.7 ohm 1% | 0603WAF470KT5E | C23164 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| J_PWR | 2-pole 5.08 mm | Phoenix 1715721 | C480516 | MKDS 1,5 | Connector:Screw_Terminal_01x02 | TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal |
| U8 | E-fuse | TPS259470ARPWR | C3662799 | VQFN-HR-10 | spectrum_main:TPS259470A | spectrum_main:TPS25947_RPW0010A |
| R57 | 510k 1% | 0603WAF5103T5E | C23192 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R58 | 75k 1% | 0603WAF7502T5E | C23242 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R59 | 150k 1% | 0603WAF1503T5E | C22807 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R60 | 3.3k 1% | 0603WAF3301T5E | C22978 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| C36 | 10 nF 50 V | 0603B103K500NT | C57112 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| C37 | 3.3 nF 50 V | CL10B332KB8NNNC | C1613 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| R_GPIO (x4) | 10k | 0603WAF1002T5E | C25804 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| D3 | Schottky 1 A | SS14 | C2480 | SMA | Diode:SS14 | Diode_SMD:D_SMA |
| C_BULK | 100 uF 25 V | ERG25V100M6X11 | C47344175 | D6.3 x 11 | Device:C_Polarized | Capacitor_THT:CP_Radial_D6.3mm_P2.50mm |

### 6.2 Bay board (one of eight)

| Ref | Value | MPN | LCSC | Package | Symbol | Footprint |
| --- | --- | --- | --- | --- | --- | --- |
| J_TRUNK | 2-pole, 24 A, 12 AWG max | Phoenix 1711725 | C89120 | MKDS 3 | Connector:Screw_Terminal_01x02 | TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal |
| F1 holder | Mini blade | Keystone 3568 | C5249699 | THT | Device:Fuse | Fuse:Fuseholder_Blade_Mini_Keystone_3568 |
| F1 fuse | 5 A 32 V | 0297005.WXNV | C151093 | Mini blade | Not placed | None |
| D1 | TVS | SMAJ5.0A | C83329 | SMA | Diode:SMAJ5.0A | Diode_SMD:D_SMA |
| C1 | 1000 uF 16 V | ERZ1CM102G16OT | C106707 | D10 x 16 | Device:C_Polarized | Capacitor_THT:CP_Radial_D10.0mm_P5.00mm |
| C2, C7 | 10 uF 25 V | CL21A106KAYNNNE | C15850 | 0805 | Device:C | Capacitor_SMD:C_0805_2012Metric |
| C3 to C6 | 100 nF 50 V | CC0603KRX7R9BB104 | C14663 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| U1 | 74AHCT125 | SN74AHCT125DR | C155176 | SOIC-14 | 74xx:74AHCT125 | Package_SO:SOIC-14_3.9x8.7mm_P1.27mm |
| J_DATA | RJ45, shielded, LEDs unused | RJHSE5385 | C464588 | THT | Connector:8P8C_LED_Shielded | Connector_RJ:RJ45_Amphenol_RJHSE538X |
| J_COL1 to 4 | 3-pole 5.08 mm | Phoenix 1715734 | C480520 | MKDS 1,5 | Connector:Screw_Terminal_01x03 | TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal |
| R1 to R4 | 10k | 0603WAF1002T5E | C25804 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R5 to R8 | 100 ohm | 0603WAF1000T5E | C22775 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| U2 | E-fuse | TPS25974LRPWR | C3662931 | VQFN-HR-10 | spectrum_bay:TPS25974L | spectrum_bay:TPS25974L_RPW0010A |
| D2 | Schottky | SS14 | C2480 | SMA | Diode:SS14 | Diode_SMD:D_SMA |
| C8 | 10 nF 50 V | 0603B103K500NT | C57112 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| C9 | 3.3 nF 50 V | CL10B332KB8NNNC | C1613 | 0603 | Device:C | Capacitor_SMD:C_0603_1608Metric |
| R16 | 330k 1% | 0603WAF3303T5E | C23137 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R17 | 56k 1% | 0603WAF5602T5E | C23206 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R18 | 100k 1% | 0603WAF1003T5E | C25803 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R19 | 1.15k 1% | 0603WAF1151T5E | C22834 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| R9 | 2.2 ohm | AC1206FR-072R2L | C144499 | 1206 | Device:R | Resistor_SMD:R_1206_3216Metric |
| F2 | PPTC 0.2 A | 1206L020YR | C207035 | 1206 | Device:Polyfuse | Fuse:Fuse_1206_3216Metric |
| R10, R15 | 1k | 0603WAF1001T5E | C21190 | 0603 | Device:R | Resistor_SMD:R_0603_1608Metric |
| LED1, LED2 | Green | XL-1608UGC-04 | C965804 | 0603 | Device:LED | LED_SMD:LED_0603_1608Metric |
| LED3 | Red | KT-0603R | C2286 | 0603 | Device:LED | LED_SMD:LED_0603_1608Metric |

- Use the same RJ45 on both boards: 16 needed, 956 in stock at 1.49 USD. On a shielded jack, tie SH to power GND on the main board only and leave it open on the bay board. Use unshielded cable. RJHSE5385 against the RJHSE538X footprint was matched by family name: check it against the Amphenol drawing.
- Cheaper RJ45: HCTL HC-RJ45-5JA-1-6-Y (C3010544, 0.22 USD, 4038 in stock, unshielded). Its signal pads share the RJHSE538X geometry, but the post holes sit about 0.2 mm off, so it needs a **custom footprint**.
- Fit 16 x 10 mm capacitors upright: 16 mm plus the board and standoffs stays under the 28 mm limit.
- The Teensy 4.1 has no symbol in the KiCad libraries: custom symbol and footprint needed (main board engineer).

## 7. Open issues

1. **I/O plate openings are too small for the power wiring.** cad/common.sculta gives two 12 mm holes, one 8 mm hole and one 14 x 8 mm slot. Two 10 AWG pairs plus an 18 AWG pair will not pass the 8 mm hole. The plate needs a larger cable entry or panel power connectors rated above 25 A.
2. TAPE OUT level and impedance (section 2.1).
3. Zener clamp voltage at 1 mA (section 2.4).
4. RJHSE5385 footprint match and LRS-200 start into 9000 uF.
5. PCM1863 running from reset defaults without I2C: test on the first board. The I2C lines are routed, so firmware can configure it if needed.
6. Holder current rating: the Keystone sheet gives 15 to 30 A for its blade parts, but I could not tie a figure to 3568. UNVERIFIED.

## 8. Sources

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
