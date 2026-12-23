# Signal interface: audio in, FFT, LEDs out

**Start here:** do Step 1 in the checklist. It needs no hardware.

This file gives the facts at each edge of your code. The FFT, banding, smoothing and colors are yours to design and are not specified here.
Matches rev B of the main board and bay board. Nothing has been bench tested yet.

## The whole path

```mermaid
flowchart LR
  RCA["Denon TAPE OUT"] -->|analog| ADC["PCM1863 ADC"]
  ADC -->|"I2S, pin 8"| A(["A: samples"])
  A --> FFT["YOUR CODE: FFT, bands, smoothing"]
  FFT --> B(["B: 32 heights"])
  B --> DRAW["YOUR CODE: draw"]
  DRAW --> C(["C: 640 pixels"])
  C -->|"32 pins, 3.3 V"| BUF["Buffers, enable pin 22"]
  BUF -->|"8 Cat5e cables"| BAY["8 bay boards"]
  BAY --> LED["32 columns x 20 LEDs"]
```

| Edge | What crosses it | Format | Who sets the format |
| --- | --- | --- | --- |
| A | Audio samples | `int16`, 128 per block, left and right separate | Hardware and Audio library |
| B | Column heights | 32 values, 0 to 20 (suggested) | You |
| C | Pixels | Index 0 to 639, RGB | Hardware and OctoWS2811 |

No FFT data travels between the boards. The main board does all the math. The cables carry only WS2812 pixel data, and the bay boards have no processor.

## Checklist

Each step has one pass test. Do not start the next step until it passes.

