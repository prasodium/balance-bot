// Balance bot: everything that touches the hardware. The balancing itself is in lib/brain, which the simulator runs too.
#include <Arduino.h>
#include <Preferences.h>
#include <U8g2lib.h>
#include <WebServer.h>
#include <WiFi.h>
#include <Wire.h>
#include "brain.h"
#include "config.h"
#include "page.h"

static_assert(sizeof(WIFI_PASSWORD) > 8, "WIFI_PASSWORD needs at least 8 characters");

// ---------- shared between the balance task and the rest ----------
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static Brain brain;                       // guarded by lock
static volatile float volts = 0, imu_tilt = 0;
static volatile bool imu_ok = false, gyro_ready = false;
static volatile int calibrating = 0, test_side = 0, test_steps = 0;
static volatile uint32_t last_phone = 0;
static volatile float ask_drive = 0, ask_turn = 0;
static volatile int distance_cm = -1;
static Preferences store;
static WebServer web(80);
#if OLED_SH1106
static U8G2_SH1106_128X64_NONAME_F_2ND_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE);
#else
static U8G2_SSD1306_128X64_NONAME_F_2ND_HW_I2C screen(U8G2_R0, U8X8_PIN_NONE);
#endif

// ---------- encoders ----------
struct Encoder { uint8_t a, b, last; volatile int32_t count; };
static Encoder enc_left = {PIN_LEFT_C1, PIN_LEFT_C2, 0, 0}, enc_right = {PIN_RIGHT_C1, PIN_RIGHT_C2, 0, 0};
static void IRAM_ATTR on_encoder(void *p) {
  static const DRAM_ATTR int8_t STEP[16] = {0, 1, -1, 0, -1, 0, 0, 1, 1, 0, 0, -1, 0, -1, 1, 0};
  Encoder *e = (Encoder *)p;
  uint8_t now = (digitalRead(e->a) << 1) | digitalRead(e->b);
  e->count = e->count + STEP[(e->last << 2) | now];
  e->last = now;
}
static void start_encoder(Encoder &e) {
  pinMode(e.a, INPUT_PULLUP); pinMode(e.b, INPUT_PULLUP);
  e.last = (digitalRead(e.a) << 1) | digitalRead(e.b);
  attachInterruptArg(e.a, on_encoder, &e, CHANGE); attachInterruptArg(e.b, on_encoder, &e, CHANGE);
}

// ---------- motors ----------
static void pwm_start(uint8_t pin, uint8_t channel) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttachChannel(pin, 20000, 10, channel);
#else
  ledcSetup(channel, 20000, 10); ledcAttachPin(pin, channel);
#endif
}
static void pwm_set(uint8_t pin, uint8_t channel, int duty) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pin, duty);
#else
  ledcWrite(channel, duty);
#endif
}
static void motor(uint8_t pwm, uint8_t channel, uint8_t in1, uint8_t in2, float command) {
  float v = volts > 5.0f ? volts : 8.4f;
  int duty = constrain((int)(fabsf(command) * MOTOR_VOLTS / v * 1023), 0, 1023);     // a full battery gets a smaller share
  digitalWrite(in1, command > 0); digitalWrite(in2, command < 0);
  pwm_set(pwm, channel, duty);
}
static void motors(float left, float right) {
  digitalWrite(PIN_STBY, left != 0 || right != 0);
  motor(PIN_PWMA, 0, PIN_AIN1, PIN_AIN2, right * MOTOR_RIGHT_SIGN);
  motor(PIN_PWMB, 1, PIN_BIN1, PIN_BIN2, left * MOTOR_LEFT_SIGN);
}

// ---------- motion sensor ----------
static bool imu_write(uint8_t reg, uint8_t value) { Wire.beginTransmission(0x68); Wire.write(reg); Wire.write(value); return Wire.endTransmission() == 0; }
static bool imu_start() {
  return imu_write(0x6B, 1) && imu_write(0x1A, 2)       // awake, 94 Hz filter
      && imu_write(0x1B, 0x08) && imu_write(0x1C, 0x08);  // 500 degrees/s, 4 g
}
static bool imu_read(float acc[3], float gyro[3]) {
  Wire.beginTransmission(0x68); Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0 || Wire.requestFrom(0x68, 14) != 14) return false;
  int16_t v[7];
  for (int i = 0; i < 7; i++) { int hi = Wire.read(); v[i] = (int16_t)((hi << 8) | Wire.read()); }
  for (int i = 0; i < 3; i++) { acc[i] = v[i] / 8192.0f * 9.81f; gyro[i] = v[4 + i] / 65.5f * DEG_TO_RAD; }
  return true;
}

