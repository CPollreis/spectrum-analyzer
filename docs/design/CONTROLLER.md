# Controller (main board and Teensy)

**Do next:** before the Teensy goes on the main board, cut its [VUSB-VIN trace](#cut-the-vusb-vin-trace). Leave it uncut while you write code from USB power.

**In short:** a Teensy 4.1 sits in sockets on the main board in bay 5. It reads audio, does the math and sends data to 8 bay boards over 8 network cables.

![Main board with its parts labelled](../images/board_main.png)

| Jump to | Answers |
| --- | --- |
| [Mechanical](#mechanical) | Mounting, data cable and USB routes |
| [Electrical](#electrical) | Board power, buffers, headers, cable pinout |
| [Firmware](#firmware) | Pins, timing, uploading |

---

## Mechanical

### Mounting

![Main board on its tray in bay 5, seen from behind](../images/controller_bay5.png)

The main board (128 x 84 mm) sits on a printed tray in bay 5, on 5 mm standoffs. The tray center is 32 mm behind the acrylic front.

| Choice | Why |
| --- | --- |
| Bay 5 | Near the middle, so cables reach both sides |
| Tray moved forward | Leaves 30 mm behind the board for plugs |
| Teensy in sockets | It can be swapped without desoldering |
| USB, audio and 5 V on the rear edge | They face the open back |
| Network jacks on the short edges | Bays 1 to 4 on the left, 5 to 8 on the right |

### Data cables

![Data cable routes](../images/controller_data.png)

8 Cat5e patch cables, 1.5 m at most. Jack J1 goes to bay board 1, J2 to 2, and so on.

1. Through the rib openings, below the trunks.
2. Over the bay boards, between the column terminals and the fuse. In bay 4 they pass in front of the 5 V wires.
3. Back beside the capacitor, looping into the jack from behind.

| Bay | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Length, mm, plugs included, no slack | 1011 | 789 | 534 | 362 | 263 | 352 | 526 | 790 |

**Tight spot:** only 11 mm is left behind a 34 mm long plug, so a 5.5 mm cable bends at about 7 mm radius. Try one real cable before buying 8. A shorter plug or a 3.8 mm slim cable gives more room.

### USB

1. A short tail goes from the Teensy through the [bay 5 floor slot](AUDIO.md#mechanical).
2. It joins an extension behind riser block 3.
3. The extension runs along the shelf, behind the supply box, to a socket clipped to the back of block 1. The socket faces the left end.

- The run is about 1.1 m, so buy a 1.5 m extension.
- **Tight spot:** only 13 mm is free between the plug and the back cover, and the cable must turn sideways. Check the real cable, or use a side-angled plug.

---

## Electrical

### Cut the VUSB-VIN trace

1. Find the joined pads on the underside, at the USB end, beside the VUSB pad.
2. Cut between them.
3. Meter VIN to VUSB. They must be open.

**Why:** otherwise 5 V from the board can reach the PC. After the cut, the 5 V supply must be on to run or upload code.

### Power path

![Main board power circuit](../images/circuit_main_power.png)

1. 5 V terminal J9, left of the Teensy, wires from the rear.
2. E-fuse U8 (TI TPS259470A).
3. Schottky diode to Teensy VIN.

- U8 blocks reversed 5 V, shuts out more than about 5.9 V, limits near 1.0 A and retries every 0.1 s. Calculated, not bench tested.
- The 3 A blade fuse at the supply is its backup.
- LED1 lights when the board's 5 V is on.

### LED buffers

![One of the four buffer chips](../images/circuit_buffer.png)

![Buffer enable circuit](../images/circuit_enable.png)

Four 74AHCT541 chips lift the Teensy's 3.3 V data to 5 V.

| Choice | Why |
| --- | --- |
| 541, not 245 | It only goes one way, so it cannot push 5 V into the Teensy |
| Enable held off by a divider (10k over 20k) | LEDs stay off until the code is ready. It gives about 3.3 V, which is safe for the Teensy |
| 75 ohm in each line | About 100 ohm with the driver, to match the cable |

**Teensy pins are not 5 V tolerant.** Pull-ups for enable and I2C go to 3.3 V.

### Cable to the bay boards

**Not Ethernet.** Use straight, unshielded Cat5e. It carries no 5 V supply.

| Bay column | T568B pair | RJ45 signal / return | Bay buffer U1 in / out | Terminal |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1 / 2 | 2 / 3 | COL 1 |
| 2 | 3 | 3 / 6 | 5 / 6 | COL 2 |
| 3 | 1 | 5 / 4 | 9 / 8 | COL 3 |
| 4 | 4 | 7 / 8 | 12 / 11 | COL 4 |

| Choice | Why |
| --- | --- |
| Each signal has its own return wire | Clean signals over a cheap cable |
| Returns meet bay GND through 2.2 ohm and a 0.2 A PPTC, bypassed by 100 nF | LED current stays off the data cable, even if a trunk ground comes loose |
| 330 ohm at each bay input | Limits fault current if a trunk is reversed |
| 10k pulldown at each bay input | Data stays low with the cable out |
| Jack shields grounded at the main board only | |

RJ45 pin 1 is nearest the front on the main board's left edge, and nearest the back on its right edge.

### Headers

| Header | Use |
| --- | --- |
| J9 | 5 V in |
| J10 | Audio |
| J11 | I2C add-ons, STEMMA order: 1 SCL, 2 SDA, 3 3.3 V, 4 GND. Pin 1 is on the right. Its plug does not fit J10 |
| J12, J13 | Program button. **Leave empty**, the button was dropped. J12 would need two extra pins on the Teensy's inner GND and Program holes |
| J14 | Screen, data and ground only: 1 GND, 2 Teensy TX, 3 Teensy RX. JST GH 3-pin. The screen needs its own 5 V |

---

## Firmware

### Pins

| Use | Pins |
| --- | --- |
| LED data | 32 pins, in the [LED pin list](LEDS.md#pin-list) |
| Audio | 23, 21, 20, 8. See [audio signals](AUDIO.md#signals) |
| LED buffer enable | 22, low = on |
| I2C | SDA 18, SCL 19 |
| Screen (Serial1) | RX 0, TX 1, on J14 |
| Spare | 2, on a test pad |

LED data is 3.3 V at the Teensy and 5 V after the buffers. It is not inverted anywhere.

### Time budget

| Event | Time |
| --- | --- |
| One audio block | 2.902 ms |
| One new FFT result | 5.8 ms |
| One LED frame on the wire | 0.6 ms |
| Shortest gap between LED frame starts | 0.9 ms |

### If the code hangs

Press the Teensy's Program button with a thin non-metal stick. It is about 74 mm in from the back opening.

---

**Next topic:** [Acrylic](ACRYLIC.md)
