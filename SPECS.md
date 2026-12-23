# Spectrum analyzer frame specs

## Confirmed
- Acrylic row: 1848 mm wide, 75 mm deep (86 mm with stud tabs), 9 mm thick. The PDF still says 10 mm; 9 mm is correct (measured about 9 mm in several spots). Spacer height is 7.6 mm for 9.0 mm acrylic, see "Acrylic order".
- 32 columns, 50 mm wide, 8 mm gaps, 58 mm pitch. 20 rows.
- 31 stud holes, 9 mm diameter, 58 mm pitch, 54 mm from each end, 78 mm behind the front edge.
- Frame direction C: flat-cut base in 6 mm (1/4 in) MDF painted black, printed uprights, ribs and electronics mounts.
- Printer: Bambu Lab P1S, 256 x 256 x 256 mm.
- Audio input is designed on the main board (see hardware/DESIGN.md).
- No control knob. Brightness is set in firmware.
- LED strip: WS2812B, 5 V, 60 LED/m, black PCB, IP30 (no sleeve), 9.5 mm wide, 1.55 mm thick over an LED, 0.33 mm bare, 3 rolls of 5 m.
- LED use: 20 per column, 640 total. 3 rolls hold about 900.

- LED pitch: 132.2 mm over 8 gaps = 16.53 mm (label says 16.67). Row pitch set to 16.6 mm.
- Uprights: solid black walls, 7 mm thick beside the acrylic, 2 mm clear of each acrylic end.
- Base plates split so no flat-cut piece is longer than 480 mm.

## Acrylic order
- One-piece rows, cut professionally. None are cut yet.
- Before sending the files: the PDF says 10 mm thick, the design is 9 mm. State 9 mm in the order. The DXF also holds two text lines ("SOLIDWORKS Educational Product...") on the same layer as the outline, so ask the shop to leave them out.
- Ask for: cast or extruded (and which), polished or flame-polished edges including the slot walls, protective film left on, and the thickness tolerance.
- The weakest spot is 3.5 mm of acrylic on each side of every stud hole. Ask for rows packed flat and fully supported.
- Front finish: frosted, done by hand after delivery, as in Caleb's reference video (https://youtu.be/vpWOu1kNCAI, about 12:35 to 13:55). There the rows are stacked with no gaps, film still on, the fronts are sanded together with an orbital sander, then sprayed with several thin coats (400 to 600 ml for 28 columns). The grit is not shown. The can reads "Sapporo" and looks like a clear coat, but the type is not confirmed.
- So order the rows clear, and do not pay the shop for frosting. Frost only the 50 x 9 fronts. Mask the slots, the slot walls must stay clear and smooth.
- Test on the offcut first: sanded only, against sanded plus a matte clear spray labelled safe for acrylic. Solvent spray can crack laser-cut edges, so check the piece again after a day.
- When they arrive, measure each row at 5 points. Set row_t in cad/common.sculta to the average, rebuild, then print the spacers and lock rings. The build was checked from 8.7 to 9.3 mm. An error of 0.1 mm in the average moves row 20 by 1.9 mm.

