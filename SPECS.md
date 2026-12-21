# Spectrum analyzer frame specs

## Confirmed
- Acrylic row: 1848 mm wide, 75 mm deep (86 mm with stud tabs), 9 mm thick. The PDF still says 10 mm; 9 mm is correct (measured about 9 mm in several spots). Spacer height is 7.6 mm.
- 32 columns, 50 mm wide, 8 mm gaps, 58 mm pitch. 20 rows.
- 31 stud holes, 9 mm diameter, 58 mm pitch, 54 mm from each end, 78 mm behind the front edge.
- Frame direction C: flat-cut base in 6 mm (1/4 in) MDF painted black, printed uprights, ribs and electronics mounts.
- Printer: Bambu Lab P1S, 256 x 256 x 256 mm.
- Audio input circuit is handled by Caleb.
- LED strip: WS2812B, 5 V, 60 LED/m, black PCB, IP30 (no sleeve), 9.5 mm wide, 3 rolls of 5 m.
- LED use: 20 per column, 640 total. 3 rolls hold about 900.

- LED pitch: 132.2 mm over 8 gaps = 16.53 mm (label says 16.67). Row pitch set to 16.6 mm.
- Uprights: solid black walls.
- Base plates split so no flat-cut piece is longer than 480 mm.

## Hardware
- 31x M8 studs, 360 mm long, with nut and washer under the base and a dome nut on top.
- 96x M4 x 12 mm flat-head screws and M4 heat-set inserts (6 per side of each rib, 3 per ledge on the uprights).
- 32x M3 screws and inserts for the back panel, 4x M3 screws and nuts for the I/O plate, 4x for the tray, 4x for the upright joints.
- Foam double-sided tape, about 1 mm, for the front strips.

## Cutting
- cad/cut/sheet_1 to sheet_3.dxf: all 17 pieces nested on three 2 x 2 ft sheets (two 2 x 4 ft panels, half a panel spare).
- Drawn at exact size, no kerf compensation.

## Still open
- School laser: bed size, whether it cuts 6 mm MDF, and whether outside material is allowed.

## Rebuild
python3 -I cad/build.py, then python3 -I cad/viewer.py for the 3D viewer (cad/viewer.html)