// ---------- the last 12 seconds, for replay.py ----------
struct Row { float gyro, acc_x, acc_z; int32_t left, right; int16_t out_left, out_right, drive, turn; };
static const int ROWS = 2400;
static Row rows[ROWS];
static volatile int row_next = 0, row_count = 0, row_tail = 0;
static volatile bool row_hold = false;     // true while the phone downloads
static float log_zero = 0;

// ---------- balancing, 200 times a second ----------
static void balance_task(void *) {
  TickType_t tick = xTaskGetTickCount();
  float bias = 0, bias_sum = 0, bias_min = 9, bias_max = -9, cal_sum = 0; int bias_n = 0, cal_n = 0, bad = 0;
  while (true) {
    vTaskDelayUntil(&tick, pdMS_TO_TICKS(5));
    float acc[3], gyro[3];
    if (!imu_read(acc, gyro)) {
      if (++bad > 4) { imu_ok = false; motors(0, 0); portENTER_CRITICAL(&lock); brain.armed = false; portEXIT_CRITICAL(&lock); if (bad % 200 == 0) imu_start(); }
      continue;
    }
    bad = 0; imu_ok = true;
    Readings r;
    float raw_gyro = gyro[IMU_LEFT_AXIS] * IMU_LEFT_SIGN;
    r.acc_x = acc[IMU_FORWARD_AXIS] * IMU_FORWARD_SIGN; r.acc_z = acc[IMU_UP_AXIS] * IMU_UP_SIGN;
    imu_tilt = atan2f(-r.acc_x, r.acc_z);

    // The gyro's own error, measured while the robot is kept still after switch-on
    if (!gyro_ready) {
      bias_sum += raw_gyro; bias_min = min(bias_min, raw_gyro); bias_max = max(bias_max, raw_gyro);
      if (++bias_n == 400) {
        if (bias_max - bias_min < 0.06f) { bias = bias_sum / 400; gyro_ready = true; }
        bias_n = 0; bias_sum = 0; bias_min = 9; bias_max = -9;
      }
      motors(0, 0); continue;
    }
    r.gyro = raw_gyro - bias;
    r.enc_left = enc_left.count * ENCODER_LEFT_SIGN; r.enc_right = enc_right.count * ENCODER_RIGHT_SIGN;

    // Balance point: the average tilt over one second
    if (calibrating) {
      cal_sum += imu_tilt;
      if (++cal_n == 200) { portENTER_CRITICAL(&lock); brain.zero = cal_sum / 200; portEXIT_CRITICAL(&lock); cal_sum = 0; cal_n = 0; calibrating = 2; while (calibrating == 2) vTaskDelay(1); tick = xTaskGetTickCount(); }
    }

    bool phone = millis() - last_phone < 500;       // no word from the phone: stop driving
    float drive = phone ? ask_drive : 0, turn = phone ? ask_turn : 0;
    // Once it has stopped for something, it waits for 15 cm more room. Without that it goes on and off, and rocks into it
    static bool close = false;
    const int cm = distance_cm;
    close = cm >= 0 && cm < STOP_DISTANCE + (close ? 15 : 0);
    if (drive > 0 && close) drive = 0;

    portENTER_CRITICAL(&lock);
    brain.drive = drive; brain.turn = turn;
    portEXIT_CRITICAL(&lock);
    Brain b = brain;                                  // only this task changes its memory
    Motors m = brain_step(b, r);
    portENTER_CRITICAL(&lock);
    b.gains = brain.gains; b.mode = brain.mode; b.armed = brain.armed; b.zero = brain.zero;     // the phone may have changed these meanwhile
    brain = b;
    portEXIT_CRITICAL(&lock);

    if (!b.armed && test_steps > 0) { test_steps = test_steps - 1; motors(test_side ? 0 : 0.35f, test_side ? 0.35f : 0); }
    else motors(m.left, m.right);

    // Log while it runs, and a little after it stops, so that a fall can be downloaded
    if (b.running) row_tail = 100; else if (row_tail > 0) row_tail = row_tail - 1;
    if (row_tail > 0 && !row_hold) {
      if (b.running && row_count > 0 && row_tail == 100 && b.goal_pos == 0 && b.pos == 0) row_count = 0;     // a new start
      rows[row_next] = {r.gyro, r.acc_x, r.acc_z, (int32_t)r.enc_left, (int32_t)r.enc_right, (int16_t)(m.left * 10000), (int16_t)(m.right * 10000), (int16_t)(drive * 10000), (int16_t)(turn * 10000)};
      row_next = (row_next + 1) % ROWS; row_count = min(row_count + 1, ROWS); log_zero = b.zero;
    }
  }
}