## Electronics layout
Bays are the spaces between ribs, numbered 1 to 8 from the left seen from the front.
- Main board: on the printed tray in bay 5. Tray center is 32 mm behind the acrylic front, which leaves 30 mm behind the board for plugs.
- Bay boards: one each in bays 1, 2, 3, 4, 7 and 8. Bay 6 holds two, its own and bay 5's. All sit on 5 mm standoffs, 24.6 mm total height above the floor (limit 28 mm near the studs).
- Bay 4's board sits left of center, which leaves room on its right for the floor slot and the WAGO splices.
- Power entry (Caleb, 2026-12-22): through the floor, not the back. One 16 x 41 slot in bottom_3, center x = 858, y = 33, lined by the printed grommet. All six 5 V wires pass in one row, front to back: B GND, B 5 V, feed 5 V, feed GND, A GND, A 5 V. Three cable ties on the grommet comb (B, feed, A) take any pull.
- Short tails, about 200 mm below the floor, end in the SB50 plugs A (red, bays 1 to 4) and B (blue, bays 5 to 8) and the Powerpole feed plug. The pairs lie on the shelf in the riser space between blocks 2 and 3 and are reached from behind. Label both halves of each: "A: BAYS 1-4", "B: BAYS 5-8", "MAIN BOARD", "5 V DC".
- USB and audio (Caleb, 2026-12-22): through a second floor slot, 41 x 14.5 in bottom_3, center x = 975, y = 91, behind the main board, lined by grommet_io. Left to right seen from the front: USB, audio L, audio R. One cable tie for USB, one for the audio pair. There is no I/O plate and no connector in the back panels any more.
- USB: a short tail ends in a joint behind riser block 3. An extension (about 1.1 m of run, so buy 1.5 m) goes along the shelf behind the supply box to a socket clipped to the back of block 1, facing the left end.
- Audio: two short shielded tails end in inline RCA sockets under bay 5, reached from behind. Keep the audio cable on this side, away from the supply box. The two sockets must not touch each other or any metal, so cover their shells with heat shrink.
- Trunk A runs above the rear edge of the boards from bay 4 to bay 1. Trunk B crosses the main board near the front in a printed channel held by the ribs on each side, then moves to the rear in bay 6.
- WAGO splices sit on the floor, stacked in pairs: beside the board's power terminal in bays 1 to 3, 7 and 8, and right of the board in bay 4. Keep the column plugs clear of them.
- Data cables, as drawn in the CAD: Cat5e, main board jack J1 to bay board 1, J2 to 2, and so on. They pass through the rib openings below the trunks and lie over the bay boards, between the column terminals and the fuse. In bay 4 they pass in front of the 5 V wires at the grommet. Each one turns back beside the capacitor and loops into its jack from behind.
- Data cable run in the CAD, plugs included and no slack: bays 1 to 8 = 1011, 789, 534, 362, 263, 352, 526, 790 mm. Add slack before buying.
- Tight spot: with the 34 mm long plug assumed in the CAD, only 11 mm is left behind it, so a 5.5 mm cable bends at about 7 mm radius. Try a real cable in one bay before buying 8. A shorter plug or a slim 3.8 mm cable gives more room.
- Main board feed goes to J9 (left of the Teensy) and audio to J10 (right of the Teensy). The CAD had these two swapped until 2026-12-22.
- Trunk loops at the WAGOs are also tight: 7 to 10 mm center line radius in 10 AWG. Check this in the WAGO trial.
- Not drawn: the wires and plugs from the bay boards to the LED columns, the button wires, cable ties and slack.
- Trunks are cable tied at each rib through the 5 mm holes beside the rib opening.
- Fuses: remove a back panel (8 screws). The only wires on a back panel are the Program button's on back_3, so leave slack in them.

## LED strip channels
- One printed channel per column in two halves: led_lower and led_upper, 30 of each. The end columns use led_lower_left, led_upper_left, led_lower_right and led_upper_right, 1 of each. About 13 g per column in PETG, 430 g in total.
- Spring fingers hook 1 mm behind the stud spacers, in gaps 3, 8, 11 and 17 between the rows (counting from 0 at the bottom). At the end columns the outer fingers hook into small pockets in the uprights, so print the uprights from the current files.
- Small lips, alternating left and right, hold the strip. No adhesive needed. The floor is 1 mm deeper between LEDs to leave room for factory splices.
- The strip sits on a stop at the bottom, which sets the LED height. LEDs are within about 0.7 mm of the row centers.
- Wires: 5V, DATA and GND run down the front of the tail below the top plate. Cable tie them to the narrow part of the tail, with the tie head at the side, so a pull does not reach the solder pads.
- Print as exported, lying on the back, no supports. PETG preferred for the fingers. Channels are black PETG Basic (Caleb, 2026-12-22). White prints are for fit checks only, run the heat test on black ones.
- To fit: press the strip into both halves, tie the wires, join the inline plug, drop it down the slot first, then feed the tail down with the channel leaning back (the plug does not fit beside a seated tail), then stand it up and push it in until the fingers click. To remove, pull the upper half straight back, then the lower half, leaning it back to lift the tail out. The plug then comes up through the slot. Leave slack in the wires.
- The top plates did not change.

