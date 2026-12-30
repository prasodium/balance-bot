# Parts

## Electronics

| Part | Count | Note |
|---|---|---|
| SmartElex ESP32-S3 development board | 1 | Pin rows 25.4 mm apart in the design. Measure yours |
| N20 gear motor with encoder, 6 V, about 500 rpm | 2 | Board labels M1, GND, C1, C2, VCC, M2 |
| Wheel, 44 mm x 18 mm, D-shaped hole | 2 | |
| MPU6050 module (GY-521) | 1 | Sits exactly between the wheels |
| TB6612FNG motor driver | 1 | You wrote "tb6601". Check that yours says TB6612 |
| 1.3 inch OLED, 128x64, 4 pins (I2C) | 1 | Board 35.4 x 33.5 mm. Usually an SH1106 chip |
| HC-SR04 distance sensor | 1 | Her eyes |
| Single-sided perfboard, 5 x 7 cm | 1 | Used whole, not cut |
| 18650 cell, same type, from a known brand | 2 | Together about 8.4 V when full |
| Holder for two 18650 cells side by side | 1 | |
| **3 A slow-blow fuse** with wire ends, 125 V | 1 | In the holder's red wire. For example Littelfuse 0473003 |
| **0.5 A slow-blow fuse** with wire ends, 125 V | 1 | In the holder's middle wire. For example Littelfuse 0473.500 |
| **Resettable fuse**, holds 0.2 A, trips at 0.4 A | 2 | One in each motor's M1 wire |
| 2S protection board | 1 | |
| Buck converter (MP1584EN), set to 5.0 V | 1 | |
| KCD11 rocker switch, 10 x 15 mm, 3 A | 1 | |
| 7 mm push button | 1 | |
| WS2812B light on a 10 mm round board | 1 | |
| 470 uF capacitor, 16 V, 8 mm wide | 1 | On the motor supply |
| 0.1 uF ceramic capacitor | 2 | One on each motor |
| Resistors 1k, 2k, 33k, 100k | 1 each | |
| Pin sockets, 2.54 mm | 2 | For the ESP32 |
| Hook-and-loop strap, 12 mm wide, about 20 cm | 1 | Second hold on the cells |
| Mini ball caster, 15 mm tall, 22 mm wide, screws 15 mm apart | 2 | Only for car mode, with their own small screws |
| Wire, heat-shrink, foam tape, small cable ties | | |
| 18650 charger, 2 slots | 1 | Charge the cells outside the robot |

## Screws

Every screw in the body is the same.

| Screw | Count |
|---|---|
| M3 x 8 bolt | 12 |
| M3 nut | 12 |

| Where | Bolts |
|---|---|
| Motor cradle to the frame | 4 |
| Face plate to the frame | 2 |
| Glasses, face and board clips together | 2 |
| Headband over the cells | 2 |
| Training paws | 2 |

## Printed parts (PETG)

White: frame, face plate, motor cradle, bow. Black: headband with ears, paws, glasses, two board clips. About 108 g of filament in all. See [the print guide](../design/README.md).
