// How your robot is wired. These match docs/wiring.md. Check every pin against the numbers printed on your SmartElex board.
#pragma once

// Phone: join this Wi-Fi network, then open http://192.168.4.1
#define WIFI_NAME     "BalanceBot"
#define WIFI_PASSWORD "change-this"     // at least 8 characters. Change it before you use the robot

// Motor driver (TB6612FNG)
#define PIN_PWMA 4
#define PIN_AIN1 5
#define PIN_AIN2 6
#define PIN_PWMB 7
#define PIN_BIN1 15
#define PIN_BIN2 16
#define PIN_STBY 17

// Encoders
#define PIN_RIGHT_C1 40
#define PIN_RIGHT_C2 41
#define PIN_LEFT_C1  18
#define PIN_LEFT_C2  21

// Motion sensor (MPU6050)
#define PIN_SDA 8
#define PIN_SCL 9

// Display (0.96 inch, 4 pins, I2C). It has its own two wires, so that drawing never holds up the motion sensor
#define PIN_OLED_SCL 12
#define PIN_OLED_SDA 11
#define OLED_SH1106  0      // most 0.96 inch displays have an SSD1306 chip, so this is 0. If the picture sits 2 dots to the side or shows noise at an edge, use 1 (SH1106)

// Distance sensor, button, light, battery
#define PIN_TRIG    2
#define PIN_ECHO    39      // through the 1k and 2k resistors: the sensor gives 5 V, the ESP32 takes 3.3 V
#define PIN_BUTTON  47
#define PIN_LIGHT   38
#define PIN_BATTERY 1
#define BATTERY_DIVIDER ((100.0f + 33.0f) / 33.0f)

// Directions. Find these with docs/first-run.md. Use 1 or -1
#define MOTOR_LEFT_SIGN    1
#define MOTOR_RIGHT_SIGN   1
#define ENCODER_LEFT_SIGN  1
#define ENCODER_RIGHT_SIGN 1

// Which way the MPU6050 sits. Forward, left and up are each one of its axes: 0 = X, 1 = Y, 2 = Z
#define IMU_FORWARD_AXIS 0
#define IMU_FORWARD_SIGN 1
#define IMU_LEFT_AXIS    1
#define IMU_LEFT_SIGN    1
#define IMU_UP_AXIS      2
#define IMU_UP_SIGN      1

// Power
#define MOTOR_VOLTS   6.0f      // the motors never get more than this on average
#define BATTERY_LOW   6.4f      // two cells at 3.2 V each: the motors stop
#define STOP_DISTANCE 25        // cm: it won't drive forward into something closer than this. It rolls on for about 7 cm
