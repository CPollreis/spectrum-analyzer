# Audio

**Do next:** start [FFT plan, step 1](../../firmware/FFT_PLAN.md#1-blink-then-stream-audio-blocks). It needs only a Teensy.

**In short:** the Denon sends line level audio to the main board. A converter chip (ADC) turns it into numbers. The Teensy turns those into 32 column heights.

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Sockets and cable route |
| [Electrical](#electrical) | Source, input parts, converter, hum |
| [Firmware](#firmware) | Samples, levels, FFT settings |

---

## Mechanical

![Audio cables from the main board to the RCA sockets](../images/audio_route.png)

Two short shielded tails go from the main board (J10, right of the Teensy) through the floor of bay 5. They end in inline RCA sockets under the frame, reached from behind.

| Choice | Why |
| --- | --- |
| Through the floor | No connectors in the back panels |
| Sockets under bay 5 | Keeps audio away from the supply box, at least 300 mm |
| Heat shrink over the socket shells | They must not touch each other or any metal |
| One cable tie for the pair | A pull stops at the grommet, not at the board |

**Floor slot:** 41 x 14.5 mm in `bottom_3`, center x = 975, y = 91, lined by the printed `grommet_io`. Left to right from the front: USB, audio L, audio R.

---

## Electrical

### The path

1. PC to FiiO K11 R2R by USB.
2. FiiO to the Denon UDRA-M7 CD input, at 2.7 Vrms.
3. Denon **TAPE OUT** to our RCA sockets.
4. Input network to the ADC.
5. ADC to the Teensy over I2S.

| Choice | Why |
| --- | --- |
| TAPE OUT | Line level, and it should not follow the volume knob. MD OUT is an equal spare |
| Not PRE OUT | It is a mono subwoofer output |
| Not speaker wire | The voltage is far too high for this input. **Line level only** |

### Input network

![Left input circuit](../images/circuit_audio_in.png)

| Item | Value | Why |
| --- | --- | --- |
| Divider | 12k and 22k | Clips at 4.5 Vrms, so 2.7 Vrms fits with 4.4 dB to spare |
| Load on the Denon | 22.5k | At least 20k, in case the output is a passive tap |
| Zeners D4 to D7 | Not fitted, pads kept | Their leakage may distort loud signals |
| Protection left | D1 plus the 12k resistors | Enough for line level only |
| J10 pin order | L, L_SHIELD, R, R_SHIELD | Each shield has its own pin |

### The converter

![ADC circuit](../images/circuit_adc.png)

TI PCM1863DBTR, 3.3 V, I2C address 0x4A.

| Choice | Why |
| --- | --- |
| PCM1863 | The PCM1861 was out of stock. The PCM1808 needs a clean 5 V, which we do not have |
| Own 3.3 V regulator | Keeps LED and Teensy noise out of the audio |
| Teensy makes the clocks | The Audio library already works this way |

**The 3.3 V regulator:**

![3.3 V analog supply circuit](../images/circuit_main_3v3.png)

By its datasheet the chip needs no setup. Not tested yet.

### If it hums

1. Unplug the Teensy's USB cable. It can close a ground loop through the PC.
2. Last resort: a line-level audio isolation transformer in the RCA lead.

---

## Firmware

### Signals

| Signal | Teensy pin | Direction | Rate | Test pad |
| --- | --- | --- | --- | --- |
| MCLK | 23 | out | 11.2896 MHz (256 fs) | TP5 |
| BCLK | 21 | out | 2.8224 MHz (64 fs) | TP6 |
| LRCLK | 20 | out | 44.1 kHz (fs) | TP7 |
| Data | 8 | in | sampled by BCLK | TP8 |
| SDA / SCL | 18 / 19 | I2C | | J11 pins 2 / 1 |

### Reading samples

| Item | Value |
| --- | --- |
| Source object | `AudioInputI2S`, output 0 = left, 1 = right |
| Sample | `int16_t`, -32768 to 32767. The ADC's lowest 8 bits are dropped |
| Block | 128 samples = 2.902 ms, 344.5 blocks per second |
| Clocks start | When the `AudioInputI2S` object is constructed |
| Samples flow | Only after an `AudioConnection` exists and `AudioMemory()` has been called |

`AudioRecordQueue` gets raw blocks into your code. Two rules:

1. Call `freeBuffer()` after copying each block. You cannot read the next one until you do.
2. Size `AudioMemory()` for your slowest loop. Each waiting block uses one unit per channel. If it runs out, audio is lost with no error, so watch `AudioMemoryUsageMax()`.

### Expected levels

| Sine at the RCA | Peak sample | Level |
| --- | --- | --- |
| 4.51 Vrms | 32,767 | 0 dBFS, clipping |
| 2.7 Vrms (loudest expected) | about 19,640 | -4.4 dBFS |
| 1 Vrms | about 7,270 | -13.1 dBFS |
| 0.1 Vrms | about 727 | -33.1 dBFS |
| 0.01 Vrms | about 73 | -53.1 dBFS |

- Level in dBFS = 20 x log10(peak / 32768).
- 2.7 Vrms assumes the Denon passes its CD input at unity gain. Measure it.
- If the volume knob changes these numbers, the wrong output is connected.

### ADC status registers

Read these over I2C with the clocks running. Values come from the datasheet.

| Register | Expect | Meaning |
| --- | --- | --- |
| `0x72` | `0x0F` | Running |
| `0x73` | `0x03` | Sample rate seen as 32 to 48 kHz |
| `0x74` | `0x32` | BCLK is 64 fs, MCLK is 256 fs |
| `0x75` | `0x00` | No clock halted or in error |
| `0x78` | `0x07` | All three supplies good |

### FFT settings to start with

| Setting | Value | Why |
| --- | --- | --- |
| FFT sizes | 4096 for bands 1 to 12, 1024 for bands 13 to 32 | Detail in the bass, speed everywhere else |
| Crossover | 378.3 Hz | Every 1024 band gets at least 2 bins |
| New result | Every 256 samples (5.8 ms, 172 per second) | Fast updates, in whole audio blocks |
| Window | Hann | Good general choice for music |
| Bands | 32, spaced by ratio, 40 Hz to 16 kHz | Matches how pitch is heard |

**Why two sizes:** fine bass detail needs a long window, and a long window reacts slowly. This is a limit of the math, not the Teensy.

| FFT size | Window | Within 20 dB of its final level | Within 6 dB |
| --- | --- | --- | --- |
| 4096 | 93 ms | 24 ms | 46 ms |
| 2048 | 46 ms | 12 ms | 23 ms |
| 1024 | 23 ms | 6 ms | 12 ms |

Waiting for the next result (up to 5.8 ms), audio buffering and the LED update come on top.

### FFT check values

- Bin spacing = 44100 / N
- Peak bin = f x N / 44100. For N = 4096, bin 93 is 1001.29 Hz.

For a sine of amplitude A exactly on a bin, with no scaling in the FFT:

| Window | Magnitude at the peak bin |
| --- | --- |
| None | A x N / 2, neighbors near zero |
| Hann | A x N / 4, the bins on either side at half that |

Off by a power of two? Check whether the library scales its output.

### Handing over to the LEDs

A suggestion that lets you test each half alone:

- Use 32 values, index 0 = lowest frequency = leftmost column.
- Range 0 (dark) to 20 (full height).
- The FFT half only writes them. The drawing half only reads them.

---

**Next topic:** [Controller](CONTROLLER.md)