## Hardware
- 31x M8 studs, 360 mm long, with a nut and washer under the top plate (inside the base), a thin nut (4 mm) and washer on top of row 1, and a washer and dome nut on top. The stud top sits 336 mm above the top plate.
- 31x printed lock rings, 2 mm, above the thin nuts. 558x printed spacers, 7.6 mm, in the other 18 gaps.
- 32x inline 3-pin plug pairs, one per column: JST SM (SMP-03V-BC and SMR-03V-B), 10.5 mm wide, 3 A. They take 22 AWG at most, so use 22 AWG between the bay board and the strip. Test one through the 16 x 10 slot before buying all.
- 2x furniture anti-tip straps with an 8 mm hole, 8x stick-on rubber feet about 10 mm tall, 2x webbing lifting straps.
- Trunk to pigtail splices (10 AWG to 14 AWG), 16 joints: 12x WAGO 221-613, two per bay in bays 1 to 4, 7 and 8. The 4 joints in bay 6 are soldered onto the uncut trunk, with adhesive heat shrink and 8 cable ties, one each side of every joint.
- Before buying 12 WAGOs, try one with the real 10 AWG wire: strip 12 to 14 mm, check that the wire goes fully in, the lever closes and it holds a firm pull. Then check the bend space in a bay with the network cable and pigtail in place. If it fails, solder all 16.
- Still to choose: fuses and holders at the supply (2x 25 A, 1x 3 A). They stay blade fuses in the supply box (Caleb, 2026-12-22).
- 96x M4 x 12 mm flat-head screws and M4 heat-set inserts (6 per side of each rib, 3 per ledge on the uprights).
- 32x M3 screws and inserts for the back panel, 4x M3 x 16 mm flat-head and nuts for the two grommets (up through the floor), 4x M3 x 12 mm flat-head and nuts for the tray, 4x M3 x 8 mm flat-head with thin nuts for the upright joints.
- 36x M3 x 16 mm flat-head screws and nuts for the boards (32 for the bay boards, up through the floor, and 4 for the main board, up through the tray).
- 36x printed board standoffs, 5 mm.
- 1x main board and 8x bay boards, 8x Cat5e patch cables (1.5 m or shorter).
- 4x Anderson SB50 housings: one red pair (trunk A) and one blue pair (trunk B), with 8 contacts (5953 for 10 to 12 AWG). Test that red and blue do not mate. All four are loose cable plugs, no panel screws.
- 2x inline (cable) RCA sockets, 1x short micro-USB male to female cable (about 0.3 m) and 1x 1.5 m micro-USB male to female extension, both with data wires, 2x red and 2x black Anderson PP15 housings for the loose main board feed plug (hold the mated pair with a cable tie). The 1470G1 panel shell and its spacers are no longer used. The Neutrik NF2D-B jacks and the Adafruit 3258 panel cable are no longer used.
- 10 AWG wire for the two trunks, 14 AWG for the bay board pigtails (150 mm or shorter), 18 AWG for the main board feed, 22 AWG to the LED strips.
- External 5 V 40 A supply (MEAN WELL LRS-200-5) in its own enclosure. No mains wiring inside the frame.
- Cable ties, 4 mm wide or less.
- Foam double-sided tape, about 1 mm, for the front strips.

## Cutting
- cad/cut/sheet_1 to sheet_3.dxf: all 17 pieces nested on three 2 x 2 ft sheets (two 2 x 4 ft panels, half a panel spare).
- Drawn at exact size, no kerf compensation.
- Countersink the underside of the bottom plates by hand for every M4 and M3 screw, so nothing sticks out under the base. Countersink the upper face of the top plates too, row 1 sits directly on it.
- First cut coupon.dxf and check the stud, M4 and M3 holes and the LED slot (a plug and a channel tail must pass). Then cut only top_1.dxf and mock_combs.dxf for the mock-up.
- Hold the rest of sheet_1 and all of sheet_2 until the mock-up passes. The back panels on sheet_3 have no connector cutouts any more.
- Before cutting sheet_2: test the six real 5 V wires in a printed grommet, and the real micro-USB plug and audio cables in a printed grommet_io.

