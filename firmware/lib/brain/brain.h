// The robot's brain: raw sensor readings in, motor commands out.
// The ESP32 and the simulator both run this code, so what you change here changes both.
// It knows nothing about pins, Wi-Fi or Arduino. Those live in src/main.cpp.
//
// Signs: leaning forward, rolling forward and turning left are positive.
#pragma once
#include "settings.h"

struct Readings {
  float gyro;            // rad/s, speed of leaning forward
  float acc_x, acc_z;    // m/s2, forward and up along the robot's own body
  float enc_left, enc_right;  // encoder counts since switch-on
};

struct Gains { float kp, ki, kd, k_pos, k_speed; };
struct Motors { float left, right; };    // -1 to 1, where 1 means 6 V on average

enum Mode { MODE_PID = 0, MODE_CNN = 1, MODE_CAR = 2 };     // MODE_CAR: an ordinary car on two casters, no balancing

struct Brain {
  // Set from outside
  Gains gains;
  int mode;
  bool armed;            // false: the motors stay off
  float zero;            // the reading at which the robot really balances, from the calibration, in rad
  float drive, turn;     // what the phone asks for: m/s and rad/s

  // What it works out
  bool running;
  bool stuck;            // cut off because a wheel was blocked or it ran away. Only armed = false clears it
  bool away;             // the reason was running away
  float tilt, rate;      // rad, rad/s
  float pos, speed;      // m, m/s over the floor
  float heading;         // m, how far the right wheel is ahead of the left
  float goal_pos, goal_speed, goal_heading;
  float trim;            // rad, slow correction that stops it drifting
  float command;         // the last balance command, -1 to 1

  // Memory
  bool fresh, cold;      // take the next reading as its spot; as its tilt
  float home, home_heading, timer;
  float last_left, last_right, wheel_left, wheel_right;     // encoder counts, and each wheel's own speed in m/s
  float stuck_left, stuck_right;                            // s that each wheel has been blocked
  float away_time;       // s that it has been running away
  float car_left, car_right;                                // car: the extra power each wheel has needed so far
  float hist[5][16];     // what the CNN sees: 5 signals, last 16 readings
};

void brain_init(Brain &b);                               // once, at switch-on
void brain_reset(Brain &b);                              // forget the past, start from here
bool brain_set_mode(Brain &b, int mode);                 // false: refused. It must be stopped to change between balancing and car
Motors brain_step(Brain &b, const Readings &r);          // call every DT seconds

// The three parts of brain_step, which the trainer calls one by one
void brain_sense(Brain &b, const Readings &r);
float brain_think(const Brain &b);                       // PID or CNN: the balance command
float brain_mix(const Brain &b, float cnn);              // adds the CNN's answer to the PID's
Motors brain_act(Brain &b, float command);
