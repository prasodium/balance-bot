# Wiring

Switch off and take the cells out before you change any wire.

These pin numbers were chosen for a common ESP32-S3 board. **I couldn't check them against your SmartElex board**, so compare them with the numbers printed on it. If one is missing, use another free pin and change it in `firmware/include/config.h`.

## Power

| From | To |
|---|---|
| Battery holder + | **3 A fuse**, right at the holder, then protection board `B+` |
| Battery holder - | Protection board `B-` |
| Metal link between the two cells | Protection board `BM`, with a short, fully covered wire |
| Protection board `P+` | Switch, then `BAT+` |
| `BAT+` | Converter `IN+`, driver `VM`, capacitor + |
| Protection board `P-` | `GND` (every GND is joined) |
| Converter `OUT+` (set to 5.0 V first) | ESP32 `5V`, distance sensor `VCC`, light `5V` |
| ESP32 `3V3` | Driver `VCC`, MPU6050 `VCC`, display `VCC`, both encoders' `VCC` |

The holder's wires are live whenever cells are in, even switched off, and the 3 A fuse only protects the red wire after it. Keep the wire before the fuse short and sleeved. Never replace a fuse with plain wire or a bigger one.

The middle wire has no fuse of its own. Keep it short, cover all of it with heat-shrink tube, and never let its bare end touch another wire.

**Display: go by the names printed on its board.** Some 1.3 inch boards have `GND` and `VCC` the other way round, and swapping them can destroy it.

## Motors

Go by the labels on the motor's own board. Never go by wire color.

| Motor label | Right motor | Left motor |
|---|---|---|
| M1 | Driver `AO1`, **through its own resettable fuse** | Driver `BO1`, **through its own resettable fuse** |
| M2 | Driver `AO2` | Driver `BO2` |
| VCC | 3V3 | 3V3 |
| GND | GND | GND |
| C1 | 40 | 18 |
| C2 | 41 | 21 |

## Signals

| ESP32 pin | Goes to |
|---|---|
| 4, 5, 6 | Driver `PWMA`, `AIN1`, `AIN2` |
| 7, 15, 16 | Driver `PWMB`, `BIN1`, `BIN2` |
| 17 | Driver `STBY` |
| 8, 9 | MPU6050 `SDA`, `SCL` |
| 12, 11 | Display `SCL`, `SDA`. It has its own two wires, so that drawing never holds up the motion sensor |
| 2 | Distance sensor `Trig` |
| 39 | Distance sensor `Echo`, **through resistors** (below) |
| 47 | Button, other side to GND |
| 38 | Light `DIN` |
| 1 | Battery level: 100k from `BAT+` to pin 1, 33k from pin 1 to GND |

**The Echo pin gives 5 V and the ESP32 only takes 3.3 V.** Wire Echo to a 1k resistor, the other end of that to pin 39, and a 2k resistor from pin 39 to GND.

Solder a 0.1 uF capacitor across each motor's two power tabs.

**Switch the battery off whenever USB is plugged in.**
