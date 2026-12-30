// Every number you may want to change by hand. The simulator uses this same file.
#pragma once

constexpr float DT = 0.005f;              // seconds between steps: 200 times a second
constexpr float WHEEL_RADIUS = 0.022f;    // m. Your 44 mm wheel
constexpr float TRACK = 0.0973f;          // m between the middles of the two wheels
constexpr float COUNTS_PER_TURN = 840.0f; // encoder counts for one turn of the wheel. MEASURE YOURS

// Working out the tilt: the gyro does the fast part, the accelerometer slowly corrects it
constexpr float ACC_TRUST = 0.004f;       // while balancing
constexpr float ACC_TRUST_IDLE = 0.05f;   // while standing by
constexpr float SPEED_SMOOTH = 0.15f;     // 1 = no smoothing of the wheel speed

// Driving
constexpr float MAX_SPEED = 0.40f;        // m/s
constexpr float MAX_ACCEL = 0.60f;        // m/s each second
constexpr float MAX_TURN = 2.0f;          // rad/s
constexpr float TURN_GAIN = 6.0f;         // how hard it holds its direction
constexpr float TURN_LIMIT = 0.30f;       // the most of the motor's power that turning may use

// When to cut the motors
constexpr float STOP_TILT = 0.50f;        // rad (29 degrees): it has fallen
constexpr float STOP_SPEED = 0.90f;       // m/s for STOP_TIME: it was probably picked up
constexpr float STOP_TIME = 0.30f;        // s
// Stuck: a wheel gets a lot of power but barely turns, so its motor would get hot.
// The motors then stay off until someone presses Stop and Start again.
constexpr float STUCK_POWER = 0.50f;      // share of the motor's power
constexpr float STUCK_SPEED = 0.03f;      // m/s at the wheel
constexpr float STUCK_TIME = 1.0f;        // s
// Running away: it goes much faster or slower than it was asked to, for example leaning on a paw after a hard knock.
// The motors stay off until Stop and Start here too.
constexpr float AWAY_SPEED = 0.40f;       // m/s of difference
constexpr float AWAY_TIME = 0.60f;        // s. In simulation, robots that recover need up to 0.55
constexpr float START_TILT = 0.26f;       // rad (15 degrees): it starts again only when held this upright...
constexpr float START_TIME = 0.80f;       // s ...and this long without moving

// Car mode: an ordinary car on two casters. Nothing balances, and each wheel holds its own speed
constexpr float CAR_FULL_SPEED = 1.10f;   // m/s at full power with nothing to push. Only a first guess: the encoders correct it
constexpr float CAR_PUSH = 0.12f;         // extra power to get a wheel going
constexpr float CAR_KP = 0.8f;            // power for each m/s that a wheel is off
constexpr float CAR_KI = 8.0f;            // how fast it adds power when a wheel stays off
constexpr float CAR_TILT = 0.17f;         // rad (10 degrees): past this the motors are off. Without casters it leans 12 degrees on a paw, so it won't drive

// The CNN
// 1 = the PID balances and the CNN learns to improve on it. 0 = the CNN learns everything from nothing.
// Train again after you change either number, or the gains.
constexpr float CNN_BASE = 1.0f;
constexpr float CNN_REACH = 0.5f;         // how much of the motor's power the CNN may add. Use 1 with CNN_BASE 0
