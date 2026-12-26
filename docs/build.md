# Building it

This is the **Build it** tab of the 3D design, written out. The tab shows a picture of each step: https://claude.ai/artifact/2vArvksj3PrHPGjsEa8Tik

> **Draft.** Some part sizes are estimates, so steps can change. Two battery fuses and an automatic motor cutoff are now included, but nobody has built or tested them. Don't print or build yet.

## Before you start

### Measure your real boards first

- Shops sell slightly different versions, so measure before you print:
- ESP32 board: 70 mm x 28 mm, pin rows 25.4 mm apart.
- Corner holes of the perfboard: 66 mm x 46.4 mm apart.
- Display holes: 23.5 mm x 23.8 mm apart.
- Battery holder: 77 mm x 41 mm.
- If one differs, change that size in the model or ask for it, then print.

## Steps

### 1. Put a fuse in two of the holder's wires

- Do this first, with no cells in the holder.
- 3 A fuse: in the red (+) wire, as close to the holder as you can.
- 0.5 A fuse: in the middle wire, which starts at the metal link that joins the two cells.
- Hold each fuse's leg with pliers while you solder, so its body stays cool.
- Cover each fuse and its joints with heat-shrink tube. Mark which is which.
- Meter on beep: each fuse must beep from end to end.
- Never replace one with plain wire or a bigger fuse. If one blows, take the cells out and find out why.

### 2. Set the converter to 5 V

- Do this before it touches any other board.
- Keep the cells out while you connect wires. Holder red (+), after its fuse, to IN+, holder black (-) to IN-. Cover the joints and the bare end of the middle wire.
- Meter on OUT+ and OUT-.
- Put the charged cells in last, matching + and -.
- Turn the small screw until it reads 5.0 V.
- Take the cells out first, then undo the wires.

### 3. Solder on the two pin sockets

- The copper pads are underneath only. Every part goes on the plain side and is soldered below.
- Plug the sockets onto the ESP32 first, so they stand straight and at the right spacing.
- Solder one pin at each end, check, then do the rest.
- Pull the ESP32 off and keep it aside.

### 4. Fit the motion sensor in the middle

- Its pins hold one edge, soldered underneath. Foam tape or a glued spacer holds the other.
- Its edges must sit square to the board, and it must not rock, since it feels the lean.

### 5. Solder the driver, converter and capacitor

- Motor driver on the right, converter on the left.
- The capacitor lies flat at the front. Its striped leg is minus.
- Clip all legs under the board to less than 3 mm.

### 6. Fit the protection board

- Stick it flat at the front with foam tape. Nothing metal may touch its back.
- Leave the cells out.
- Holder red (+), after its 3 A fuse, to B+. Holder black (-) to B-.
- The middle wire, after its 0.5 A fuse, to BM.
- Cover every joint.

### 7. Wire the power under the board

- BAT+ (from the switch, later): to converter IN+, driver VM and capacitor +.
- GND: P-, converter IN- and OUT-, driver GND, capacitor -, ESP32 GND. All joined.
- Converter OUT+ to ESP32 5V.
- ESP32 3V3 to driver VCC and motion sensor VCC. Sensor GND to GND.
- Use the thick wire for BAT+ and GND.

### 8. Wire the signals under the board

- ESP32 pin to driver: 4 PWMA, 5 AIN1, 6 AIN2, 7 PWMB, 15 BIN1, 16 BIN2, 17 STBY.
- ESP32 pin to motion sensor: 8 SDA, 9 SCL, 10 INT.
- Battery level: 100k from BAT+ to pin 1, 33k from pin 1 to GND.
- Go by the numbers printed on your board. The program must use the same ones.

### 9. Add wires for the motors and the face

- Bring all wires up to the top side, about 15 cm long.
- Go by the labels on the motor's own board, never by wire color.
- Right motor: M1 to AO1, M2 to AO2. Left motor: M1 to BO1, M2 to BO2.
- VCC to 3V3, never 5V. GND to GND.
- Right C1 and C2 to pins 40 and 41. Left C1 and C2 to 18 and 21.
- Also leave tails for the display, distance sensor, switch, button and light.

### 10. Test the board without the ESP32

- Meter on beep: BAT+, 5V and 3V3 must not beep to GND.
- Cells in, and P+ to BAT+ for a moment.
- The ESP32 socket must read 5.0 V between 5V and GND, with the right sign.
- If P+ and P- read 0 V, touch P- to B- for a second to wake the protection board.
- If anything else is wrong, disconnect and fix it first.
- Take the cells out.

### 11. Put the nuts in the frame

- Two in the hex pockets of the lower floor. One under the upper floor's right rail, and one in the track in its middle.
- Hold each with a little tape or a dab of glue.

