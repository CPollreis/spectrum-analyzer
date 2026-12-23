# Mechanical handoff: fitting the electronics into the frame

Date: 2026-12-21. For a Claude instance (or person) updating the CAD.
Owner: Caleb. Nothing has been built, cut or printed from these changes.

## Update: the CAD work has been done from this document

Where this file disagrees with `SPECS.md` ("Electronics layout") or `cad/common.sculta`, those win. Settled since this was written:
- Power plate behind bay 4, centre x = 830. Fuses are reached by unscrewing a back panel. No control knob.
- Tray moved forward 10, main board centre (1025.5, 32). Bay boards on 5 standoffs with their rear edge at y = 58.
- Trunk B crosses bay 5 in a printed channel above the front of the main board.
- The XT90E-M suggestion is replaced by the connectors listed in `DESIGN.md`, "System power".
- The bay board passed review and its geometry is final. Caleb approved the connectors and a wider I/O plate (about 150). `sheet_3` stays on hold until the CAD for `back_2` and `back_3` is updated to match.

## Your job

Update the frame CAD so the electronics fit. The electronics are being designed separately, so treat `hardware/` as read-only and ask Caleb if a board needs to change.

**Working rules**
- Read `SPECS.md`, `cad/build.py`, `cad/common.sculta` and `hardware/DESIGN.md` first.
- Edit `cad/common.sculta` (part definitions) and `cad/build.py` (positions, cut parts). `cad/frame.sculta`, `cad/cut/`, `cad/print/` and `cad/render/` are generated, so do not edit them by hand.
- Rebuild with `python3 -I cad/build.py`, then `python3 -I cad/viewer.py`. The build checks DXF areas, sheet fit and clearances.
- Do not commit or push. Offer Caleb up to 3 labelled options (A/B/C) at real design choices and wait for his pick.
- No em dashes in anything you write for the project.

**Status labels:** FIXED = decided or read from the CAD. PROPOSED = the electronics side's suggestion, Caleb has not approved it. PENDING = waiting for a number.

## Coordinates and existing geometry (FIXED)

mm. x = 0 is the left end of the acrylic seen from the front. y = 0 is the acrylic front, and y increases toward the back. z = 0 is the underside of the base.

| Feature | Value |
| --- | --- |
| Base cavity | z 6 to 51 (45 high), y -14 to 104 |
| Rib centres, x | 213.5, 445.5, 677.5, 909.5, 1141.5, 1373.5, 1605.5 |
| Bays | 8, numbered left to right, 4 LED columns each. Bay 4 is x 677.5 to 909.5, bay 5 is 909.5 to 1141.5, bay 6 is 1141.5 to 1373.5 |
| Clear floor width between rib flanges | 192 in bays 2 to 7 |
| Opening through each rib | y 2 to 62, z 17.5 to 39.5 |
| Studs | Hang to z = 38, at y = 78. Keep parts below z = 34 there (28 above the floor) |
| LED slots | 16 x 10, x = 25 + 58k, y = 79.5 |
| Back panels | 6 MDF, outer face y = 110, z 6.2 to 50.8 |
| Electronics tray | 160 x 90 x 3, centre (1025.5, 42), so y -3 to 87. Slots 12 x 3.4 on an 18 x 12 grid |
| I/O plate | 96 x 40 x 3, centre x 1025.5, z 28.5. Holes: 12 dia, 12 dia, 8 dia, 14 x 8 |

## Electronics to fit

| Item | Size | Status |
| --- | --- | --- |
| Main board (1) | 128 x 84. M3 holes at (+/-36, +/-36) from centre, matching the tray slots. Network jacks on both short edges, USB and audio facing the back | FIXED outline, layout in progress |
| Bay board (8) | 90 x 58 x 1.6. Four 3.2 dia holes for M3 at (5, 4.5), (85, 4.5), (5, 53.5), (85, 53.5), measured from the rear left corner seen from above (x right, y toward the front). Tallest part 18 above the board. Network jack (centre x 18.6) and power terminal (centre x 75.5) open to the rear, LED column terminals to the front | FIXED, passes KiCad checks, final review still to come |
| Network (data) cables (8) | Cat5e patch cables, main board to each bay board, 1.5 m maximum | FIXED |
| Trunk A, bays 1 to 4 | One 10 AWG pair, 19.2 A worst case | FIXED |
| Trunk B, bays 5 to 8 | One 10 AWG pair, 19.2 A worst case | FIXED |
| Main board feed | One 18 AWG pair, 3 A fuse | FIXED |
| 5 V supply | In its own enclosure outside the frame. No mains wiring inside the MDF and printed frame | FIXED |

## Changes needed

### 1. Add a power plate behind bay 4 (PROPOSED)
Caleb chose unpluggable high-current panel connectors for the LED power. Two of them do not fit on the I/O plate with the existing jacks, and there they would sit right behind the main board.

- New printed plate, about 120 x 40, centre x = 793.5, z = 28.5, fixed with four M3 screws at about (+/-55, +/-10). Make it 4 to 5 thick, because it takes the plug and unplug force.
- Matching cutout in back panel 2 (`back_2`), about 96 x 26.
- The cutout removes the bay 4 vents (five slots, x 769.5 to 817.5). Move them to either side of the plate.
- Leave room inside for the connector body and the bend of a 10 AWG wire.
- Label the connectors "A: BAYS 1-4" and "B: BAYS 5-8", with "5 V DC".

