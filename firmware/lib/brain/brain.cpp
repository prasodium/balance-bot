#include "brain.h"
#include <math.h>
#include <string.h>
#include "cnn_policy.h"
#include "gains.h"

static inline float limit(float v, float m) { return v > m ? m : (v < -m ? -m : v); }

void brain_init(Brain &b) {
  memset(&b, 0, sizeof b);
  b.gains = {GAIN_KP, GAIN_KI, GAIN_KD, GAIN_K_POS, GAIN_K_SPEED};
  b.cold = true;
  brain_reset(b);
}

void brain_reset(Brain &b) {
  b.running = false; b.fresh = true; b.timer = 0;
  b.trim = b.command = b.goal_speed = 0;
  b.wheel_left = b.wheel_right = b.stuck_left = b.stuck_right = b.away_time = 0;
  memset(b.hist, 0, sizeof b.hist);
}

// 1. Turn raw readings into tilt, speed and position
void brain_sense(Brain &b, const Readings &r) {
  // Tilt
  float acc_tilt = atan2f(-r.acc_x, r.acc_z) - b.zero;
  float g = sqrtf(r.acc_x * r.acc_x + r.acc_z * r.acc_z) / 9.81f;
  float trust = fabsf(g - 1) < 0.3f ? (b.running ? ACC_TRUST : ACC_TRUST_IDLE) : 0;   // ignore it during knocks
  float t = b.tilt + r.gyro * DT;
  b.tilt = b.cold ? acc_tilt : t + trust * (acc_tilt - t);
  b.cold = false;
  b.rate = r.gyro;

  // Distance. The motors turn with the body, so the tilt is added to what the encoders say
  const float k = 6.2831853f / COUNTS_PER_TURN;
  float rolled = ((r.enc_left + r.enc_right) * 0.5f * k + b.tilt) * WHEEL_RADIUS;
  float ahead = (r.enc_right - r.enc_left) * k * WHEEL_RADIUS;
  if (b.fresh) {
    b.home = rolled; b.home_heading = ahead;
    b.pos = b.speed = b.goal_pos = b.goal_speed = b.goal_heading = 0; b.trim = 0;
    b.last_left = r.enc_left; b.last_right = r.enc_right;
    b.fresh = false;
  }
  b.wheel_left += SPEED_SMOOTH * ((r.enc_left - b.last_left) * k * WHEEL_RADIUS / DT - b.wheel_left); b.last_left = r.enc_left;
  b.wheel_right += SPEED_SMOOTH * ((r.enc_right - b.last_right) * k * WHEEL_RADIUS / DT - b.wheel_right); b.last_right = r.enc_right;
  float pos = rolled - b.home;
  b.speed += SPEED_SMOOTH * ((pos - b.pos) / DT - b.speed);
  b.pos = pos;
  b.heading = ahead - b.home_heading;

  // Where it should be by now
  float want = limit(b.drive, MAX_SPEED);
  b.goal_speed += limit(want - b.goal_speed, MAX_ACCEL * DT);
  b.goal_pos += b.goal_speed * DT;
  b.goal_pos = b.pos + limit(b.goal_pos - b.pos, 0.30f);        // don't wind up when it's held or blocked
  b.goal_heading += limit(b.turn, MAX_TURN) * TRACK * DT;
  b.goal_heading = b.heading + limit(b.goal_heading - b.heading, 0.05f);

  // If it keeps drifting one way, its idea of upright is a little off: shift it slowly
  float err = b.pos - b.goal_pos;
  b.trim = limit(b.trim + b.gains.ki * err * DT, 0.06f);

  // The CNN's memory
  const float now[5] = {(b.tilt + b.trim) / 0.15f, b.rate / 2.5f, err / 0.15f, (b.speed - b.goal_speed) / 0.5f, b.command};
  for (int c = 0; c < 5; c++) {
    memmove(&b.hist[c][0], &b.hist[c][1], 15 * sizeof(float));
    b.hist[c][15] = limit(now[c], 3.0f);
  }
}

// 2. Decide how hard to drive. This is the part to experiment with
static float pid(const Brain &b) {
  const Gains &g = b.gains;
  float u = g.kp * (b.tilt + b.trim)                        // lean: drive under the fall
          + g.kd * b.rate                                   // calm quick movement
          + g.k_pos * limit(b.pos - b.goal_pos, 0.15f)      // go back to its spot
          + g.k_speed * (b.speed - b.goal_speed);           // don't run away
  return limit(u, 1);
}

float brain_mix(const Brain &b, float cnn) { return limit(CNN_BASE * pid(b) + CNN_REACH * cnn, 1); }

float brain_think(const Brain &b) { return b.mode == MODE_CNN ? brain_mix(b, cnn_forward(b.hist)) : pid(b); }

// Counts up while something is wrong and down while it isn't, so short jerks don't hide it
static bool lasts(float &timer, bool wrong, float time) {
  timer = wrong ? timer + DT : (timer > DT ? timer - DT : 0);
  return timer > time;
}
static bool blocked(float &timer, float power, float speed) {
  return lasts(timer, fabsf(power) > STUCK_POWER && fabsf(speed) < STUCK_SPEED, STUCK_TIME);
}

// 3. Share it between the wheels, and cut the motors when it has fallen, is stuck, runs away or was picked up
Motors brain_act(Brain &b, float command) {
  bool upright = fabsf(b.tilt) < START_TILT && fabsf(b.rate) < 0.5f;
  if (b.running) {
    b.timer = fabsf(b.speed) > STOP_SPEED ? b.timer + DT : 0;
    if (!b.armed || fabsf(b.tilt) > STOP_TILT || b.timer > STOP_TIME) { b.running = false; b.timer = 0; }
  } else {
    if (!b.armed) b.stuck = b.away = false;
    b.timer = b.armed && !b.stuck && upright ? b.timer + DT : 0;
    if (b.timer > START_TIME) { brain_reset(b); b.running = true; }     // the next reading becomes its new spot
  }
  if (!b.running || b.fresh) { b.command = 0; return {0, 0}; }
  b.command = limit(command, 1);
  float t = limit(TURN_GAIN * (b.goal_heading - b.heading), TURN_LIMIT);
  Motors m = {limit(b.command - t, 1), limit(b.command + t, 1)};
  bool l = blocked(b.stuck_left, m.left, b.wheel_left), r = blocked(b.stuck_right, m.right, b.wheel_right);
  b.away = lasts(b.away_time, fabsf(b.speed - b.goal_speed) > AWAY_SPEED, AWAY_TIME);
  if (l || r || b.away) { b.stuck = true; b.running = false; b.timer = b.command = 0; return {0, 0}; }
  return m;
}

Motors brain_step(Brain &b, const Readings &r) {
  brain_sense(b, r);
  return brain_act(b, brain_think(b));
}