### 12. Hide two nuts in the base plate

- Slide one into each side tunnel and press it into its hex pocket, with a drop of glue around its edge.
- They stay there for good. The training bumpers screw into them.

### 13. Screw the battery holder on top

- One flat-head screw from inside the holder. Its head must sit below the cells, with no sharp edge.
- Leave it just loose enough to slide. You set the balance with it later.
- Tie both fuses under the front rib of the upper floor, with cable ties through its front openings. Keep the wire between holder and fuse short.

### 14. Slide the board in

- From the front, with its ends in the slots, like a drawer.
- Bring the holder's three wires down at the front, and the motor wires down behind the board through the lower floor's opening.
- The holder's wires are live whenever cells are in, even switched off, and the fuses only protect the part after them. Sleeve them in heat-shrink tube and tie them clear of every screw end and edge.
- Two M2 screws go through the board's own corner holes and cut their own thread. Stop when snug.

### 15. Plug in the ESP32

- Slide it in through the side window, above its sockets, with the USB ports to the right seen from the front.
- Check that every pin is in its own hole before you press.

### 16. Push the wheels onto the motors

- Hold the brass gearbox, not the encoder.
- Line up the flat of the shaft.
- Leave a 3 mm gap between wheel and gearbox.
- Solder a 0.1 uF capacitor across each motor's two power tabs.

### 17. Lay the motors in the keel

- The encoder boards point to the back, through the opening.
- The black discs spin, so they mustn't touch each other or any wire.

### 18. Join the keel to the frame

- Plug each motor into its own lead first, and keep the wires clear of the discs.
- Hold the keel under the frame, a little too far forward, then push it back until its hook catches.
- Tighten the two long screws a little at a time. Stop when the motors can't twist.
- Pull down on the front edge. It must sit tight, with no rattle.

### 19. Fit the sensor and goggles to the face

- Unsolder the sensor's bent pins first, or solder the wires straight to them.
- Sensor from behind, goggles from the front.
- Two long M2 screws, at opposite corners, go through both. Nuts at the back.

### 20. Fit the display to the face

- Tighten gently, since the glass cracks easily.

### 21. Add the switch, button and light

- The switch clicks in from the front.
- Take the button's nut off, push it in from the front and put the nut on behind.
- Glue the light behind its hole, facing out.

### 22. Wire the display and sensor

- Solder straight to the pins.
- Display: GND, VCC to 3V3, D0 to 12, D1 to 11, RES to 14, DC to 13, CS to 42.
- Sensor: VCC to 5V, GND, Trig to 2.
- Echo gives 5 V, so: Echo to 1k, 1k to pin 39, and 2k from pin 39 to GND.

### 23. Wire the switch, button and light

- Switch: P+ to one tab, BAT+ to the other. Cover both tabs.
- Button: pin 47 and GND.
- Light: 5V, GND and DIN to pin 38.

### 24. Screw on the face

- Drop a nut into the slot in each upper arm.
- Push the two pegs into the lower arms, tuck the wires in, clear of the wheels, then put in the two screws.

### 25. Put in the cells and the clamp

- Switch off. Use two matching, fully charged cells with undamaged wrap.
- Match + and - to the holder's marks.
- Set the clamp down just in front of the back ears, with its hook in the back end of the left groove.
- Slide it forward over the cells, then put in its one long screw.

### 26. Set the balance point

- Switched off, hold it so that the wheels just touch the table. It should stand straight with almost no push.
- If it wants to fall forward, slide the battery holder back a little, or the other way round.
- It can move about 4 mm each way. Mark where it stands.
- Take off the clamp and take both cells out. Only then tighten the holder's screw, and put tape over its head. Never put a tool between the cells.
- Put the cells and clamp back.

### 27. Fit the bumpers for training

- Switched off. Set the bumpers against the underside, with the two sunk holes over the nuts.
- Two flat-head screws hold them. Their heads must end flush.

### 28. Check it before the first run

- Lean it each way: a bumper should touch at about 12 degrees.
- Turn the wheels by hand. Nothing may rub.
- Switch on. If anything gets hot or smells, switch off and take the cells out.
- Switch off whenever USB is plugged in.
- It needs its program before it can balance.
- Charge the cells in the charger, and don't leave them unattended.
- The program is meant to cut the motors after about a second if a wheel is blocked. Test that first. If it falls or gets stuck and they keep pushing, press Stop at once, since they get hot.
- After a hard fall, take the cells out. Never use or charge one that is dented, torn, hot or swollen.

### 29. Take the bumpers off after training

- Once it balances well, undo the two flat-head screws and lift the bumpers off.
- Without them it can't catch itself or get up. It lands on its printed edges, and you stand it up again.
- Keep them for the next training.