- [ ] **1. FFT on fake samples.** Generate a sine in code and feed it to your FFT.
  Pass: the peak lands in the bin given by the [FFT check values](#fft-check-values).
- [ ] **2. ADC is alive.** Start the I2S clocks, then read the ADC status over I2C.
  Pass: the five registers match the [ADC status table](#adc-status-registers).
- [ ] **3. Real samples (edge A).** Play a 1 kHz sine and print the largest sample per block.
  Pass: the peak is near 7,270 for each 1 Vrms at the RCA jack, on the correct channel.
- [ ] **4. Real FFT.** Feed edge A into the FFT from Step 1.
  Pass: a 1 kHz tone peaks in the same bin as it did in Step 1.
- [ ] **5. One LED column.** Bay 1 only, low brightness. Follow the [power-up order](#power-up-order) first.
  Pass: pixel 0 is the bottom LED of the leftmost column, and red looks red.
- [ ] **6. All columns (edge C).** Light one column at a time, 0 to 31.
  Pass: the lit column moves left to right with no jumps.
- [ ] **7. Current caps.** Add both [limits](#current-caps) before any full-white frame.
  Pass: a full-white request on one bay comes out at a byte sum of 46,792 or less, and on all bays at 297,840 or less.
- [ ] **8. Join them.** Drive edge B from the FFT and draw it.
  Pass: a slow sine sweep moves one peak from left to right.

---

## Edge A: samples in

### Signals

| Signal | Teensy pin | Direction | Rate | Test pad |
| --- | --- | --- | --- | --- |
| MCLK | 23 | out | 11.2896 MHz (256 fs) | TP5 |
| BCLK | 21 | out | 2.8224 MHz (64 fs) | TP6 |
| LRCLK | 20 | out | 44.1 kHz (fs) | TP7 |
| Data | 8 | in | sampled by BCLK | TP8 |
| SDA / SCL | 18 / 19 | I2C, ADC at address `0x4A` | | J11 pins 2 / 1 |

The Teensy is the clock master. The ADC needs no setup according to its datasheet: its reset defaults are single-ended input, 0 dB gain, 24-bit I2S, slave.

### What the Audio library gives you

| Property | Value |
| --- | --- |
| Source object | `AudioInputI2S`, output 0 = left, 1 = right |
| Sample type | `int16_t`, -32768 to 32767. The ADC's lowest 8 bits are dropped |
| Block | 128 samples = 2.902 ms, 344.5 blocks per second |
| Clocks start | When the `AudioInputI2S` object is constructed |
| Samples flow | Only after an `AudioConnection` exists and `AudioMemory()` has been called |

`AudioRecordQueue` is the usual way to get raw blocks into your own code. Two rules:

1. Release each block after copying it, with `freeBuffer()`. You cannot read the next one until you do.
2. Size `AudioMemory()` for your slowest loop. Each waiting block uses one unit per channel. If the pool runs out, audio is lost with no error, so watch `AudioMemoryUsageMax()`.

### Level conversion

The input network scales by 0.466, and the ADC clips at 2.1 Vrms on its pin. These are calculated values.

| Sine at the RCA jack | Peak sample | Level |
| --- | --- | --- |
| 4.51 Vrms | 32,767 | 0 dBFS, clipping |
| 2.7 Vrms (loudest expected) | about 19,640 | -4.4 dBFS |
| 1 Vrms | about 7,270 | -13.1 dBFS |
| 0.1 Vrms | about 727 | -33.1 dBFS |
| 0.01 Vrms | about 73 | -53.1 dBFS |

- Level in dBFS = 20 x log10(peak / 32768).
- 2.7 Vrms assumes the Denon passes its CD input to TAPE OUT at unity gain. That is unverified, so measure it.
- The volume knob should not change these numbers. If it does, the wrong output is connected.

### ADC status registers

Read these with the clocks running. Expected values are worked out from the datasheet register map.

| Register | Expect | Meaning |
| --- | --- | --- |
| `0x72` | `0x0F` | Running |
| `0x73` | `0x03` | Sample rate seen as 32 to 48 kHz |
| `0x74` | `0x32` | BCLK is 64 fs, MCLK is 256 fs |
| `0x75` | `0x00` | No clock halted or in error |
| `0x78` | `0x07` | All three supplies good |

---

## Your FFT: what the hardware fixes and what you choose

**Fixed**
- Sample rate: 44,100 Hz. Highest usable frequency: 22,050 Hz.
- New samples arrive in steps of 128, so a multiple of 128 is the easiest spacing between FFTs.
- Input arrives as two channels.
- Output must become 32 columns.

**Yours to choose:** FFT size, window, overlap, mono mix, band edges, dB range, smoothing. Trade-offs and a starting point are in section 5 of `notes/teensy_interfaces.md`.

### FFT check values

For N samples and a tone at f Hz:

- Bin spacing = 44100 / N
- Peak bin = f x N / 44100

To test cleanly, pick a tone that sits exactly on a bin. For N = 4096, bin 93 is 1001.29 Hz.

For a sine of peak amplitude A, exactly on a bin, with an FFT that applies **no scaling**:

| Window | Magnitude at the peak bin |
| --- | --- |
| None | A x N / 2, neighbors near zero |
| Hann | A x N / 4, the bins either side at half that |

Some FFT libraries scale their output, especially fixed-point ones. If your number is off by a power of two, check that first.

### Time budget

| Event | Time |
| --- | --- |
| One audio block | 2.902 ms |
| One LED frame on the wire | 0.6 ms |
| Shortest gap between LED frame starts | 0.9 ms |

`show()` waits if the previous frame is not finished, so calling it faster than every 0.9 ms stalls your loop.

---

## Edge B: 32 column heights

This is your own boundary, so change it if you want. A suggestion that keeps the FFT and LED halves testable alone:

- 32 values, index 0 = lowest frequency = leftmost column.
- Range 0 to 20, where 0 is dark and 20 is full height.
- The FFT half only writes it. The drawing half only reads it.

With this split you can test the LEDs with made-up heights and test the FFT with printed heights.

---

## Edge C: pixels out

### Pixel index

**index = column x 20 + row**

- Column 0 is leftmost seen from the front, column 31 is rightmost.
- Row 0 is the bottom LED, because the data wire enters at the bottom. Row 19 is the top.

| Pixel | Column | Row |
| --- | --- | --- |
| 0 | 0 | bottom |
| 19 | 0 | top |
| 20 | 1 | bottom |
| 639 | 31 | top |

### Pin list

Give OctoWS2811 these 32 pins **in this order**. Checked against the pad nets in both board files.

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

Always pass your own list. The library's default list contains pins 8, 20 and 21, which carry the audio.

### OctoWS2811 settings

| Setting | Value |
| --- | --- |
| LEDs per strip | 20 |
| Number of pins | 32 |
| Color order | `WS2811_GRB` (usual for WS2812B, confirm in Step 5) |
| Speed | `WS2811_800kHz` |
| Buffers | Two, 1,920 bytes each, 32-bit aligned |

The library's `Teensy4_PinList` example shows how to pass a pin list. Avoid `AudioInputAnalog` and the ADC library, because they use the same timer.

### Buffer enable: pin 22

Pin 22 turns all four LED buffers on. **Low = on, high = off.** A resistor holds it high until your code acts, so forgetting it leaves every LED dark.

Startup order:
1. Start OctoWS2811.
2. Set pin 22 as an output, low.
3. Send one all-black frame.

LEDs keep their last color when data stops. If the code hangs or restarts, the old picture stays until Step 3 runs again.

### Between the boards

Each Cat5e cable carries four columns. You do not configure this in code. Use it to probe.

| Bay column | RJ45 signal / return | Bay buffer in / out | Terminal |
| --- | --- | --- | --- |
| 1 | 1 / 2 | U1 pin 2 / 3 | COL 1 |
| 2 | 3 / 6 | U1 pin 5 / 6 | COL 2 |
| 3 | 5 / 4 | U1 pin 9 / 8 | COL 3 |
| 4 | 7 / 8 | U1 pin 12 / 11 | COL 4 |

For a scope ground on the bay board, clip to the TP1 loop.

The signal is 3.3 V at the Teensy, then 5 V from the main board buffer onward. It is not inverted anywhere.

### Current caps

Two limits apply to every frame. You need both, because eight bays at their own limit would add up to 30 A.

| Limit | Amps | Largest byte sum | Full white would be |
| --- | --- | --- | --- |
| Each bay (80 pixels) | **3.75 A** | 46,792 | 61,200 |
| Whole display (640 pixels) | **24 A** | 297,840 | 489,600 |

- Byte sum = all R, G and B bytes added up over those pixels.
- Estimated amps = 0.001 x pixels + 0.020 x byte sum / 255
- Bay b (counting from 0) is pixels b x 80 to b x 80 + 79.
- Over a limit, scale the brightness down before `show()`.
- The bay limit keeps the bay below its 5 A e-fuse, which can trip from about 4.5 A, and its 5 A backup fuse.

The 20 mA per color and 1 mA idle figures are estimates. Measure one column at full white and correct them.

---

## Power-up order

1. Leave the bay fuse out and the bay end of the data cable unplugged.
2. Turn on 5 V and meter the bay trunk terminal. 5V and GND must match the labels.
   The polarity LEDs back this up: green is correct, red is reversed. Trust them only with the data cable unplugged, and still use the meter.
3. Turn 5 V off, fit the fuse, plug in the data cable.
4. Turn 5 V on.

- Cut the Teensy's VUSB-VIN trace before fitting it to the board. After that, USB alone does not power it: the 5 V supply must be on to upload code.
- Line level only. Never connect speaker wire to the audio input.

## If a step fails

| Symptom | Check first |
| --- | --- |
| No samples at all | `AudioMemory()` called, `AudioConnection` present |
| Samples are all zero | ADC status registers, then TP5 to TP8 |
| Samples stop after a while | Blocks not released, or `AudioMemory()` too small |
| Every LED dark | Pin 22 low, 5 V on, bay fuse fitted |
| One bay dark, its OK LED (LED2, green) on, its PWR LED (LED1) off | E-fuse tripped, or blade fuse blown or missing. Find the short, then turn 5 V off for 10 s |
| One group of 4 columns in the wrong place | Data cable in the wrong bay jack |
| Columns swapped inside a bay | Pin list order, then COL terminal wiring |
| Red and green swapped | Color order setting |
| Flicker or wrong pixels | Data wire ground at the COL terminal |

## Sources

- Boards: `main_board/main_board.kicad_pcb`, `bay_board/bay_board.kicad_pcb`, `DESIGN.md`
- Calculations: `notes/audio_power.md`, `notes/teensy_interfaces.md`
- [PCM186x datasheet](https://www.ti.com/lit/ds/symlink/pcm1863.pdf): register map in section 13.3
- [OctoWS2811 library](https://github.com/PaulStoffregen/OctoWS2811) and its [documentation](https://www.pjrc.com/teensy/td_libs_OctoWS2811.html)
- [Teensy Audio library](https://github.com/PaulStoffregen/Audio): `input_i2s.cpp`, `record_queue.h`
- [CMSIS-DSP real FFT](https://arm-software.github.io/CMSIS-DSP/latest/group__RealFFT.html), if you want a library FFT kernel