- Program button (E-Switch PV0H240SS) in back_3 at x = 1113.5, z = 28.5. Drilled by hand, not in the DXF:
  0. Measure the nut on the real button first (its width is not on the drawing, 16 mm was checked in CAD). The button takes panels from 1 to 6 mm.
  1. Mark the outer face: 203.9 mm from the end of back_3 that meets back_2 (the right end seen from behind), mid height (22.3 mm from the bottom edge).
  2. Try it on scrap of the same MDF first. Drill a flat pocket with a 16 mm Forstner bit, 3 mm deep. It sets the button flush and leaves about 3 mm for the nut to clamp.
  3. Drill 12 mm through the same center with scrap clamped behind. Open it to 12.2 mm if the button is tight.
  4. Seal the bare MDF with paint. Tighten the nut by hand, plus a quarter turn at most.

## Still open
- Upright joints: the 4 screws sit at z = 232, beside row 10, with only 2 mm to the acrylic. Flat-head M3 x 8 from the inside, countersunk by hand. An M3 thin nut (1.8 mm) sits in the pocket in the outside face. File the screw tip flush, or the acrylic side piece will not lie flat.
- LED channels: one led_lower passed on the jig, with about 1 mm of play. Do not print the rest until the mock-up passes.
- Rear access to the bay boards by unscrewing a bottom plate from below looks possible but is untested.
- Grommet: check that the real 10 AWG wire bends up and over inside bay 4. The CAD leaves about 17 mm of height for the turn.
- USB bend: only 13 mm is free between the micro-USB plug on the Teensy and the back panel, and the cable must turn sideways there. Check the real cable, or use one with a side-angled plug.
- School laser: bed size, whether it cuts 6 mm MDF, and whether outside material is allowed. Caleb chose the school lab (2026-12-22). If the lab says no, have a cutting service do the MDF.

## Assembly notes
- The base is buried once row 1 is on, so finish and test everything in it first.
- Before the top plates go on, in this order:
  0. Screw both grommets into bottom_3. Pass the USB tail and the audio cables through grommet_io before their connectors are fitted (the micro-USB plug itself passes). Thread the six bare 5 V wires through the power grommet, tie them to its comb, then crimp the contacts and fit the plugs outside. The plugs do not pass through the slot.
  1. Fit the boards. Leave every bay fuse out. Connect one 3-wire pigtail with its inline plug to every column terminal now, because trunk B later crosses about 7 mm above some of them in bay 6. Make each long enough to reach 60 mm above its slot.
  2. Plug the network cables into the main board only. Leave the bay board ends unplugged.
  3. Fit the trunk channel over the main board, feed the trunk B wires through it and tie both ends to ribs 4 and 5.
  4. Connect the trunks to the bay boards. Turn the 5 V supply on and meter every bay's trunk terminal: 5 V and GND must match the labels.
  5. Turn the supply off. Fit the bay fuses, then plug in the bay board ends of the network cables.
  6. Meter every pigtail plug: 5 V and GND must match the strip side. Only then plug a spare strip into each one and check that all 32 columns light.
- Then stack, with two people:
  1. Feed the pigtails up through the slots and screw the top plates down. The screw heads must sit flush.
  2. Fit the uprights to the base ends. Do not glue them.
  3. Fit the studs from above, with the nut and washer under the plate, reached through the open back. The 7 studs just right of a rib need a slim 13 mm spanner from the side. Set each stud top 336 mm above the plate.
  4. Lay row 1, then a washer and thin nut on each stud. Hold the lower nut and tighten to about 1 Nm. Put a lock ring on each.
  5. Add rows and spacers up to row 20. Carry each row on edge or on a plank, never flat by its ends. Center the rows between the uprights.
  6. Fit the washers and dome nuts, about 1 Nm, working from the middle out. At the studs at x = 460 and 1388 (8th and 24th from the left), use an anti-tip strap in place of the washer.
  7. Fit the LED channels, test, then fit the back panels and the front strips, and last the black acrylic box.
