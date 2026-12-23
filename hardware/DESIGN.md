# Electronics overview

**Do next:** pick the topic you need below. Each one has its electrical choices and the reasons.

| Topic | Covers |
| --- | --- |
| [LEDs](../docs/design/LEDS.md#electrical) | Bay boards, current, column plugs |
| [Power](../docs/design/POWER.md#electrical) | Supply, fuses, wire, trunk plugs, mains |
| [Audio](../docs/design/AUDIO.md#electrical) | Input network, ADC |
| [Controller](../docs/design/CONTROLLER.md#electrical) | Main board power, buffers, data cable pinout, headers |
| [Frame](../docs/design/FRAME.md#electrical) | Where the boards sit, size and height limits |

The topic files win where a note in `notes/` disagrees. The KiCad schematics name this file as their contract, so keep it here.

## The whole system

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

## Rules for changing a board

| Rule | Value |
| --- | --- |
| Layers | Main board 4 (signal, GND, power, signal). Bay board 2 |
| JLCPCB process | Standard, 1 oz copper |
| Tracks and gaps | At least 0.15 mm |
| Vias | At least 0.3 mm drill |
| Parts | In stock at LCSC, 0603 or larger, no leadless packages |

**Exception:** the e-fuses (main board U8, bay board U2) are 2 x 2 mm leadless parts. JLCPCB places them, and an iron cannot rework them.

---

**Next:** [order and test the boards](README.md).