// ---------- phone ----------
static Brain look() { portENTER_CRITICAL(&lock); Brain b = brain; portEXIT_CRITICAL(&lock); return b; }
static void arm(bool on) {
  if (on && (!imu_ok || !gyro_ready || volts < BATTERY_LOW)) return;
  test_steps = 0;
  portENTER_CRITICAL(&lock); brain.armed = on; portEXIT_CRITICAL(&lock);
}
static void calibrate() { if (!look().armed && gyro_ready && !calibrating) calibrating = 1; }
static const char *say(const Brain &b) {
  if (!imu_ok) return "Motion sensor not found";
  if (!gyro_ready) return "Keep it still";
  if (volts < BATTERY_LOW) return volts < 4 ? "Battery off" : "Battery low";
  if (calibrating) return "Measuring";
  if (b.stuck) return b.away ? "Ran off: press Stop" : "Stuck: press Stop";
  if (b.mode == MODE_CAR) return b.running ? "Driving" : b.armed ? "Stand it level" : "Stopped";
  return b.running ? "Balancing" : b.armed ? "Hold it upright" : "Stopped";
}
static const char *mode_name(int m) { return m == MODE_CAR ? "Car" : m == MODE_CNN ? "CNN" : "PID"; }
// It remembers car mode after you switch off, so that it doesn't try to balance on its casters
static bool set_mode(int m) {
  if (m < MODE_PID || m > MODE_CAR) return false;
  portENTER_CRITICAL(&lock); bool ok = brain_set_mode(brain, m); portEXIT_CRITICAL(&lock);
  if (ok && store.getBool("car", false) != (m == MODE_CAR)) store.putBool("car", m == MODE_CAR);
  return ok;
}
static void web_start() {
  WiFi.mode(WIFI_AP); WiFi.softAP(WIFI_NAME, WIFI_PASSWORD);
  web.on("/", HTTP_GET, [] { web.send_P(200, "text/html", PAGE); });
  web.on("/state", HTTP_POST, [] {
    ask_drive = constrain(web.arg("d").toFloat(), -CAR_MAX_SPEED, CAR_MAX_SPEED); ask_turn = constrain(web.arg("t").toFloat(), -MAX_TURN, MAX_TURN); last_phone = millis();
    Brain b = look(); char s[320]; const float cm = 100 * 6.2831853f * WHEEL_RADIUS / COUNTS_PER_TURN;
    snprintf(s, sizeof s, "{\"say\":\"%s\",\"mode\":\"%s\",\"tilt\":%.2f,\"speed\":%.3f,\"left\":%.1f,\"right\":%.1f,\"volts\":%.2f,\"cm\":%d,\"k\":[%.4f,%.4f,%.4f,%.4f,%.4f]}", say(b), mode_name(b.mode), b.tilt * RAD_TO_DEG, b.speed,
             enc_left.count * ENCODER_LEFT_SIGN * cm, enc_right.count * ENCODER_RIGHT_SIGN * cm, volts, (int)distance_cm, b.gains.kp, b.gains.ki, b.gains.kd, b.gains.k_pos, b.gains.k_speed);
    web.send(200, "application/json", s);
  });
  web.on("/arm", HTTP_POST, [] { arm(web.arg("on") == "1"); web.send(204); });
  web.on("/mode", HTTP_POST, [] { web.send(web.hasArg("m") && set_mode(web.arg("m").toInt()) ? 204 : 409); });
  web.on("/cal", HTTP_POST, [] { calibrate(); web.send(204); });
  web.on("/test", HTTP_POST, [] { if (!look().armed && volts >= BATTERY_LOW) { test_side = web.arg("side").toInt(); test_steps = 160; } web.send(204); });
  web.on("/gains", HTTP_POST, [] {
    Gains g = {web.arg("kp").toFloat(), web.arg("ki").toFloat(), web.arg("kd").toFloat(), web.arg("k_pos").toFloat(), web.arg("k_speed").toFloat()};
    portENTER_CRITICAL(&lock); brain.gains = g; portEXIT_CRITICAL(&lock); web.send(204);
  });
  web.on("/log.csv", HTTP_GET, [] {
    row_hold = true; delay(10); int n = row_count, first = (row_next - n + ROWS) % ROWS;
    web.setContentLength(CONTENT_LENGTH_UNKNOWN); web.send(200, "text/csv", "t,gyro,acc_x,acc_z,enc_left,enc_right,left,right,drive,turn,zero\n");
    String s; s.reserve(4200);
    for (int i = 0; i < n; i++) {
      const Row &q = rows[(first + i) % ROWS]; char line[140];
      snprintf(line, sizeof line, "%.3f,%.5f,%.4f,%.4f,%ld,%ld,%.4f,%.4f,%.4f,%.4f,%.5f\n", i * DT, q.gyro, q.acc_x, q.acc_z, (long)q.left, (long)q.right, q.out_left / 1e4, q.out_right / 1e4, q.drive / 1e4, q.turn / 1e4, log_zero);
      s += line; if (s.length() > 4000) { web.sendContent(s); s = ""; }
    }
    if (s.length()) web.sendContent(s);
    web.sendContent(""); row_hold = false;
  });
  web.begin();
}

