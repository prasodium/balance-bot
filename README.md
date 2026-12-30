# Balance bot

A small two-wheel robot that balances itself, with an ESP32-S3, two N20 encoder motors and an MPU6050. A PID controller balances it, and a small neural network (CNN, 953 numbers) learns in simulation to do better.

**See her in 3D and take her apart: https://prasodium.github.io/balance-bot-site/**

![The robot](design/pictures/robot.png)

> **Status: draft.** Nobody has built this robot yet. The 3D files, building guide, program and simulator all use the same newest design: black and white, with paws, a bow, a 1.3 inch display and 44 mm wheels. Measure your own parts before you print (see [design/README.md](design/README.md)), and have someone qualified check the design, above all the battery wiring, before you use it.

## One code, two places

`firmware/lib/brain` is the robot's brain: sensor readings go in, motor commands come out. The **ESP32** runs it, and the **simulator** runs exactly the same file. Change it once and you see the result on your screen before it touches the robot.

```
                 firmware/lib/brain
              brain.cpp  settings.h  gains.h
                 /                    \
     simulator/play.py            firmware/src/main.cpp
   simulated sensors, motors       real sensors, motors
```

## Start the simulator

You need Python 3.10 or newer, on Windows, Mac or Linux. No graphics card is needed.

```bash
cd simulator
```

```bash
python -m pip install -r requirements.txt
```

```bash
python tryit.py
```

Your browser opens a page where you can switch the robot on, push it, and drive it. The first start can take a minute or two, because it compiles the robot's code. It runs only on your computer. Stop it with Ctrl+C.

![The Try it page](docs/try-it.png)

| Scene | What happens |
|---|---|
| Learn to balance | It starts leaning on a paw. Switch it on: it tries, fails and tries again until it balances. Then nudge or shove it. This is a demonstration that makes the gains stronger with each try. `train.py` does the real learning |
| Drive by phone | Hold the buttons or the arrow keys. It should stop before it reaches the teddy |
| Drive by phone, with **Car** pressed | An ordinary car: two ball casters hold it up, and nothing balances |

You can also switch between PID and CNN, take the paws off, or get a new robot with slightly different parts.

## The engineer's window

This one has sliders for the PID gains.

```bash
python play.py
```

On a Mac, use `mjpython play.py`.

![The simulator window](docs/simulator.png)

## Change the code and watch

1. Leave `tryit.py` or `play.py` running.
2. Open `firmware/lib/brain/brain.cpp` or `settings.h` and change something. A good first try: in `pid()`, put `0 *` in front of `g.kd`.
3. Save. Within a second or two the simulated robot runs your new code. If your change has a mistake in it, the terminal shows it and the old code keeps running.

| Key | Action |
|---|---|
| Up / Down, Left / Right | Drive, turn |
| Space | Stop |
| P / O | Push from behind / from the front |
| R / B | Restart upright / on a bumper |
| N | A new robot with slightly different parts |

The sliders under **Control**, on the right, change the PID gains. They're saved to `gains.h` when you close the window.

| Slider | What it does | Too low | Too high |
|---|---|---|---|
| `Kp` | Pushes back when it leans | Falls slowly | Shakes fast |
| `Kd` | Calms quick movement | Rocks back and forth | Buzzes |
| `K_speed` | Stops it running away | Rolls off | Jerky |
| `K_pos` | Brings it back to its spot | Wanders | Slow swaying |
| `Ki` | Slowly corrects drifting | Rolls away one way | Slow swaying |

## Tune, train, test, upload

| Step | Command (in `simulator`) | Result |
|---|---|---|
| Find good gains | `python tune.py` | `gains.h` |
| Train the CNN | `python train.py --minutes 15` | `cnn_policy.h` |
| Watch the CNN | `python play.py cnn` | |
| Report card, 300 different robots | `python test.py pid` or `python test.py cnn` | |
| Check that everything fits together | `python check.py` | |
| Upload to the robot | PlatformIO, in `firmware` | See [docs/first-run.md](docs/first-run.md) |
| Replay a log from the real robot | `python replay.py log.csv` | `replay.png` |

Train again after you change the gains, `settings.h` or `robot.json`.

