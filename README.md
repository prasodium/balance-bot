# Balance bot

A small two-wheel robot that balances itself, with an ESP32-S3, two N20 encoder motors and an MPU6050. A PID controller balances it, and a small neural network (CNN, 953 numbers) learns in simulation to do better.

![The robot](design/pictures/robot.png)

> **Status: in progress.** The robot hasn't been built. The 3D files are drafts, so don't print them yet (see [design/README.md](design/README.md)).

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
python play.py
```

On a Mac, use `mjpython play.py`. The first start can take a minute or two, because it compiles the robot's code.

![The simulator window](docs/simulator.png)

## Change the code and watch

1. Leave `play.py` running.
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
| `design/` | 3D files: STL, 3MF, STEP, source |
| `docs/` | [Parts](docs/parts.md), [wiring](docs/wiring.md), [building](docs/build.md), [first run](docs/first-run.md), [matching the real robot](docs/match-your-robot.md) |

## Results so far

How many of 300 simulated robots, each a little different, stayed balanced. A robot lying on its bumper doesn't count. "Within" is how close to their spot 9 out of 10 of the balancing robots stayed.

| Test, with bumpers | PID | CNN |
|---|---|---|
| Stand still for 10 s | 300, within 5 cm | 300, within 27 cm |
| Get up from a bumper | 300, within 5 cm | 300, within 19 cm |
| Recover from a 0.2 m/s knock | 300, within 6 cm | 300, within 22 cm |
| Recover from a 0.4 m/s knock | 224, within 9 cm | 292, within 21 cm |
| Drive at 0.25 m/s | 289, within 10 cm | 293, within 5 cm |

| Test, without bumpers | PID | CNN |
|---|---|---|
| Stand still for 10 s | 300, within 5 cm | 300, within 29 cm |
| Let go while leaning 6 degrees | 300, within 4 cm | 300, within 20 cm |
| Recover from a 0.2 m/s knock | 300, within 7 cm | 299, within 21 cm |
| Recover from a 0.4 m/s knock | 300, within 8 cm | 263, within 21 cm |
| Drive at 0.25 m/s | 300, within 18 cm | 277, within 3 cm |

With bumpers, the CNN recovers better from hard knocks. The PID stands stiller, and is more reliable without bumpers. The firmware compiles for the ESP32-S3, but it hasn't run on a real robot.

## How real is the simulator?

It gives the brain the same raw readings the real sensors give: noisy gyro and accelerometer, whole encoder counts and a slightly wrong balance point. Each simulated robot also differs a little in weight, motor strength, friction, battery, gear play and delay, so the code can't rely on perfect parts.

It still isn't your robot. Its weight comes from the 3D design, and its motor figures are typical ones, not yours. Expect to correct [a few figures](docs/match-your-robot.md) and tune again. It doesn't simulate Wi-Fi, the display, the distance sensor or the program in `main.cpp`.
