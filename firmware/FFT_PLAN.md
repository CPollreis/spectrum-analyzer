# FFT plan

**Do next:** [step 1](#1-blink-then-stream-audio-blocks). You need only a Teensy and a USB cable.

**Goal:** turn audio into 32 numbers, one per column, 0 to 20 lit rows, about 172 times per second. You write the code. This file gives the order and the tests.

| Steps | What you get |
| --- | --- |
| 1 to 3 | Audio blocks collected in a history buffer |
| 4 to 6 | A working spectrum from one FFT size |
| 7 | Faster treble from a second FFT size |
| 8 to 9 | Timing proven, then real audio |

```
ADC --I2S--> 128-sample blocks --> 4096-sample history --> window --> 2 FFTs --> power --> 32 bands --> dB --> smoothing --> 0..20
             (Audio library)       (step 3)                (step 4)   (steps 4, 7)      (step 5)     (step 6)
```

**Settings and the reasons for them:** [Audio, FFT settings](../docs/design/AUDIO.md#fft-settings-to-start-with).

**Numbering:** bands here are 1 to 32, but your arrays start at 0. Band n goes to `heights[n - 1]`. Band 1 (lowest) is the leftmost column.

**Why not the library's `AudioAnalyzeFFT1024`?** Its bins are 43 Hz apart, so 4 of the 32 bands would have no bin.

**Make the FFT size a parameter** in your window, FFT and band code. Then step 7 is short.

---

## Steps

### 1. Blink, then stream audio blocks
1. Install Teensyduino and run Blink on the Teensy.
2. In the Audio System Design Tool, build: sine source to `AudioRecordQueue`. Also place an `AudioInputI2S`.
3. In `loop()`, read blocks from the queue and print how many arrive per second.

- The Teensy alone is enough. No ADC or PCB is needed. It runs from USB only while its VUSB-VIN trace is uncut.
- **Trap:** a sine source and a queue do nothing by themselves. An input or output object has to drive the library's updates. `AudioInputI2S` does this even with no ADC connected.

**Check:** about 344 blocks per second (44100 / 128).

---

### 2. Write the maths as plain C++ files
Keep the window, band edges, band sums and dB conversion in files that do not include `Arduino.h`. You can then test them on your Mac with `clang++` and fake data.

**Check:** a small test program compiles and runs on the Mac.

---

### 3. Build the 4096-sample history
1. Convert each sample to float by dividing by 32768.
2. Keep the newest 4096 samples in a ring buffer.
3. After every 2 new blocks, copy them oldest to newest into a separate work buffer.

- Give each block back with `freeBuffer()` as soon as you have copied it.
- Make the big arrays global or static, not local, so they do not overflow the stack.

**Check:** feed a counter (0, 1, 2, ...) instead of audio. The work buffer must be in order, with no gap where the ring wraps.

---

### 4. Window and FFT
1. Precompute the Hann table once: `w[n] = 0.5 * (1 - cos(2 * pi * n / N))`.
2. Call `arm_rfft_fast_init_f32` once and check that it returns `ARM_MATH_SUCCESS`.
3. Each hop: multiply by the window, then call `arm_rfft_fast_f32` with the last argument 0 (forward).
4. Power of bin k is `re*re + im*im`.

- **Trap:** the FFT overwrites its input. Never pass it the ring buffer.
- **Trap:** `out[0]` is DC and `out[1]` is Nyquist. They are not a pair. Bin k (from 1 to N/2 - 1) is `out[2k]` and `out[2k+1]`.
- **Trap:** 4096 is the largest size this function supports. 8192 returns an error.

**Check:** a sine at 1001.3 Hz with amplitude A peaks at bin 93 with magnitude `A * 1024` (that is A x N / 4). Bins 92 and 94 are half of that. Everything far away is tiny.

Multiply each power by `(4 / N)^2`. A sine of amplitude A then peaks at A squared for every FFT size, which step 7 depends on.

---

### 5. Group bins into 32 bands
1. Band edges: `edge[i] = 40 * 400^(i/32)` for i = 0 to 32.
2. Bin k belongs to the band that contains `k * 44100 / N` Hz.
3. Precompute the first and last bin of each band at startup.
4. Combine the bins in each band (see [choices](#choices-to-make)).

| Band | Range in Hz | Bins at N = 4096 |
| --- | --- | --- |
| 1 | 40.0 to 48.2 | 4 |
| 4 | 70.1 to 84.6 | 7 |
| 5 | 84.6 to 102.0 | 8 to 9 |
| 18 | 964.7 to 1163.4 | 90 to 108 |
| 32 | 13268 to 16000 | 1233 to 1486 |

Bands 1 to 4 have one bin each. A Hann window spreads a tone over 3 to 4 bins, so a bass note will light its neighbours too. That is expected.

**Check:** your table matches this one, no band is empty, and the 1001.3 Hz sine peaks in band 18.

---

### 6. Turn power into bar height
1. Convert to dB: `10 * log10(power + tiny)`. The tiny value prevents log of zero.
2. Pick a floor and a ceiling in dB, map that range to 0 to 20, and clamp.
3. Smooth: rise instantly, fall slowly. Any smoothing on the rise adds delay. Base the fall on elapsed time, not on frame count.

Start with a 60 dB range and tune by eye later.

**Check:** halving the sine amplitude lowers the band by 6.0 dB, which is 2 rows of 20 at a 60 dB range.

---

### 7. Add the 1024 FFT for bands 13 to 32
1. Give each band three stored values: which FFT it uses, its first bin and its last bin.
2. Make a second Hann table and a second FFT instance for N = 1024.
3. Each hop, run the 1024 FFT on the **newest** 1024 samples of the same history.
4. Fill bands 1 to 12 from the 4096 result and bands 13 to 32 from the 1024 result.

- **Trap:** use the newest samples, not the middle of the 4096 block. The middle would add 35 ms of delay and cancel the benefit.
- **Trap:** window the 1024 samples with their own table, starting from unwindowed samples.

| Band | Range in Hz | Bins at N = 1024 |
| --- | --- | --- |
| 13 | 378.3 to 456.2 | 9 to 10 |
| 14 | 456.2 to 550.1 | 11 to 12 |
| 18 | 964.7 to 1163.4 | 23 to 27 |
| 32 | 13268 to 16000 | 309 to 371 |

**Check:** a steady 1064 Hz sine gives the same band 18 level from both sizes, within 0.5 dB. A mismatch of 12 dB means the `(4 / N)^2` scaling is missing.

**Optional, after everything works:** add a 2048 FFT for bands 8 to 12 (148 to 378 Hz). They get 2 to 3 bins each and react twice as fast. With the table from item 1, this is one more size and new entries for 5 bands.

---

### 8. Measure on the Teensy
1. Time one full hop with `micros()`.
2. Print `AudioMemoryUsageMax()` and size `AudioMemory()` above it.
3. Print the largest `queue.available()` seen.

**Check:** one hop takes well under 5,800 us (the hardware notes suggest roughly 600 us for both FFTs, about 10% of the time available), and the queue does not grow over 10 minutes.

---

### 9. Switch to the real ADC

**Before fitting the Teensy to the main board:** cut its VUSB-VIN trace, and check with a meter that VIN and VUSB are no longer connected. Do not cut it earlier. After the cut, the 5 V supply must be on to run or upload code.

1. Replace the sine with `AudioInputI2S`, both channels mixed at 0.5 gain each.
2. With silence playing, print the noise floor of each band. Set the dB floor just above it.
3. Play a 1 kHz test tone, then a slow sweep from 40 Hz to 16 kHz.

- If all samples are zero, first read the ADC status over I2C (address `0x4A`, SDA 18, SCL 19) with the I2S clocks running. Then check the clocks on pins 23, 21 and 20, and the data on pin 8.

Expected values are in [ADC status registers](../docs/design/AUDIO.md#adc-status-registers).

- Judge hum with the USB cable unplugged. It can create a ground loop through the PC.

**Check:** the peak moves smoothly from column 1 to column 32 during the sweep, with no jump in height between columns 12 and 13.

## Choices to make

Start with A for both.

| Choice | A | B | C |
| --- | --- | --- | --- |
| Combining bins | Sum of power: true band energy | Loudest bin: single tones stand out | Average power: treble looks lower |
| Channels | L + R mixed: least work, but out-of-phase sound cancels | Left only: simplest | L and R analysed separately, powers added: nothing cancels, twice the work |

## Reading, in the order you need it

| Before step | Read | For |
| --- | --- | --- |
| 1 | [Teensyduino download](https://www.pjrc.com/teensy/td_download.html), [Audio System Design Tool](https://www.pjrc.com/teensy/gui/) | Setup, and documentation for every audio object |
| 3 | [record_queue.cpp](https://github.com/PaulStoffregen/Audio/blob/master/record_queue.cpp) | Short source. Shows that new blocks are dropped when the queue is full |
| 4 | [3Blue1Brown on the Fourier transform](https://www.3blue1brown.com/lessons/fourier-transforms) | Intuition |
| 4 | [DSP Guide ch. 9](https://www.dspguide.com/ch9/1.htm), [ch. 12](https://www.dspguide.com/ch12/2.htm) | Spectral analysis and windows, then how the FFT works |
| 4 | [CMSIS-DSP real FFT](https://arm-software.github.io/CMSIS-DSP/main/group__RealFFT.html) | The function you call, and its output packing |

Extra, only if you need it:
- [Forum thread: AudioRecordQueue with arm_rfft_fast_f32](https://forum.pjrc.com/threads/68472-Triangular-windowing?p=291390). It contains code, so try step 4 yourself first.
- [analyze_fft1024.cpp](https://github.com/PaulStoffregen/Audio/blob/master/analyze_fft1024.cpp), the library's own overlap method (50%).
- [Heinzel et al., window functions](https://holometer.fnal.gov/GH_FFT.pdf), a deep reference on window scaling.

If you want to write the FFT itself to learn it, do that on the Mac in step 2 from DSP Guide ch. 12. Compare it against a slow direct DFT, then use CMSIS on the Teensy.

---

**After step 9:** go to [Bring-up, LED steps](BRINGUP.md#led-steps).