// ---------- everything slow ----------
void setup() {
  for (int p : {PIN_AIN1, PIN_AIN2, PIN_BIN1, PIN_BIN2, PIN_STBY, PIN_TRIG}) { pinMode(p, OUTPUT); digitalWrite(p, LOW); }
  pwm_start(PIN_PWMA, 0); pwm_start(PIN_PWMB, 1); motors(0, 0);
  Serial.begin(115200); pinMode(PIN_BUTTON, INPUT_PULLUP); pinMode(PIN_ECHO, INPUT); analogSetPinAttenuation(PIN_BATTERY, ADC_11db);
  store.begin("bot"); brain_init(brain); brain.zero = store.getFloat("zero", 0); if (store.getBool("car", false)) brain.mode = MODE_CAR;
  start_encoder(enc_left); start_encoder(enc_right);
  Wire.begin(PIN_SDA, PIN_SCL, 400000); Wire.setTimeOut(4); imu_start();
  Wire1.begin(PIN_OLED_SDA, PIN_OLED_SCL, 400000); Wire1.setTimeOut(4); screen.setBusClock(400000); screen.begin();
  web_start();
  xTaskCreatePinnedToCore(balance_task, "balance", 8192, nullptr, 20, nullptr, 1);
}

void loop() {
  static uint32_t next_slow = 0, next_draw = 0, pressed = 0, low_since = 0; static bool long_done = false;
  web.handleClient();
  uint32_t now = millis();

  if (calibrating == 2) { store.putFloat("zero", look().zero); calibrating = 0; }

  // Button: a short press starts or stops, 3 seconds sets the balance point
  if (digitalRead(PIN_BUTTON) == LOW) {
    if (!pressed) { pressed = now; long_done = false; }
    if (!long_done && now - pressed > 3000) { calibrate(); long_done = true; }
  } else if (pressed) { if (!long_done && now - pressed > 40) arm(!look().armed); pressed = 0; }

  if (now >= next_slow) {        // battery and distance, 16 times a second
    next_slow = now + 60;
    float v = analogReadMilliVolts(PIN_BATTERY) / 1000.0f * BATTERY_DIVIDER; volts = volts < 1 ? v : volts + 0.1f * (v - volts);
    if (volts < BATTERY_LOW) { if (!low_since) low_since = now; if (now - low_since > 1500) arm(false); } else low_since = 0;
    digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10); digitalWrite(PIN_TRIG, LOW);
    unsigned long us = pulseIn(PIN_ECHO, HIGH, 6000); distance_cm = us ? (int)(us / 58) : -1;
  }

  if (now >= next_draw) {
    next_draw = now + 200; Brain b = look(); char s[24];
    screen.clearBuffer(); screen.setFont(u8g2_font_helvB12_tf); screen.drawStr(0, 16, say(b));
    screen.setFont(u8g2_font_helvR10_tf); snprintf(s, sizeof s, "Tilt %.1f", b.tilt * RAD_TO_DEG); screen.drawStr(0, 38, s);
    snprintf(s, sizeof s, "%.1f V  %s", volts, mode_name(b.mode)); screen.drawStr(0, 58, s); screen.sendBuffer();
    if (b.running) neopixelWrite(PIN_LIGHT, 0, 24, 8); else if (b.armed) neopixelWrite(PIN_LIGHT, 24, 14, 0); else neopixelWrite(PIN_LIGHT, 0, 6, 16);
  }
}