**Candidate connector:** Amass XT90E-M, two of them. The male contacts go on the frame and the shrouded female end goes on the supply cable, so the live contacts are covered when unplugged. Seller listings give 30 A, 8 to 12 AWG, M3 holes 32.4 apart and a body of about 42 x 15.1 x 22.8. **No manufacturer drawing was found, and one of those listings contradicts itself, so measure a real part before finalising the holes.**

### 2. Move the tray forward (PROPOSED)
The main board's rear edge is at y = 84 and the back panel's inner face is at y = 104. That 20 mm is too tight for a USB plug and the backs of the RCA jacks.

- Move the tray and its four floor holes forward by 10, to a centre of y = 32. The tray then spans y -13 to 77 and leaves about 30 behind the board.
- The holes move from y = 3 and 81 to y = -7 and 71, in `bottom_3` and `f_tray` placement.
- Check the 1 mm gap to the front panel (inner face y = -14).
- Plan on a right-angle micro-USB plug even so.

### 3. Update the I/O plate behind bay 5 (partly PENDING)
Needed on this plate:
- Two **insulated** RCA jacks, left and right. Their shells must not touch each other or any metal. The existing 12 dia holes are placeholders.
- A USB extension from the Teensy (micro-USB inside), for loading firmware. The 14 x 8 slot is a placeholder.
- A 2-pole connector for the main board's 5 V feed, rated at least 3 A. It must not fit the trunk connectors. Avoid the common 5.5 x 2.1 barrel jack, because a 12 V or 19 V adapter would fit it.

The plate can probably stay at 96 x 40, with `back_3` unchanged, if the chosen connectors fit. Confirm this once the parts are picked.

### 4. Bay board mounting
- One board in each of bays 1, 2, 3, 4, 7 and 8. **Bay 6 holds two**, its own and bay 5's, because the tray fills bay 5. Two 90 mm boards use 180 of the 192 clear.
- Orientation: column terminals toward the front, network jack and power terminal toward the back.
- Starting position: board y 0 to 58, which leaves about 46 behind it for plugs (PROPOSED).
- Add four M3 holes per board to `bottom_1` to `bottom_5`, on an 80 x 49 pattern.
- Add standoffs 5 to 6 high. Solder pins stick out about 3.4 below the board, and anything over 8.4 breaks the 28 limit near the studs. At 6 high the total is 25.6.
- Screw heads must not stick out under the base. Use countersinks or feet.
- Keep the 5 A bay fuses reachable without dismantling the display.

### 5. Cable routing
- All cables between bays go through the 60 x 22 rib openings. The busiest is rib 5 (x = 1141.5): four network cables, one 10 AWG pair and the 12 thin wires for bay 5's columns. Check the fit, including a network plug passing through.
- Add tie points so the trunk wires cannot pull on the boards or rub on rib edges.
- In bays with bay boards, run the trunk just behind the boards, because their power terminals face the rear.
- **Open conflict:** trunk B must cross bay 5, where the main board nearly fills the depth. Behind it are the audio jacks. The likely route is above the front part of the main board, held up by a printed bridge, where there is roughly 20 of height. Check this in the model.
- Each bay board connects to its trunk through a 14 AWG pigtail of 150 mm or less, so the trunk must pass close to every board.

### 6. Text updates in `SPECS.md`
- Audio input is now designed on the main board, no longer "handled by Caleb".
- Add the boards, connectors, external supply and extra M3 hardware to the hardware list.

## Affected files

| Part | Change | Hold cutting or printing? |
| --- | --- | --- |
| `back_2`, `sheet_3` | Power plate cutout, moved vents | **Yes** |
| `back_3`, `sheet_3` | Only if the I/O plate grows | **Yes, until change 3 is settled** |
| `bottom_1` to `bottom_5`, `sheet_2`, `sheet_3` | Bay board holes, moved tray holes | **Yes** |
| `io_plate` | New holes | **Yes** |
| Power plate | New part | New |
| `tray` | Moves, shape unchanged | No |
| `top_*`, `front_*`, uprights, ribs, spacers | None expected | No, but `front_2` is nested on `sheet_2` and `front_3` and `front_4` on `sheet_3`. Hold both sheets. `sheet_1` is safe |

## Questions for Caleb
1. Is the power plate behind bay 4 OK, or should all connectors sit together on one larger plate?
2. How should the fuses be reached: a removable back panel, or something else?

No control knob or front opening is needed: brightness is set in firmware (decided 2026-12-21).

## Still to come from the electronics side
- Final main board connector positions.
- Exact RCA, USB and main power connector part numbers.

## Done when
- `cad/build.py` runs clean, including its area, sheet and clearance checks.
- The model includes simple blocks for the main board, 8 bay boards, plugs and connectors, with no collisions against studs, ribs, panels or LED slots.
- DXF, STL, renders, viewer and `SPECS.md` are regenerated or updated, and the changes are listed for Caleb to review.
