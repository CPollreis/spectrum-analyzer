# Teensy 4.1 interfaces

Library source was read on 2026-12-21 (master branches). Facts without a tag were read in a primary source. **UNVERIFIED** means they were not. **ESTIMATE** means calculated or judged here, not measured.

## Short answers

- OctoWS2811 can drive 32 outputs on the pins below while `AudioInputI2S` runs. No shared pin, timer, clock or interrupt was found in source. This is a source review, not a bench test.
- All 42 edge pins are used exactly once. There are no spares.
- The sides cannot split 16/16 with straight routing. Pins 31 and 32 (left side) go around the front end of the Teensy to bay 8.
- Use the 74AHCT541, not the 245.
- Pull the buffer enable up to 3.3 V, never 5 V. Teensy pins are not 5 V tolerant.

## 1. OctoWS2811 next to I2S input

| Resource | OctoWS2811 on Teensy 4.x | AudioInputI2S | Conflict |
| --- | --- | --- | --- |
| Pins | Any list up to `NUM_DIGITAL_PINS`. Pins must be on GPIO6 to 9, which covers all of 0 to 41 | 8, 20, 21, 23 | None if the list avoids these four. The library's **default** 8-pin list contains 8, 20 and 21, so always pass a custom list |
| Timer | QuadTimer4 channels 0, 1, 2 | None | None |
| Clock | Peripheral bus clock (`F_BUS_ACTUAL`) | Audio PLL (PLL4) | None |
| XBAR | Outputs to DMA requests 30, 31, 94 | None | None |
| DMA | 3 channels, triggered by XBAR | 1 channel, triggered by SAI1 receive | None. Channels are allocated from a shared pool of 16 |
| Interrupt | One, on DMA channel 2 | DMA half and full buffer, then a software interrupt at priority 208 | None (see below) |
| Memory | 10,240 byte transmit buffer in RAM2, plus your frame buffers | 512 byte receive buffer in RAM2, plus audio blocks | None |

Details that matter:

- **GPIO ports.** The DMA writes set and clear masks to all four ports each bit. The library moves only the listed pins from the fast ports (GPIO6 to 9) to the DMA-reachable ports (GPIO1 to 4). Other pins keep working normally. After `begin()`, `digitalWriteFast()` on an LED pin has no visible effect.
- **No refill interrupt here.** The transmit buffer holds 80 bytes per strip. 20 RGB LEDs need 60, so the whole frame is prepared inside `show()` and the refill interrupt is never enabled. Audio interrupts cannot corrupt a frame part way through.
- **DMA load.** LED DMA makes three 16-byte transfers per 1.25 us bit. I2S makes one 2-byte transfer about every 11 us and has a hardware FIFO. Starvation is very unlikely (ESTIMATE).
- **Things to avoid:** `AudioInputAnalog` and the ADC library also use QuadTimer4. OctoWS2811 allows only one instance.
- Frame buffer memory on Teensy 4.x is ordinary RGB bytes: 20 x 32 x 3 = 1,920 bytes each. The "6 ints per LED" rule in the PJRC page is for 8 strips.

