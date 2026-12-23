# Bring-up: get the code running on real hardware

**Do next:** step 1. It needs no hardware.

Each step has one pass test. Do not start the next step until it passes. Nothing has been bench tested yet.

## Your code in the middle

```mermaid
flowchart LR
  RCA["Denon TAPE OUT"] -->|analog| ADC["ADC"]
  ADC -->|"samples"| FFT["YOUR CODE: FFT, bands, smoothing"]
  FFT -->|"32 heights"| DRAW["YOUR CODE: draw"]
  DRAW -->|"640 pixels"| BAY["8 bay boards"]
  BAY --> LED["32 columns x 20 LEDs"]
```

The main board does all the math. The bay boards have no processor.

## Audio steps

- [ ] **1. FFT on fake samples.** Generate a sine in code and feed it to your FFT.
  Pass: the peak lands in the bin given by the [check values](../docs/design/AUDIO.md#fft-check-values).
- [ ] **2. ADC is alive.** Start the I2S clocks, then read the ADC over I2C.
  Pass: five registers match the [status table](../docs/design/AUDIO.md#adc-status-registers).
- [ ] **3. Real samples.** Play a 1 kHz sine and print the largest sample per block.
  Pass: the peak is near 7,270 for each 1 Vrms at the RCA, on the correct channel.
- [ ] **4. Real FFT.** Feed the real samples into the FFT from step 1.
  Pass: a 1 kHz tone peaks in the same bin as in step 1.

The FFT itself is built step by step in the [FFT plan](FFT_PLAN.md).

## LED steps

- [ ] **5. One column.** Bay 1 only, low brightness. Follow the [power-up order](#power-up-order) first.
  Pass: pixel 0 is the bottom LED of the leftmost column, and red looks red.
- [ ] **6. All columns.** Light one column at a time, 0 to 31.
  Pass: the lit column moves left to right with no jumps.
- [ ] **7. Current caps.** Add both [caps](../docs/design/LEDS.md#current-caps) before any full-white frame.
  Pass: a full-white request comes out at a byte sum of 46,792 or less on one bay, and 297,840 or less on all bays.
- [ ] **8. Join them.** Draw the FFT result.
  Pass: a slow sine sweep moves one peak from left to right.

## Power-up order

Do this for each bay, the first time.

![Meter probes on the GND and 5V screws](../docs/images/board_bay_meter.png)

1. Take the bay fuse out and unplug the bay end of the data cable.
2. Turn on 5 V and meter the bay trunk terminal. 5V and GND must match the labels.
3. Turn 5 V off. Fit the fuse and plug in the data cable.
4. Turn 5 V on.

- The [polarity lights](../docs/design/LEDS.md#read-the-bay-board-lights) back up the meter. They do not replace it.
- [Cut the VUSB-VIN trace](../docs/design/CONTROLLER.md#cut-the-vusb-vin-trace) before the Teensy goes on the board.
- Line level only. Never connect speaker wire to the audio input.

## If a step fails

**Audio**

| Symptom | Check first |
| --- | --- |
| No samples at all | `AudioMemory()` called, `AudioConnection` present |
| Samples are all zero | ADC status registers, then test pads TP5 to TP8 |
| Samples stop after a while | Blocks not released, or `AudioMemory()` too small |

**LEDs are dark**

| Symptom | Check first |
| --- | --- |
| Every LED dark | Pin 22 low, 5 V on, bay fuse fitted |
| One bay dark, LED2 on, LED1 off | E-fuse tripped, or blade fuse blown or missing. Find the short, then turn 5 V off for 10 s |

**LEDs are wrong**

| Symptom | Check first |
| --- | --- |
| A group of 4 columns in the wrong place | Data cable in the wrong bay jack |
| Columns swapped inside a bay | Pin list order, then COL terminal wiring |
| Red and green swapped | Color order setting |
| Flicker or wrong pixels | Data wire ground at the COL terminal |

**Using a scope on a bay board?** Clip the ground to the TP1 loop.

## Sources

- [PCM186x datasheet](https://www.ti.com/lit/ds/symlink/pcm1863.pdf): register map in section 13.3
- [OctoWS2811 library](https://github.com/PaulStoffregen/OctoWS2811) and its [documentation](https://www.pjrc.com/teensy/td_libs_OctoWS2811.html)
- [Teensy Audio library](https://github.com/PaulStoffregen/Audio): `input_i2s.cpp`, `record_queue.h`
- [CMSIS-DSP real FFT](https://arm-software.github.io/CMSIS-DSP/latest/group__RealFFT.html)
