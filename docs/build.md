# Building it

This is the **Build it** tab of the [3D design](https://claude.ai/artifact/2vArvksj3PrHPGjsEa8Tik), written out. The tab shows a picture of each step.

> **Draft.** Nobody has built or tested this robot yet, and some part sizes are estimates. Have someone qualified check the design, above all the battery wiring, before you use it.

## Before you start

### Measure your real boards first

- Shops sell slightly different versions, so measure before you print:
- Wheel, inner side: from its edge down to the face of the hub. The model has 4 mm.
- Motor shaft: how far it stands out. The model has 10 mm.
- Battery holder: 77 mm x 41 mm.
- Display board: 27.8 mm x 28.2 mm. Distance sensor board: 45.5 mm x 20.5 mm.
- Perfboard: 70 mm x 50 mm, 1.6 mm thick.
- ESP32 pin rows: 25.4 mm apart.
- If one differs, change that size in the model or ask for it, then print.

## Steps

### 1. Put a fuse in the holder's red wire

- Do this first, with no cells in the holder.
- The 3 A fuse goes in the red (+) wire, as close to the holder as you can.
- Hold its leg with pliers while you solder, so its body stays cool.
- Cover the fuse and its joints with heat-shrink tube.
- Meter on beep: the fuse must beep from end to end.
- Never replace it with plain wire or a bigger fuse. If it blows, take the cells out and find out why.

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

- Its small chip goes exactly in the middle between both wheels: halfway along the board, under the middle of the ESP32.
- Its pins hold one edge, soldered underneath. Foam tape or a glued spacer holds the other.
- It must sit square to the board and not rock, since it feels the lean.

### 5. Solder the driver, converter, capacitor and motor fuses

- Motor driver on the right, converter on the left.
- The capacitor lies flat near the front right corner. Its striped leg is minus.
- The two resettable fuses stand in the front left corner, one for each motor. Leave air around them and keep wires and plastic off them, since a tripped one gets hot enough to burn you.
- They should hold 0.2 A and trip at 0.4 A. If your motor's label or a test shows it draws under 0.4 A when blocked, use a smaller one.
- Clip all legs under the board to less than 1.5 mm, and keep them off the four bolt ends below.

### 6. Fit the protection board

- It stands on its long edge at the back. Glue it there, with its bare side toward the back and tape over it.
- Leave the cells out.
- Holder red (+), after its 3 A fuse, to B+. Holder black (-) to B-.
- The middle wire, from the metal link that joins the two cells, to BM.
- The middle wire has no fuse of its own. Keep it short, cover all of it with heat-shrink tube, and never let its bare end touch another wire.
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
- Each motor gets its own resettable fuse in its M1 wire:
- Right motor: AO1 to the first fuse, then on to M1. M2 to AO2.
- Left motor: BO1 to the second fuse, then on to M1. M2 to BO2.
- Never join the two ends of a fuse together.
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

- Color the sunken letters 2mi on the back with a fine black permanent marker or black paint, and let it dry.
- Then the nuts: four in the hex seats of the lower floor, two in the side bosses at the top.
- Hold each with a tiny dab of glue around its edge.
- Lay a strip of tape over the four lower nuts, so no solder joint can touch them.

### 12. Put two nuts in the cradle

- Push one into each slot from the wheel side, at opposite corners, with a dab of glue.
- The training paws screw into them.

### 13. Lay the motors in the cradle

- First solder a 0.1 uF capacitor across each motor's two power tabs.
- The encoder boards point to the back, through the opening.
- Each gearbox drops into its sleeve: the lip is in front of it and the step is behind it, so it can't slide either way. The shaft sits in the lip's slot.
- It should be snug. If it is too tight, sand the sleeve a little. Never force the motor.
- The black discs spin, so they mustn't touch each other or any wire.

### 14. Screw the cradle under the frame

- Plug each motor into its own lead first. Bring the wires up through the frame's open back.
- Four bolts from below. Tighten them a little at a time, corner to corner, until the motors can't twist.
- There should still be a hair's gap between cradle and frame.

### 15. Push the wheels onto the motors

- Line up the flat of the shaft with the flat in the hub.
- Push both wheels at the same time, one in each palm, so the motors aren't pushed sideways.
- The sleeve round each gearbox goes a little way into the wheel. That is how the short shaft reaches.
- Stop when the shaft is about 7.5 mm inside the hub. The wheel must not touch the sleeve. Spin it to check.

### 16. Click in the power switch

- It goes in from the back and clicks into the strip. Put its wires through the hole first.

### 17. Slide the board in

- From the front, with its ends in the rails, like a drawer, until it stops at the back.
- Bring the motor wires up behind it.

### 18. Wire the switch

- P+ to one tab, BAT+ to the other. Cover both tabs with heat-shrink tube.

### 19. Fit the display and sensor in the face

- Unsolder both boards' bent pins first, or solder the wires straight to them.
- Display first, pins up. Lay its glass in the pocket, about 1.5 mm high, then slide it down behind the two hooks.
- Sensor: push its two round eyes into the holes from behind.

### 20. Add the glasses and board clips

- One bolt on each side goes through the glasses, the face and a clip. The nut sits in the clip.
- The two clips mirror each other. Their long fingers point to the middle, longer end up, over the sensor.
- Tighten gently, since the display's glass cracks easily.

### 21. Add the button and light

- Take the button's nut off, push it in from the front and put the nut on behind.
- Glue the light behind its hole, facing out.

### 22. Wire the display and sensor

- Solder straight to the pins.
- Display: GND, VCC to 3V3, SCL to 12, SDA to 11. Go by the names printed on yours, since some boards swap GND and VCC.
- Sensor: VCC to 5V, GND, Trig to 2.
- Echo gives 5 V, so: Echo to 1k, 1k to pin 39, and 2k from pin 39 to GND.

### 23. Wire the button and light

- Button: pin 47 and GND.
- Light: 5V, GND and DIN to pin 38.

### 24. Plug in the ESP32

- From the front, above its sockets, with the USB ports to the right seen from the front.
- Check that every pin is in its own hole before you press. Reach in from the front and through the side windows.

### 25. Set the battery holder on top

- It drops between the low ribs. The headband and a strap hold it down later, so it needs no screw.
- First smooth the edges of the four wire notches with fine sandpaper.
- Lay each wire in a notch, then through the nearest outer opening. The notches are 8 mm wide and 2.6 mm deep, and there is 2.5 mm of room at each end.
- Every wire must slide freely when you pull it gently. No wire may lie under the holder outside a notch, or run through the middle, where the strap goes. If your holder's wires come out elsewhere, stop and ask for the notches to be moved.
- Tie the fuse under the upper floor with cable ties. Keep the wire between holder and fuse short.
- The holder's wires are live whenever cells are in, even switched off, and the fuse only protects the red wire after it. Sleeve them in heat-shrink tube and tie them clear of every bolt end and edge.

### 26. Screw on the face

- Drop a nut into the slot behind each upper corner.
- Tuck the wires in, clear of the wheels. Push the face's ledges over the front edge of the lower floor, then put in the two bolts.

### 27. Put in the cells, the headband and the strap

- Switch off. Use two matching, fully charged cells with undamaged wrap.
- Match + and - to the holder's marks. Before you switch on, check with a meter that + and - are the right way round.
- Put a strip of thin foam tape under the headband, so it presses lightly on the cells.
- Two bolts hold it, ears to the front.
- Then wrap the strap over the headband and through the two middle slots, under the upper floor. Pull it snug and press it onto itself on top. No wire may be under it.
- It is meant to hold the cells if a bolt or a side breaks, so put it back every time you charge the cells.

### 28. Clip on the bow

- The white bow pushes onto the top of either ear, from the front.
- Hold it by the middle, and pull it straight off.

### 29. For a normal car: put the casters in the paws

- Skip this step if she is going to balance. Come back to it any time with the power off and the paws off the robot.
- Push a ball caster up into the pocket at the front of the paws, and one at the back, ball down. Each must sit flat against the top of its pocket.
- Hold each one with its own two small screws, from above. An M3 x 8 mm bolt is too short to reach a nut through a caster.
- Measure your casters before you print the paws. The pockets are for casters 15 mm tall.
- Once the paws are on, stand it on a flat table. Both wheels must press on the table. The balls sit almost level with them, about 0.3 mm higher, so only one ball may touch at a time.
- If it rocks too much, put a layer of thin card between a caster and its pocket. If the wheels slip or hang in the air, take the card out, or sand the top of the pocket a little.
- To drive, press Stop and Car on the phone page, stand it on the floor and press Start. It can't balance with the casters on. Before you balance again, press Stop, take the casters off, then press PID or CNN.

### 30. Fit the paws

- For training, leave the casters out of them.
- Switched off. Hold the paws flat against the underside and put in the two bolts.

### 31. Check it before the first run

- Without the casters, lean it each way: a paw should touch at about 12 degrees.
- Turn the wheels by hand. Nothing may rub.
- Switch on. If anything gets hot or smells, switch off and take the cells out.
- Switch off whenever USB is plugged in.
- It needs its program before it can balance.
- Charge the cells in the charger, and don't leave them unattended.
- Before you switch on, meter on ohms with the cells out: each resettable fuse reads a few ohms.
- The program is meant to cut the motors after about a second if a wheel is blocked. Test that first. If it falls or gets stuck and they keep pushing, press Stop at once, since they get hot. The resettable fuses are only a backup and take time to act. After one trips, switch off and let it cool for a few minutes.
- Use it on the floor only. The thin frame may break if it falls off a table.
- The bow is small enough to choke on, so it's not a toy for children under 3.
- After a hard fall, take the cells out. Never use or charge one that is dented, torn, hot or swollen.

### 32. Take the paws off after training

- Once it balances well, undo the two bolts and lift the paws off.
- Without them it can't catch itself or get up. It lands on its printed edges, and you stand it up again.
- Keep them for the next training.