Sources: [OctoWS2811_imxrt.cpp](https://github.com/PaulStoffregen/OctoWS2811/blob/master/OctoWS2811_imxrt.cpp), [input_i2s.cpp](https://github.com/PaulStoffregen/Audio/blob/master/input_i2s.cpp), [DMAChannel.cpp](https://github.com/PaulStoffregen/cores/blob/master/teensy4/DMAChannel.cpp), [core_pins.h](https://github.com/PaulStoffregen/cores/blob/master/teensy4/core_pins.h), [PJRC timer list](https://www.pjrc.com/store/teensy41.html), [PJRC OctoWS2811 page](https://www.pjrc.com/teensy/td_libs_OctoWS2811.html). The Teensy4_PinList example that PJRC names is the one to study.

## 2. I2S1 as the library configures it

| Signal | Pin | Direction | Rate |
| --- | --- | --- | --- |
| MCLK | 23 | Teensy out | 256 fs = 11.2896 MHz |
| BCLK | 21 | Teensy out | 64 fs = 2.8224 MHz |
| LRCLK | 20 | Teensy out | fs = 44.1 kHz |
| RX data | 8 | Teensy in | 64 bits per frame |

- Teensy is master. The format is standard I2S: MSB first, two 32-bit slots, data delayed one BCLK after the LRCLK edge, data sampled on the rising BCLK edge. LRCLK low is left.
- The DMA reads only the top 16 bits of each slot. A 24-bit ADC works, but its bottom 8 bits are discarded.
- ADC setting: **slave, I2S, 256 fs**. The PCM1861 datasheet lists MD1:MD0 = 00 as slave with 256/384/512 fs autodetect, and MD4 low as I2S.
- Fit a 22 to 33 ohm series resistor at the source of each clock (at the Teensy) and of the data line (at the ADC). The value is an ESTIMATE.

Sources: `AudioOutputI2S::config_i2s` in [output_i2s.cpp](https://github.com/PaulStoffregen/Audio/blob/master/output_i2s.cpp), [RT1060 manual, PJRC annotated](https://www.pjrc.com/teensy/IMXRT1060RM_rev3_annotations.pdf), [PCM1861 datasheet](https://www.ti.com/lit/ds/symlink/pcm1861.pdf).

## 3. Pin map

> Superseded: the routed board reverses the pin order inside each bay, and the encoder was dropped. Use the map in `../DESIGN.md`.

Seen from above, component side up, USB toward the back edge. Bays run back to front on each edge: 1, 2, 3, 4 on the left and 5, 6, 7, 8 on the right.

`B3.2` means bay 3, column 2 of that bay. Position 1 is at the USB end.

| Pos | Left pin | Use | Right pin | Use |
| --- | --- | --- | --- | --- |
| 1 | GND | GND | VIN | 5 V after Schottky |
| 2 | 0 | Encoder A | GND | GND |
| 3 | 1 | Encoder B | 3.3V | Output, 250 mA max |
| 4 | 2 | Encoder switch | 23 | I2S MCLK |
| 5 | 3 | B1.1 | 22 | Buffer enable, active low |
| 6 | 4 | B1.2 | 21 | I2S BCLK |
| 7 | 5 | B1.3 | 20 | I2S LRCLK |
| 8 | 6 | B1.4 | 19 | I2C SCL |
| 9 | 7 | B2.1 | 18 | I2C SDA |
| 10 | 8 | I2S data in | 17 | B5.4 |
| 11 | 9 | B2.2 | 16 | B5.3 |
| 12 | 10 | B2.3 | 15 | B5.2 |
| 13 | 11 | B2.4 | 14 | B5.1 |
| 14 | 12 | B3.1 | 13 | B6.4 (also the on-board LED) |
| 15 | 3.3V | Output | GND | GND |
| 16 | 24 | B3.2 | 41 | B6.3 |
| 17 | 25 | B3.3 | 40 | B6.2 |
| 18 | 26 | B3.4 | 39 | B6.1 |
| 19 | 27 | B4.1 | 38 | B7.4 |
| 20 | 28 | B4.2 | 37 | B7.3 |
| 21 | 29 | B4.3 | 36 | B7.2 |
| 22 | 30 | B4.4 | 35 | B7.1 |
| 23 | 31 | **B8.1** | 34 | B8.4 |
| 24 | 32 | **B8.2** | 33 | B8.3 |

The same map by display column:

| Columns | Bay | Pins, in column order |
| --- | --- | --- |
| 1 to 4 | 1 | 3, 4, 5, 6 |
| 5 to 8 | 2 | 7, 9, 10, 11 |
| 9 to 12 | 3 | 12, 24, 25, 26 |
| 13 to 16 | 4 | 27, 28, 29, 30 |
| 17 to 20 | 5 | 14, 15, 16, 17 |
| 21 to 24 | 6 | 39, 40, 41, 13 |
| 25 to 28 | 7 | 35, 36, 37, 38 |
| 29 to 32 | 8 | 31, 32, 33, 34 |

Count: 32 LED + 4 I2S + 1 enable + 3 encoder + 2 I2C = 42. A script checked that pins 0 to 41 each appear once and that no two share a GPIO bit.

### Why the sides look like this

The left side has 22 I/O pins and the right has 20. I2S clocks and I2C take 5 on the right, and I2S data takes 1 on the left. That leaves 21 left and 15 right, so 16/16 is impossible without crossing. Pin 22 sits between the I2S clocks, so it gets the enable line, which hardly ever switches. The two missing right-side outputs come from pins 32 and 31. They are the last two on the left, so they wrap around the front end of the Teensy, 32 inside 31, and still need no crossing.

The one planned crossing is I2S data: pin 8 is on the left and the ADC will be on the right. Take it under the Teensy on the back layer over solid ground.

### Connector order: check before layout

Columns are in reverse order on the right because an RJ45 on the right edge is rotated 180 degrees from one on the left. The map assumes **pin 1 is nearest the back on the left edge and nearest the front on the right edge**. KiCad's `RJ45_Amphenol_54602-x08_Horizontal` and `RJ45_Ninigi_GE` appear to do this. `RJ45_Amphenol_RJHSE5380` appears to be mirrored. If a mirrored jack is chosen, reverse the four pins inside every bay (B1 becomes 6, 5, 4, 3, and so on). Opening directions were inferred from footprint outlines, so check the jack drawing.

### Buffers: 74AHCT541

Both parts are octal, have the same data pin positions, and accept a 2.0 V high level, so 3.3 V drives them properly. The 541 is better because it only goes one way. A 245 with its direction pin wrong would drive 5 V into the Teensy.

| Buffer | Bays | Rotation | A1 to A8 (Teensy pins) |
| --- | --- | --- | --- |
| U_L1 | 1, 2 | 180 degrees | 11, 10, 9, 7, 6, 5, 4, 3 |
| U_L2 | 3, 4 | 180 degrees | 30, 29, 28, 27, 26, 25, 24, 12 |
| U_R1 | 5, 6 | 0 degrees | 17, 16, 15, 14, 13, 41, 40, 39 |
| U_R2 | 7, 8 | 0 degrees | 38, 37, 36, 35, 34, 33, 32, 31 |

- Rotation 0 means inputs on the left with IC pin 1 toward the back. Each Y output goes to the same column as its A input.
- Pin 22 drives both enable pins on all four chips. Fit 10k from that net to 3.3 V. Use the ADC's 3.3 V regulator, so the buffers stay off even with the Teensy unplugged.
- Bay board pulldowns then hold the LED data low while the buffers are off.
- Stock seen in the JLCPCB snapshot of 2026-12-21: Nexperia 74AHCT541PW,118, TSSOP-20, LCSC C84548, 7,658 pieces. TSSOP has 0.65 mm pitch, which is hand-solderable with care. No SOIC version appeared in that search.

Sources: [SN74AHCT541](https://www.ti.com/lit/ds/symlink/sn74ahct541.pdf), [SN74AHCT245](https://www.ti.com/lit/ds/symlink/sn74ahct245.pdf).

### Boot and on-board conflicts

- Pins 6, 9, 32, 40 and 41 are boot configuration pads on the bare chip. PJRC's annotated manual states that `BT_FUSE_SEL = 1` is programmed on every Teensy, so they are ignored at boot.
- Pin 13 also drives the on-board LED through 470 ohm. That is a light load. The LED will flicker with the data. If the bootloader blinks it, the disabled buffers keep that off the strip.
- No edge pin is shared with the SD card, Ethernet, USB host or memory chips. These use other pads.
- Every output pad here resets to GPIO mode, which matters because OctoWS2811 does not set the pin mux itself.
- Pull-ups for the encoder and I2C must go to 3.3 V.

## 4. Teensy 4.1 footprint

Origin at the board centre, USB up, x right, y **down** (KiCad convention), in mm.

| Feature | Value |
| --- | --- |
| Outline | 17.78 x 60.96 (x +/-8.89, y +/-30.48), 1.57 thick. PJRC marks the width +/-0.6 |
| Header rows | x = -7.62 and +7.62, 15.24 apart |
| Header holes | y = -29.21 + 2.54 x (position - 1), so -29.21 to +29.21 |
| USB shell | Overhangs the board by 0.7, to y = -31.18. About 3.07 tall |
| VUSB pad | (+5.08, -26.67) |
| USB D-, D+ pads (underside) | (+1.27, -28.70), (-1.27, -28.70) |
| USB host pads | x = -4.57, y = -22.86 to -12.70 in 2.54 steps: 5V, D-, D+, GND, GND |
| Ethernet pads | 2 x 3 grid, 2.0 pitch, centred at (+3.17, -15.24) |
| Inner row | y = +16.51. x = -5.08 VBAT, -2.54 3.3V, 0 GND, +2.54 Program, +5.08 On/Off |
| Program button | (0, +12.45) |

**VUSB-VIN cut.** It is on the underside at the USB end, a pair of joined pads between the VIN hole and the USB connector, beside the VUSB pad (roughly x = +5, y = -29, read from PJRC's photo, position UNVERIFIED). Cut it **before** plugging the Teensy into its sockets, then check with a meter that VIN and VUSB are open.

**Consequence:** after the cut, USB alone does not power the Teensy. The 5 V supply must be on to upload code.

**Library parts.** KiCad 10.0.9 has no Teensy symbol or footprint. [XenGi/teensy.pretty](https://github.com/XenGi/teensy.pretty) and [XenGi/teensy_library](https://github.com/XenGi/teensy_library) are MIT licensed. Their 48 edge holes and edge pin names match PJRC. The two USB data pads are about 0.2 mm off, and the footprint adds inner through-holes we do not need, which block routing under the Teensy.

**Recommendation:** use the XenGi symbol (keep the MIT notice) and draw a simple footprint: two 1x24 female sockets, 2.54 pitch, 15.24 apart, plus the outline. Number pads 1 to 24 down the left and 25 to 48 up the right, which matches the symbol. Leave the unused inner symbol pins unconnected or remove them.

Sources: [dimension drawing](https://www.pjrc.com/teensy/dimensions_teensy41.png), [card front](https://www.pjrc.com/teensy/card11a_rev4_web.pdf), [card back](https://www.pjrc.com/teensy/card11b_rev4_web.pdf), [schematic](https://www.pjrc.com/teensy/schematic41.png).

## 5. Timing budget

### The low-frequency problem

An FFT splits the spectrum into **equally** spaced bins, fs / N apart. Music bands are spaced by **ratio**. With 32 bands from 20 Hz to 20 kHz, each band is 1.24 times higher than the last. The lowest band is 20 to 24.8 Hz, only 4.8 Hz wide, while the highest is almost 4 kHz wide. A 1024-point FFT has bins 43 Hz apart, so several bass bands have no bin at all. Those columns stay dark or copy a neighbour.

To separate two close notes you must listen for longer. Bin spacing is 1 / (window length), so better bass detail always costs response time. A faster processor does not change this.

| FFT size | Bin spacing | Window | Empty bands, 20 Hz to 20 kHz | Empty bands, 40 Hz to 16 kHz | Bands at least 1 bin wide above |
| --- | --- | --- | --- | --- | --- |
| 1024 | 43.07 Hz | 23 ms | 7 | 4 | 215 Hz |
| 2048 | 21.53 Hz | 46 ms | 3 | 2 | about 90 to 125 Hz |
| 4096 | 10.77 Hz | 93 ms | 1 | 0 | about 50 to 60 Hz |
| 8192 | 5.38 Hz | 186 ms | 0 | 0 | 25 to 40 Hz |

A Hann window also spreads a pure tone over about 3 to 4 bins, so neighbouring bass bands stay partly blurred even when none is empty.

**Starting point to try:** 4096 points, 40 Hz to 16 kHz, a new FFT every 512 samples (86 per second). Overlap keeps updates frequent, although bass still reacts over the 93 ms window. A later improvement is a long FFT for bass and a short one for treble.

The stock Audio library provides only 256 and 1024 point FFT objects. A 4096-point FFT means collecting samples (for example with `AudioRecordQueue`) and calling CMSIS-DSP.

### Compute time

| Item | Time | Source |
| --- | --- | --- |
| 1024 real, windowed, power | 54 us | [OpenAudio header](https://github.com/chipaudette/OpenAudio_ArduinoLibrary/blob/master/analyze_fft1024_F32.h), author's Teensy 4.0 figure |
| 4096 complex, windowed, power | 530 us worst update | [OpenAudio header](https://github.com/chipaudette/OpenAudio_ArduinoLibrary/blob/master/analyze_fft4096_iqem_F32.h), Teensy 4.0 |
| 4096 real | Under about 530 us | ESTIMATE. A real FFT needs roughly half the work |
| 86 FFTs per second at 530 us | About 5% of the CPU | Calculated |

Teensy 4.0 and 4.1 both run at 600 MHz. No PJRC benchmark was found, so time it on the real board.

### LED frame

- Data: 20 LEDs x 24 bits x 1.25 us = **600 us**. All 32 columns are sent at once.
- The library waits 900 us from the start of one frame before starting the next (600 us data plus 300 us reset). The ceiling is about 1,100 frames per second, far above the 86 needed.
- `show()` also spends CPU time building the bit patterns, about 0.1 ms (ESTIMATE).

### RAM

| Item | Size |
| --- | --- |
| OctoWS2811 transmit buffer | 10 KB |
| Two LED frame buffers | 3.75 KB |
| 4096 float samples, window and FFT work buffers | 48 to 64 KB |
| Audio blocks | About 0.26 KB each |
| **Total** | **Under 100 KB of 1,024 KB** |

## 6. The interfaces in plain language

**USB audio (PC to FiiO).** The PC sends numbers, not a waveform. The DAC turns them into voltage. Nothing on our board touches this link. [USB audio overview](https://en.wikipedia.org/wiki/USB#Audio_streaming)

**RCA line level (FiiO to Denon, Denon rec out to our board).** A small voltage, about 1 to 3 V, carrying almost no current. The centre pin is signal and the shell is ground. The receiving input should have a high resistance so it does not load the source. A record output normally comes before the volume control, so the display should not change with volume. UNVERIFIED for the UDRA-M7. [Line level](https://en.wikipedia.org/wiki/Line_level)

**Speaker level (Denon to speakers).** The same waveform with far more voltage and current. It follows the volume knob, and some amplifiers have no grounded speaker terminal. Never connect it to this board. [Speaker level](https://en.wikipedia.org/wiki/Speaker_wire)

**I2S (ADC to Teensy).** Digital audio between chips. BCLK marks each bit, LRCLK says left or right, and the data wire carries the samples. MCLK is a faster clock that runs the converter. Keep these traces short. [I2S](https://en.wikipedia.org/wiki/I%C2%B2S), [PJRC Audio library](https://www.pjrc.com/teensy/td_libs_Audio.html)

**WS2812 one-wire data (board to strips).** There is no clock wire. Each bit is a 1.25 us pulse: short high means 0, long high means 1. Each LED keeps the first 24 bits and passes on the rest. A quiet gap makes them all update. OctoWS2811 uses 0.30 us and 0.75 us highs, inside the 0.4 and 0.8 us +/-0.15 us limits in the datasheet linked here. The exact chip on the purchased strip is UNVERIFIED. [WS2812B datasheet](https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf)

**3.3 V to 5 V level shifting.** A 5 V WS2812B wants at least 0.7 x 5 = 3.5 V to see a high. Teensy gives 3.3 V, which may work on the bench and then fail. An AHCT buffer accepts anything above 2.0 V as high and outputs a full 5 V. [PJRC signal quality notes](https://www.pjrc.com/teensy/td_libs_OctoWS2811.html)

## 7. Contract comments

1. **State the pull-up rail.** Buffer enable, encoder and I2C pull-ups go to 3.3 V. The contract does not say.
2. **Choose the 74AHCT541** for all four main board buffers.
3. **I2S pins are confirmed:** MCLK 23, BCLK 21, LRCLK 20, data 8. Remove that VERIFY.
4. **Add the bay order** (1 to 4 and 5 to 8, back to front) and the RJ45 orientation.
5. **Space at the right rear is tight.** The ADC, audio header, bay 5 jack and right-hand buffers all want it. Four 16.3 mm wide jacks need about 65 mm of the 84 mm edge, so push the right-hand jacks toward the front and leave the rear for audio.
6. **Keep the front clear.** With the USB shell flush with the back edge, about 22 mm remains in front of the Teensy. Pins 31 and 32 need part of it.
7. **Note that uploads need the 5 V supply on** once VUSB-VIN is cut. The Schottky is still useful for reverse protection. About 4.6 V at VIN is inside the 3.6 to 5.5 V range.
8. **Hum risk while programming.** A USB cable from the PC joins PC ground to Denon ground through this board and can create a ground loop. Judge the noise floor with USB unplugged.
9. **No spare pins.** Any extra button or sensor should use the I2C header.
