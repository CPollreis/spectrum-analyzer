# Teensy 4.1 background

**Looking for pins or settings?** Open [Controller](../../docs/design/CONTROLLER.md#firmware) or [LEDs](../../docs/design/LEDS.md#firmware). This file explains why they work.

| I want to know | Go to |
| --- | --- |
| Can LEDs and audio run together? Yes, from the source code | [Section 1](#1-octows2811-next-to-i2s-input) |
| How the audio clocks are set | [Section 2](#2-i2s1-as-the-library-configures-it) |
| Why these pins and buffers | [Section 3](#3-pins-and-buffers) |
| Teensy dimensions | [Section 4](#4-teensy-41-footprint) |
| FFT, LED and memory limits | [Section 5](#5-timing-budget) |
| What each connection is, in plain words | [Section 6](#6-the-interfaces-in-plain-language) |

- **UNVERIFIED** means not read in a primary source.
- **ESTIMATE** means calculated or judged, not measured.
- Library source was read on 2026-12-21.

---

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

---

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

---

## 3. Pins and buffers

The pin map is in [LEDs](../../docs/design/LEDS.md#pin-list).

### Why the sides look like this

The left side has 22 I/O pins and the right has 20. I2S clocks and I2C take 5 on the right, and I2S data takes 1 on the left. That leaves 21 left and 15 right, so 16/16 is impossible without crossing. Pin 22 sits between the I2S clocks, so it gets the enable line, which hardly ever switches. The two missing right-side outputs come from pins 32 and 31. They are the last two on the left, so they wrap around the front end of the Teensy, 32 inside 31, and still need no crossing.

The one planned crossing is I2S data: pin 8 is on the left and the ADC will be on the right. Take it under the Teensy on the back layer over solid ground.

### Buffers: 74AHCT541

Both parts are octal, have the same data pin positions, and accept a 2.0 V high level, so 3.3 V drives them properly. The 541 is better because it only goes one way. A 245 with its direction pin wrong would drive 5 V into the Teensy.

- Pin 22 drives both enable pins on all four chips. The board holds that net off with a divider from the buffers' own 5 V, see [Controller](../../docs/design/CONTROLLER.md#led-buffers).
- Bay board pulldowns then hold the LED data low while the buffers are off.

Sources: [SN74AHCT541](https://www.ti.com/lit/ds/symlink/sn74ahct541.pdf), [SN74AHCT245](https://www.ti.com/lit/ds/symlink/sn74ahct245.pdf).

### Boot and on-board conflicts

- Pins 6, 9, 32, 40 and 41 are boot configuration pads on the bare chip. PJRC's annotated manual states that `BT_FUSE_SEL = 1` is programmed on every Teensy, so they are ignored at boot.
- Pin 13 also drives the on-board LED through 470 ohm. That is a light load. The LED will flicker with the data. If the bootloader blinks it, the disabled buffers keep that off the strip.
- No edge pin is shared with the SD card, Ethernet, USB host or memory chips. These use other pads.
- Every output pad here resets to GPIO mode, which matters because OctoWS2811 does not set the pin mux itself.
- I2C pull-ups must go to 3.3 V.

---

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

Sources: [dimension drawing](https://www.pjrc.com/teensy/dimensions_teensy41.png), [card front](https://www.pjrc.com/teensy/card11a_rev4_web.pdf), [card back](https://www.pjrc.com/teensy/card11b_rev4_web.pdf), [schematic](https://www.pjrc.com/teensy/schematic41.png).

---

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

The sizes in use are in [Audio](../../docs/design/AUDIO.md#fft-settings-to-start-with).

The stock Audio library provides only 256 and 1024 point FFT objects. A 4096-point FFT means collecting samples (for example with `AudioRecordQueue`) and calling CMSIS-DSP.

### Compute time

| Item | Time | Source |
| --- | --- | --- |
| 1024 real, windowed, power | 54 us | [OpenAudio header](https://github.com/chipaudette/OpenAudio_ArduinoLibrary/blob/master/analyze_fft1024_F32.h), author's Teensy 4.0 figure |
| 4096 complex, windowed, power | 530 us worst update | [OpenAudio header](https://github.com/chipaudette/OpenAudio_ArduinoLibrary/blob/master/analyze_fft4096_iqem_F32.h), Teensy 4.0 |
| 4096 real | Under about 530 us | ESTIMATE. A real FFT needs roughly half the work |
| 172 of each size per second (530 + 54 us) | About 10% of the CPU | Calculated |

Teensy 4.0 and 4.1 both run at 600 MHz. No PJRC benchmark was found, so time it on the real board.

### LED frame

- Data: 20 LEDs x 24 bits x 1.25 us = **600 us**. All 32 columns are sent at once.
- The library waits 900 us from the start of one frame before starting the next (600 us data plus 300 us reset). The ceiling is about 1,100 frames per second, far above the 172 FFT results per second.
- `show()` also spends CPU time building the bit patterns, about 0.1 ms (ESTIMATE).

### RAM

| Item | Size |
| --- | --- |
| OctoWS2811 transmit buffer | 10 KB |
| Two LED frame buffers | 3.75 KB |
| 4096 float samples, window and FFT work buffers | 48 to 64 KB |
| Audio blocks | About 0.26 KB each |
| **Total** | **Under 100 KB of 1,024 KB** |

---

## 6. The interfaces in plain language

**USB audio (PC to FiiO).** The PC sends numbers, not a waveform. The DAC turns them into voltage. Nothing on our board touches this link. [USB audio overview](https://en.wikipedia.org/wiki/USB#Audio_streaming)

**RCA line level (FiiO to Denon, Denon rec out to our board).** A small voltage, about 1 to 3 V, carrying almost no current. The centre pin is signal and the shell is ground. The receiving input should have a high resistance so it does not load the source. A record output normally comes before the volume control, so the display should not change with volume. UNVERIFIED for the UDRA-M7. [Line level](https://en.wikipedia.org/wiki/Line_level)

**Speaker level (Denon to speakers).** The same waveform with far more voltage and current. It follows the volume knob, and some amplifiers have no grounded speaker terminal. Never connect it to this board. [Speaker level](https://en.wikipedia.org/wiki/Speaker_wire)

**I2S (ADC to Teensy).** Digital audio between chips. BCLK marks each bit, LRCLK says left or right, and the data wire carries the samples. MCLK is a faster clock that runs the converter. Keep these traces short. [I2S](https://en.wikipedia.org/wiki/I%C2%B2S), [PJRC Audio library](https://www.pjrc.com/teensy/td_libs_Audio.html)

**WS2812 one-wire data (board to strips).** There is no clock wire. Each bit is a 1.25 us pulse: short high means 0, long high means 1. Each LED keeps the first 24 bits and passes on the rest. A quiet gap makes them all update. OctoWS2811 uses 0.30 us and 0.75 us highs, inside the 0.4 and 0.8 us +/-0.15 us limits in the datasheet linked here. The exact chip on the purchased strip is UNVERIFIED. [WS2812B datasheet](https://cdn-shop.adafruit.com/datasheets/WS2812B.pdf)

**3.3 V to 5 V level shifting.** A 5 V WS2812B wants at least 0.7 x 5 = 3.5 V to see a high. Teensy gives 3.3 V, which may work on the bench and then fail. An AHCT buffer accepts anything above 2.0 V as high and outputs a full 5 V. [PJRC signal quality notes](https://www.pjrc.com/teensy/td_libs_OctoWS2811.html)
