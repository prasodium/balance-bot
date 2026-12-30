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

If the display's picture sits 2 dots to the side or shows noise at the edge, set `OLED_SH1106` to 1 in `firmware/include/config.h` and upload again.

## 5. Let it balance

1. Fit the training bumpers.
2. Stand it on the floor, press **Start** and hold it upright. It starts by itself after about a second.
3. Keep a hand near it. **Stop** or a short press of its button cuts the motors.

The program is meant to cut the motors when:

- it leans past 29 degrees
- a wheel gets more than half power but barely turns for a second. The display says "Stuck: press Stop". It stays off until you press **Stop**, then **Start**
- it speeds away: for 1 s it goes at least 0.1 m/s faster or slower than you asked. The display says "Ran off: press Stop", and it also stays off until **Stop**, then **Start**. It can still roll about 20 cm before it stops
- it's picked up. Its wheels then spin at full speed for about a second first
- the battery is low
- the motion sensor stops answering

Test each of these yourself before you rely on it. **If it falls or gets stuck and the motors keep pushing, press Stop at once.** They get hot.

## 6. Tune it

- Use the **Gains** sliders on the phone. When it's good, copy the numbers into `firmware/lib/brain/gains.h`, so the simulator uses them too.
- After a fall, download the log and run `python replay.py log.csv` to see what happened.
- If the robot behaves differently from the simulator, follow [match-your-robot.md](match-your-robot.md).

## 7. Car mode

Drive her as an ordinary car on two ball casters. She doesn't balance in this mode, so it's also an easy way to test the motors and the phone page first.

1. Press **Stop**, switch the power off and take the paws off. Push a ball caster into the pocket in each paw, ball down, and hold it with its own two small screws from above. Bolt the paws back on and switch her on again. The balls sit about 0.3 mm higher than the wheels, so the wheels always carry her.
2. Put her on the floor and press **Car**. It only changes while she's stopped.
3. Press **Start**. After about a second the display says "Driving", and you can use the drag pad.

She remembers car mode when you switch her off. **Before you balance again, press Stop, take both casters off, then press PID or CNN.** She can't balance with the casters on.

In car mode the program is meant to cut the motors when:

- she tips more than 10 degrees. It also won't start past that, so without casters she shouldn't drive off while lying on a paw. If it keeps saying "Stand it level", check the casters and the floor
- a wheel gets more than half power but barely turns for a second
- a wheel goes at least 0.1 m/s faster or slower than you asked for 1 s
- the battery is low, or the motion sensor stops answering

She also stops driving when the phone loses its connection, or when something is close in front. She doesn't look behind or down, so keep her away from stairs and table edges.

If a direction is wrong, press **Stop** and go back to [the direction checks](#3-check-the-directions). With an encoder direction wrong, car mode also speeds up to full power until the program cuts it.
