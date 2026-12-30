// Every number you may want to change by hand. The simulator uses this same file.
#pragma once

constexpr float DT = 0.005f;              // seconds between steps: 200 times a second
constexpr float WHEEL_RADIUS = 0.022f;    // m. Your 44 mm wheel
constexpr float TRACK = 0.0973f;          // m between the middles of the two wheels
constexpr float COUNTS_PER_TURN = 4200.0f; // encoder counts for one turn of the wheel: 28 for each motor turn x 150:1 gearbox. MEASURE YOURS

// Working out the tilt: the gyro does the fast part, the accelerometer slowly corrects it
constexpr float ACC_TRUST = 0.004f;       // while balancing
constexpr float ACC_TRUST_IDLE = 0.05f;   // while standing by
constexpr float SPEED_SMOOTH = 0.15f;     // 1 = no smoothing of the wheel speed

// Driving
constexpr float TOP_SPEED = 0.205f;       // m/s at full power with a little load: 100 rpm motors on 44 mm wheels. It also tells the PID how much power a speed needs
constexpr float MAX_SPEED = 0.08f;        // m/s while balancing. The rest of the motors' speed is needed to catch a fall
constexpr float MAX_ACCEL = 0.12f;        // m/s each second
constexpr float MAX_TURN = 1.0f;          // rad/s
constexpr float TURN_GAIN = 6.0f;         // how hard it holds its direction
constexpr float TURN_LIMIT = 0.30f;       // the most of the motor's power that turning may use

// When to cut the motors
constexpr float STOP_TILT = 0.50f;        // rad (29 degrees): it has fallen
constexpr float STOP_SPEED = 0.35f;       // m/s for STOP_TIME: faster than its motors can go, so something is wrong. When it's picked up, AWAY_SPEED below stops it
constexpr float STOP_TIME = 0.30f;        // s
// Stuck: a wheel gets a lot of power but barely turns, so its motor would get hot.
// The motors then stay off until someone presses Stop and Start again.
constexpr float STUCK_POWER = 0.50f;      // share of the motor's power
constexpr float STUCK_SPEED = 0.02f;      // m/s at the wheel
constexpr float STUCK_TIME = 1.0f;        // s
// Running away: it goes much faster or slower than it was asked to, for example leaning on a paw after a hard knock.
// The motors stay off until Stop and Start here too.
constexpr float AWAY_SPEED = 0.10f;       // m/s of difference. Must stay well below TOP_SPEED - MAX_SPEED, or a weak motor never reaches it
constexpr float AWAY_TIME = 1.00f;        // s. At this motor's top speed it rolls about 20 cm in that time
constexpr float START_TILT = 0.26f;       // rad (15 degrees): it starts again only when held this upright...
constexpr float START_TIME = 0.80f;       // s ...and this long without moving

// Car mode: an ordinary car on two casters. Nothing balances, and each wheel holds its own speed
constexpr float CAR_MAX_SPEED = 0.12f;    // m/s
constexpr float CAR_FULL_SPEED = 0.22f;   // m/s at full power with nothing to push. Only a first guess: the encoders correct it
constexpr float CAR_PUSH = 0.08f;         // extra power to get a wheel going
constexpr float CAR_KP = 3.0f;            // power for each m/s that a wheel is off
constexpr float CAR_KI = 25.0f;           // how fast it adds power when a wheel stays off
constexpr float CAR_TILT = 0.17f;         // rad (10 degrees): past this the motors are off. Without casters it leans 12 degrees on a paw, so it won't drive

// The CNN
// 1 = the PID balances and the CNN learns to improve on it. 0 = the CNN learns everything from nothing.
// Train again after you change either number, or the gains.
constexpr float CNN_BASE = 1.0f;
constexpr float CNN_REACH = 0.5f;         // how much of the motor's power the CNN may add. Use 1 with CNN_BASE 0