- Do not skip the polarity check. A reversed trunk can damage a bay board and its LEDs even with the fuse fitted.
- The channel partly covers the latches of the bay 4 and bay 8 network plugs on the main board. The top plate cannot come off once row 1 is on, so check that these plugs have clicked in and pass the LED test before closing the base.
- To remove the channel while the base is still open, cut its two ties, pull the trunk B wires out of it, slide it toward the back, then toward bay 6 until its left end clears rib 4, and lift that end out.
- The Program button on the Teensy is about 74 mm in from the back opening. It is only needed if the firmware hangs. Caleb wants a panel button (2026-12-22), see "Cutting" for its hole. Wire the button to J13 on the main board (needs J12 and two extra Teensy pins, see hardware/DESIGN.md) and leave enough slack to swing back_3 clear. Without the button, a thin non-metal stick can reach it.

## Handling and stability
- Location: IKEA LACK wall shelf, 190 x 26 cm, which Caleb has reinforced to carry the weight (2026-12-22, not reviewed here). The stock shelf is rated 15 kg, the unit is about 37 kg.
- Fit on the shelf: 1866 mm wide, so 17 mm spare at each end. The frame sits in the middle: 65 mm in front, 65 mm behind (Caleb, 2026-12-22). Use a short screwdriver for the back panels.
- The finished unit weighs about 36 kg (estimate). It tips forward at about 15 degrees or a 5.7 kg pull at the top.
- Supply box: Hammond 1444-1273 (305 x 178 x 76 mm) in the riser space between blocks 1 and 2, 15 mm from the wall. Layout E approved by Caleb 2026-12-22. DO NOT CUT until the real parts are dry-fitted. It keeps inline blade fuses, 2x 25 A and 1x 3 A, with no e-fuse board in the box (Caleb, 2026-12-22). The e-fuses go on the bay boards.
  - Box: open side up, the 1434-127 plate is the lid, on 6 mm stick-on feet. About 23 mm to the frame, so the lid only comes off with the box out: unplug everything, pull off the left front panel, slide the box out the front (3.7 mm beside block 2).
  - Supply: label up, on the box floor, pushed left and to the front (5 mm off the front wall), terminals facing right.
  - Inlet: upright on the left end, switch on top, center 35 mm from the back edge and 38 mm above the box underside. Cutout 28.1 wide x 47.1 high, screws 56 mm apart vertically. The cord leaves toward the wall: 50 mm from the socket center, so measure the plug's strain relief.
  - 5 V exit: 25 mm hole in the right end, center 20 mm from the back edge and 50 mm above the shelf, grommet with 20 mm bore and flange 32 mm at most. The cables pass behind block 2 to the plugs under bay 4.
  - Mains wires: extra insulating sleeve, tied low along the back strip. Rigid UL94 V-0 divider from the back wall forward, 89 x 72 mm, at the right of the supply (x = 358), with a 10 x 5 mm notch for the flange. Mains on its left, 5 V on its right.
  - 5 V wires: 15 mm straight out of the terminals, then bends of 20 mm inside radius or more. Tie the blade fuse holders down (1.6 mm from a minus wire in the model).
  - Vents, 4 mm holes: low in the front wall, centers 11 mm above the shelf, and high in the back wall. None on the ends or within 30 mm of the inlet. Air comes from the open back of the riser, there is no gap under the front. Keep the box and mains cord at least 300 mm from the RCA jacks.
