# Make the simulator match your real robot

The simulator is only as good as its figures. These come from the 3D design and typical part data. When your robot is built, correct them in `simulator/robot.json`, then tune and train again.

| Measure | How | Where |
|---|---|---|
| **Weight** | Weigh it without its wheels | `mass_g` |
| **Balance point** | Lay it across a pencil and find where it balances. Measure from the wheel's floor side up to there | last number of `balance_point_mm` |
| **Motor speed** | Run a motor at 6 V with the wheel in the air and count its turns with the encoder | `no_load_rpm` |
| **Motor strength** | Wrap a string round the wheel and find the weight in grams that just stops it at 6 V, for a second at most. Multiply by 2.1 (the wheel's radius in cm) | `stall_torque_gcm` |
| **Encoder** | Turn a wheel ten full turns by hand and divide the counts by ten | `encoder_counts_per_wheel_turn` **and** `COUNTS_PER_TURN` in `firmware/lib/brain/settings.h` |

If you measure without bumpers, fill in `body_without_bumpers` and set `"fitted": false`.

## Part sizes still to measure

The 3D design uses estimates for these. Measure your real parts before printing.

| Part | Measure | Used now |
|---|---|---|
| ESP32-S3 board | Length, width, distance between pin rows | 70 x 28, 25.4 mm |
| Perfboard | Thickness, corner holes | 1.6, 66 x 46.4 mm |
| Display | Hole spacing | 23.5 x 23.8 mm |
| Battery holder | Length, width, wall height, screw hole | 77 mm long, 19 mm high |
| MPU6050 | Length, width | 21 x 16 mm |
| Motor driver | Length, width | see `design/source/driver.part.txt` |
| Buck converter, protection board | Length, width | see `design/source` |
| HC-SR04 | Hole spacing | see `design/source/sensor.part.txt` |