By default the PID balances and the CNN learns to improve on it. To make the CNN learn everything from nothing, set `CNN_BASE` to 0 and `CNN_REACH` to 1 in `settings.h`, then train for longer.

## Folders

| Folder | What's in it |
|---|---|
| `firmware/` | The robot's program: `lib/brain` (balancing), `src` (sensors, motors, phone page), `include/config.h` (pins) |
| `simulator/` | Physics, training and tests. `robot.json` holds the robot's weight, motors and sizes |
| `design/` | 3D files: `print/plates` (ready for a Bambu Lab A1 mini), `print/stl`, `cad` (STEP), `source`, `pictures` |
| `docs/` | [Parts](docs/parts.md), [wiring](docs/wiring.md), [building](docs/build.md), [first run](docs/first-run.md), [matching the real robot](docs/match-your-robot.md) |

## Results so far

How many of 300 simulated robots, each a little different, stayed balanced. A robot lying on its bumper doesn't count. "Within" is how close to their spot 9 out of 10 of the balancing robots stayed.

| Test, with paws (bumpers) | PID | CNN |
|---|---|---|
| Stand still for 10 s | 300, within 4 cm | 300, within 24 cm |
| Get up from a paw | 300, within 4 cm | 300, within 14 cm |
| Recover from a 0.2 m/s knock | 295, within 6 cm | 300, within 15 cm |
| Recover from a 0.4 m/s knock | 149, within 8 cm | 275, within 15 cm |
| Drive at 0.25 m/s | 276, within 17 cm | 295, within 5 cm |

| Test, without paws | PID | CNN |
|---|---|---|
| Stand still for 10 s | 300, within 4 cm | 300, within 23 cm |
| Let go while leaning 6 degrees | 300, within 4 cm | 300, within 15 cm |
| Recover from a 0.2 m/s knock | 300, within 6 cm | 300, within 15 cm |
| Recover from a 0.4 m/s knock | 300, within 7 cm | 290, within 15 cm |
| Drive at 0.25 m/s | 300, within 21 cm | 299, within 5 cm |

The CNN drives better and, with paws, recovers better from hard knocks. The PID stands closer to its spot.

**Runaway cutoff:** after a hard knock with the paws on, the robot can end up leaning on a paw and speeding away. The program now cuts the motors after 0.6 s of that. In simulation this stopped every runaway, within about 60 cm, and hardly changed the results above. It hasn't been tested on a real robot, so keep a hand near the switch and test on the floor.

These are for the newest design: 44 mm wheels and the 1.3 inch display. The CNN was trained before those two changes and still does well, so it has not been trained again.

## Car mode

With two ball casters screwed into the paws, she can also drive as an ordinary car. Press **Car** on the phone page. She doesn't balance then: the casters hold her up, and each wheel keeps the speed you ask for. [How to use it](docs/first-run.md#7-car-mode).

| Test, 60 simulated robots on casters | Result |
|---|---|
| Stand still | moved less than 1 cm |
| Drive at 0.25 m/s | all kept their speed, at most 3 degrees off course |
| Turn on the spot | all turned, some slowly in the first second |
| Block a wheel | motors cut after 1.2 s |

How well a real caster slides is a guess in the simulator, so expect some difference.

The firmware compiles for the ESP32-S3, but it hasn't run on a real robot.

## How real is the simulator?

It gives the brain the same raw readings the real sensors give: noisy gyro and accelerometer, whole encoder counts and a slightly wrong balance point. Each simulated robot also differs a little in weight, motor strength, friction, battery, gear play and delay, so the code can't rely on perfect parts.

It still isn't your robot. Its weight comes from the 3D design, and its motor figures are typical ones, not yours. Expect to correct [a few figures](docs/match-your-robot.md) and tune again. It doesn't simulate Wi-Fi, the display or the program in `main.cpp`. The page in `tryit.py` imitates the distance sensor in a simple way.

## License

Open source under the [MIT license](LICENSE): the 3D files, wiring, program, simulator and guides. You can use, change, share and sell them, as long as you keep the copyright and license text with them. They come with no warranty.

three.js in `simulator/web/` is by its own authors, under [its own MIT license](simulator/web/three-LICENSE.txt).