- Riser, approved by Caleb 2026-12-22: five blocks of 2x6 (38 x 140), 100 mm tall, centers x = 10, 445.5, 909.5, 1373.5 and 1838, with 3 mm rubber pads above and below, so the frame sits 106 mm above the shelf.
- Black acrylic box, approved by Caleb 2026-12-22 (one continuous box, down to the shelf, no holes in front). Seam near the middle and one 24 x 48 in cast sheet, also approved 2026-12-22. Drawn by cad/riser_cut.py, cut files are cad/cut/proposed_skin_*.dxf and proposed_backing_*.dxf. Test one printed pin in scrap wood before cutting the backing:
  - Front: 3 mm black acrylic, 161 mm high, from 2 mm above the shelf to the top plate. Two panels, 922 and 951 mm long, one 1 mm seam at x = 909.5, on block 3.
  - Each panel is taped (1 mm foam tape) to 6 mm MDF backing, in four pieces. 10 printed split pins in the backing press into 8 mm holes, 25 deep, in the front of the riser blocks. No screws. Print one pin and test it in scrap 2x6 first (cad/print/proposed_panel_pin.stl).
  - To remove a panel: pull the black ribbon tabs at the top edge straight forward. Two tabs per panel, taped to the backing in the cutouts.
  - Sides: one 3 mm piece per end, shelf to the top of the upright, covering block, base and upright. Taped to the end block, plus two dots of removable mounting tape on the upright. Peel those before lifting the frame.
  - The backing has a 384 x 84 mm opening in front of the supply box. With no slot at the shelf, all cooling air comes in from the open back. Check the supply temperature after an hour at full load, before leaving it on.
  - All four pieces fit one 24 x 48 in sheet. The shop saws the two fronts (proposed_skin_fronts.dxf) and cuts the 24 x 48 leftover in half, the laser cuts one side from each half (proposed_skin_sides.dxf).
- Before lifting the frame off the riser, unplug A, B, the feed, audio and USB.
- Fix both anti-tip straps to the wall or to heavy furniture before leaving it standing.
- Lift with two people, using webbing straps under the base at ribs 2 and 6 (x = 445.5 and 1373.5). Mark both spots. Never lift by the ends, the acrylic or the studs.
- Put the rubber feet at the front and back edges, clear of the lifting straps.

## Heat limit
- Firmware caps total LED current at 24 A, and each bay at 3.75 A.
- PENDING MEASUREMENT, not a requirement: a cap per column (0.6 A, 3 W was suggested). Caleb will decide after a real column's temperature is measured. The total cap alone lets one white column reach about 6 W, estimated 50 to 90 C above the room. The filament is Bambu PETG Basic: glass transition 68 C, heat deflection 65 C at 1.8 MPa and 69 C at 0.45 MPa (data sheet V2.0). Full white may be too hot.
- Test: run one column in its channel at 2 W, then 3 W, then full white, and log the temperature at each step until it levels off. Stop if any PETG passes 60 C. Use a K-type thermocouple on Caleb's multimeter, touching a lip near LED 15 to 17. An infrared thermometer only reads the outside of the channel, which is cooler than the lips, so with infrared alone stop at 45 C.

## Mock-up, before volume cutting or printing
Parts: top_1, one rib, two studs with nuts, ten mock_combs, 16 spacers, 2 lock rings, one led_lower, one led_upper (for the heat test) and one wired strip. Use 9 mm acrylic scrap, or glue thinner sheet to 9 mm. The combs sit over columns 3 to 5, on the studs at x = 170 and 228. Put the rib at x = 213.5. The channel goes in the middle column.
Pass if:
1. The lower nut beside the rib can be held and tightened.
2. The plug and then the tail go down the slot, and both come out again.
3. Channel play with the stack clamped is 0.5 mm or less. If not, tighten the hooks 0.5 mm or add foam tape.
4. The heat test above has been run, and Caleb has decided on a column cap.
5. Compare a sanded front (220 then 400 grit) with a sanded and matte-sprayed one in a lit room, with dark columns beside a lit one. Keep one clear for reference.

## Rebuild
python3 -I cad/build.py, then python3 -I cad/viewer.py for the 3D viewer (cad/viewer.html)
