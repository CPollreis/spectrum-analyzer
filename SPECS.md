# Spectrum analyzer frame specs

## Confirmed
- Acrylic row: 1848 mm wide, 75 mm deep (86 mm with stud tabs), 9 mm thick. The PDF still says 10 mm; 9 mm is correct (measured about 9 mm in several spots). Spacer height is 7.6 mm.
- 32 columns, 50 mm wide, 8 mm gaps, 58 mm pitch. 20 rows.
- 31 stud holes, 9 mm diameter, 58 mm pitch, 54 mm from each end, 78 mm behind the front edge.
- Frame direction C: flat-cut base in 6 mm (1/4 in) MDF painted black, printed uprights, ribs and electronics mounts.
- Printer: Bambu Lab P1S, 256 x 256 x 256 mm.
- Audio input is designed on the main board (see hardware/DESIGN.md).
- No control knob. Brightness is set in firmware.
- LED strip: WS2812B, 5 V, 60 LED/m, black PCB, IP30 (no sleeve), 9.5 mm wide, 3 rolls of 5 m.
- LED use: 20 per column, 640 total. 3 rolls hold about 900.

- LED pitch: 132.2 mm over 8 gaps = 16.53 mm (label says 16.67). Row pitch set to 16.6 mm.
- Uprights: solid black walls.
- Base plates split so no flat-cut piece is longer than 480 mm.

## Electronics layout
Bays are the spaces between ribs, numbered 1 to 8 from the left seen from the front.
- Main board: on the printed tray in bay 5. Tray center is 32 mm behind the acrylic front, which leaves 30 mm behind the board for plugs.
- Bay boards: one each in bays 1, 2, 3, 4, 7 and 8. Bay 6 holds two, its own and bay 5's. All sit on 5 mm standoffs, 24.6 mm total height above the floor (limit 28 mm near the studs).
- Bay 4's board sits left of center so its network plug clears the power connectors, which stick out 21 mm behind the back panel.
- Power plate: behind bay 4, center x = 830 mm, holds the SB50 trunk connectors A (bays 1 to 4) and B (bays 5 to 8). The bay 4 vents moved beside it.
- Trunk A runs above the rear edge of the boards from bay 4 to bay 1. Trunk B crosses the main board near the front in a printed channel held by the ribs on each side, then moves to the rear in bay 6.
- Trunks are cable tied at each rib through the 5 mm holes beside the rib opening.
- Fuses: remove a back panel (8 screws, the connector plates stay on their panels). Leave slack in the wires to back_2 and back_3 so those panels can swing clear.

## Hardware
- 31x M8 studs, 360 mm long, with nut and washer under the base and a dome nut on top.
- 96x M4 x 12 mm flat-head screws and M4 heat-set inserts (6 per side of each rib, 3 per ledge on the uprights).
- 32x M3 screws and inserts for the back panel, 4x M3 screws and nuts for the I/O plate, 4x for the power plate, 4x M3 x 12 mm flat-head and nuts for the tray, 4x for the upright joints.
- 36x M3 x 16 mm flat-head screws and nuts for the boards (32 for the bay boards, up through the floor, and 4 for the main board, up through the tray).
- 36x printed board standoffs, 5 mm.
- 1x main board and 8x bay boards, 8x Cat5e patch cables (1.5 m or shorter).
- 4x Anderson SB50 housings: one red pair (trunk A) and one blue pair (trunk B), with 8 contacts (5953 for 10 to 12 AWG). Test that red and blue do not mate. 4x M3 x 25 mm screws and 4x M3 heat-set inserts hold the panel halves.
- 2x Neutrik NF2D-B RCA jacks with M3 screws and nuts, 1x Adafruit 3258 panel micro-USB extension, 1x Anderson 1470G1 snap-in shell with red and black PP15 housings (the shell holds a block of four, so add two 1399G6 short spacers and one 110G9 retaining pin).
- 10 AWG wire for the two trunks, 14 AWG for the bay board pigtails (150 mm or shorter), 18 AWG for the main board feed, 20 AWG to the LED strips.
- External 5 V 40 A supply (MEAN WELL LRS-200-5) in its own enclosure. No mains wiring inside the frame.
- Cable ties, 4 mm wide or less.
- Foam double-sided tape, about 1 mm, for the front strips.

## Cutting
- cad/cut/sheet_1 to sheet_3.dxf: all 17 pieces nested on three 2 x 2 ft sheets (two 2 x 4 ft panels, half a panel spare).
- Drawn at exact size, no kerf compensation.
- Countersink the underside of the bottom plates by hand for every M4 and M3 screw, so nothing sticks out under the base.
- sheet_1 is safe to cut. sheet_2 is ready too: the bay board passed review and its holes are frozen. Hold sheet_3 (back_2 and back_3) until the real connectors fit the printed plates. Caleb confirmed the connector set and the 166 mm I/O plate on 2026-12-21.
- Test fit the real connectors in a printed io_plate and power_plate before cutting sheet_3.

## Still open
- SB50: check on a real part that the two screw holes go right through. The catalog drawing does not show it.
- I/O plate: 166 x 40 mm, center x = 1022.5 mm. Hole positions are io_pw, io_usb, io_r1 and io_r2 in cad/common.sculta.
- School laser: bed size, whether it cuts 6 mm MDF, and whether outside material is allowed.

## Assembly notes
- Before the top plates go on: fit the boards, plug in all network cables, fit the trunk channel over the main board, then feed the trunk B wires through it and tie both ends to ribs 4 and 5.
- The channel partly covers the latches of the bay 4 and bay 8 network plugs on the main board. To reach them, take the top plate off, cut the two channel ties and slide the channel 16 mm toward the back.
- To remove the channel, pull the trunk B wires out of it, slide it toward the back, then toward bay 6 until its left end clears rib 4, and lift that end out.
- The Program button on the Teensy is about 74 mm in from the back opening. Once assembled, reach it with a thin non-metal stick.

## Rebuild
python3 -I cad/build.py, then python3 -I cad/viewer.py for the 3D viewer (cad/viewer.html)
