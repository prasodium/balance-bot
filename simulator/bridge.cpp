// Lets Python run the robot's own brain (firmware/lib/brain) for many simulated robots at once.
#include "../firmware/lib/brain/brain.cpp"
#include <stdlib.h>

#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif
typedef const float *In;

API Brain *brains_new(int n) { Brain *b = (Brain *)malloc(n * sizeof(Brain)); for (int i = 0; i < n; i++) brain_init(b[i]); return b; }
API void brains_free(Brain *b) { free(b); }

// Starts robot i at once, switched on and calibrated, with no waiting
API void brains_start(Brain *b, int i, float zero) {
  brain_reset(b[i]); b[i].stuck = b[i].away = false; b[i].zero = zero; b[i].armed = b[i].running = true; b[i].drive = b[i].turn = 0; b[i].cold = true;
}
API void brains_sense(Brain *b, int n, In gyro, In ax, In az, In el, In er) { for (int i = 0; i < n; i++) brain_sense(b[i], {gyro[i], ax[i], az[i], el[i], er[i]}); }
API void brains_seen(Brain *b, int n, float *out) { for (int i = 0; i < n; i++) memcpy(out + i * 80, b[i].hist, sizeof b[i].hist); }
API void brains_act(Brain *b, int n, In cnn, float *left, float *right) {      // cnn: the answers of a network in training, or null
  for (int i = 0; i < n; i++) { Motors m = brain_act(b[i], cnn ? brain_mix(b[i], cnn[i]) : brain_think(b[i])); left[i] = m.left; right[i] = m.right; }
}
API void brains_arm(Brain *b, int n, int on) { for (int i = 0; i < n; i++) b[i].armed = on; }
API int brain_stuck(const Brain *b) { return b->stuck ? (b->away ? 2 : 1) : 0; }      // 1: blocked, 2: ran away
API void brains_ask(Brain *b, int n, In drive, In turn) { for (int i = 0; i < n; i++) { b[i].drive = drive[i]; b[i].turn = turn[i]; } }
API int brain_switch(Brain *b, int mode) { return brain_set_mode(*b, mode); }      // as the phone does: it may refuse
API void brains_mode(Brain *b, int n, int mode) { for (int i = 0; i < n; i++) b[i].mode = mode; }
API void brains_gains(Brain *b, int n, In g) { for (int i = 0; i < n; i++, g += 5) b[i].gains = {g[0], g[1], g[2], g[3], g[4]}; }
API void brains_look(Brain *b, int n, float *out) {
  for (int i = 0; i < n; i++, out += 10) {
    const Brain &x = b[i]; const float v[10] = {x.tilt, x.rate, x.pos, x.speed, x.goal_pos, x.goal_speed, x.trim, x.command, (float)x.running, x.heading};
    memcpy(out, v, sizeof v);
  }
}
API float brain_cnn(In seen) { float h[5][16]; memcpy(h, seen, sizeof h); return cnn_forward(h); }
API void brain_defaults(float *out) { Brain b; brain_init(b); memcpy(out, &b.gains, sizeof b.gains); }
API int brain_size() { return (int)sizeof(Brain); }
API float brain_dt() { return DT; }
API float brain_wheel_radius() { return WHEEL_RADIUS; }
API float brain_counts() { return COUNTS_PER_TURN; }
API float brain_max_speed() { return MAX_SPEED; }
API float brain_car_speed() { return CAR_MAX_SPEED; }
