# First run

Do these in order. The motors can start suddenly, so keep fingers, hair and the phone's cable away from the wheels, and work on the floor, not on a table.

## 1. Load the program

1. Take the cells out, or switch the battery off.
2. In `firmware/include/config.h`, change the Wi-Fi password and check the pins against your board.
3. Open the `firmware` folder in VS Code with the PlatformIO extension, plug in USB and press **Upload**.
4. Unplug USB. Now put the cells in and switch on.
5. Keep the robot still for 3 seconds while it measures its gyro.

## 2. Connect your phone

Join the Wi-Fi network **BalanceBot**, then open `http://192.168.4.1`.

## 3. Check the directions

Leave it **stopped** for all of this.

| Do this | It should show | If not, change in `config.h` |
|---|---|---|
| Lean the robot forward (towards its face) | Tilt goes **up** | `IMU_FORWARD_SIGN`, or swap the forward and left axes |
| Hold it upright | Tilt is within about 10 degrees of 0 | `IMU_UP_AXIS` and its sign |
| Lift it, press **Left wheel** | Left wheel rolls forward | `MOTOR_LEFT_SIGN` |
| The same with **Right wheel** | Right wheel rolls forward | `MOTOR_RIGHT_SIGN` |
| Watch Left and Right while each one rolls forward | The distance goes **up** | `ENCODER_LEFT_SIGN`, `ENCODER_RIGHT_SIGN` |

Then lean it forward quickly: the tilt must jump up at once and not dip first. If it dips, change `IMU_LEFT_SIGN`.

**Don't press Start until all of these are right.** With one direction wrong, it drives into the fall at full power.

## 4. Set the balance point

Stopped, hold the robot where it just balances and press **Set balance point**, or hold its button for 3 seconds. Keep it steady for a second. It remembers this.

## 5. Let it balance

1. Fit the training bumpers.
2. Stand it on the floor, press **Start** and hold it upright. It starts by itself after about a second.
3. Keep a hand near it. **Stop** or a short press of its button cuts the motors.

The program is meant to cut the motors when:

- it leans past 29 degrees
- a wheel gets more than half power but barely turns for a second. The display says "Stuck: press Stop". It stays off until you press **Stop**, then **Start**
- it speeds away: for 0.6 s it goes at least 0.4 m/s faster or slower than you asked. The display says "Ran off: press Stop", and it also stays off until **Stop**, then **Start**. It can still roll about 60 cm before it stops
- it's picked up
- the battery is low
- the motion sensor stops answering

Test each of these yourself before you rely on it. **If it falls or gets stuck and the motors keep pushing, press Stop at once.** They get hot.

## 6. Tune it

- Use the **Gains** sliders on the phone. When it's good, copy the numbers into `firmware/lib/brain/gains.h`, so the simulator uses them too.
- After a fall, download the log and run `python replay.py log.csv` to see what happened.
- If the robot behaves differently from the simulator, follow [match-your-robot.md](match-your-robot.md).
