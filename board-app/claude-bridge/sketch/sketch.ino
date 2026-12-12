// claude-bridge: MCU side of the UNO Q <-> Claude Code bridge.
// Exposes LED matrix, RGB LEDs, analog/digital pins and an optional
// Modulino Thermo sensor to the Linux side through the RouterBridge.

#include <ArduinoGraphics.h>
#include <Arduino_LED_Matrix.h>
#include <Arduino_Modulino.h>
#include <Arduino_RouterBridge.h>

Arduino_LED_Matrix matrix;
ModulinoThermo thermo;
bool thermoAvailable = false;

// Bridgeのハンドラは別スレッドで動くため、描画はloop()側に寄せる。
// ハンドラは要求をここに積むだけにして、Bridgeスレッドをブロックしない。
enum MatrixCommand { CMD_NONE, CMD_TEXT, CMD_BITMAP, CMD_CLEAR };

struct k_mutex cmdMutex;
volatile MatrixCommand pendingCmd = CMD_NONE;
String pendingText;
int pendingSpeed = 60;
int pendingRepeat = 1;
uint8_t pendingBitmap[8][13];

// スクロール中に新しい要求が来たら中断できるよう、現在の表示状態を保持する
String activeText;
int activeSpeed = 60;
int remainingRepeat = 0;  // -1 = infinite
uint8_t frame[8][13];

const int kAnalogPins[] = {A0, A1, A2, A3, A4, A5};

// LED3/LED4 are active-low; LED_BUILTIN .. LED_BUILTIN+5 = LED3 R,G,B, LED4 R,G,B
void writeLed(int led, bool r, bool g, bool b) {
  int base = (led == 4) ? LED_BUILTIN + 3 : LED_BUILTIN;
  digitalWrite(base + 0, r ? LOW : HIGH);
  digitalWrite(base + 1, g ? LOW : HIGH);
  digitalWrite(base + 2, b ? LOW : HIGH);
}

// ---- Bridge handlers ---------------------------------------------------

bool matrix_text(String text, int speed, int repeat) {
  k_mutex_lock(&cmdMutex, K_FOREVER);
  pendingText = text;
  pendingSpeed = constrain(speed, 10, 500);
  pendingRepeat = repeat;
  pendingCmd = CMD_TEXT;
  k_mutex_unlock(&cmdMutex);
  return true;
}

// bits: 104 chars of '0'/'1', row-major (8 rows x 13 columns)
bool matrix_bitmap(String bits) {
  if (bits.length() != 8 * 13) {
    return false;
  }
  k_mutex_lock(&cmdMutex, K_FOREVER);
  for (int i = 0; i < 8 * 13; i++) {
    pendingBitmap[i / 13][i % 13] = bits.charAt(i) == '1' ? 1 : 0;
  }
  pendingCmd = CMD_BITMAP;
  k_mutex_unlock(&cmdMutex);
  return true;
}

bool matrix_clear() {
  k_mutex_lock(&cmdMutex, K_FOREVER);
  pendingCmd = CMD_CLEAR;
  k_mutex_unlock(&cmdMutex);
  return true;
}

bool set_led(int led, bool r, bool g, bool b) {
  if (led != 3 && led != 4) {
    return false;
  }
  writeLed(led, r, g, b);
  return true;
}

int analog_read(int index) {
  if (index < 0 || index > 5) {
    return -1;
  }
  return analogRead(kAnalogPins[index]);
}

int digital_read(int pin) {
  if (pin < 0 || pin > 13) {
    return -1;
  }
  pinMode(pin, INPUT);
  return digitalRead(pin);
}

bool thermo_available() {
  return thermoAvailable;
}

float read_temperature() {
  return thermoAvailable ? thermo.getTemperature() : NAN;
}

float read_humidity() {
  return thermoAvailable ? thermo.getHumidity() : NAN;
}

unsigned long uptime_ms() {
  return millis();
}

// ---- Main ----------------------------------------------------------------

void scrollOnce(const String &text, int speed) {
  matrix.beginDraw();
  matrix.stroke(0xFFFFFFFF);
  matrix.textScrollSpeed(speed);
  matrix.textFont(Font_5x7);
  // 先頭と末尾に空白を入れて、画面外から入って画面外へ抜けるようにする
  matrix.beginText(0, 1, 0xFFFFFF);
  matrix.print("  " + text + "  ");
  matrix.endText(SCROLL_LEFT);
  matrix.endDraw();
}

void setup() {
  matrix.begin();
  matrix.clear();

  for (int i = 0; i < 6; i++) {
    pinMode(LED_BUILTIN + i, OUTPUT);
  }
  writeLed(3, false, false, false);
  writeLed(4, false, false, false);

  k_mutex_init(&cmdMutex);

  Modulino.begin(Wire1);
  thermoAvailable = thermo.begin();

  Bridge.begin();
  Bridge.provide("matrix_text", matrix_text);
  Bridge.provide("matrix_bitmap", matrix_bitmap);
  Bridge.provide("matrix_clear", matrix_clear);
  Bridge.provide("set_led", set_led);
  Bridge.provide("analog_read", analog_read);
  Bridge.provide("digital_read", digital_read);
  Bridge.provide("thermo_available", thermo_available);
  Bridge.provide("read_temperature", read_temperature);
  Bridge.provide("read_humidity", read_humidity);
  Bridge.provide("uptime_ms", uptime_ms);
}

void loop() {
  k_mutex_lock(&cmdMutex, K_FOREVER);
  MatrixCommand cmd = pendingCmd;
  pendingCmd = CMD_NONE;
  if (cmd == CMD_TEXT) {
    activeText = pendingText;
    activeSpeed = pendingSpeed;
    remainingRepeat = pendingRepeat <= 0 ? -1 : pendingRepeat;
  } else if (cmd == CMD_BITMAP) {
    memcpy(frame, pendingBitmap, sizeof(frame));
  }
  k_mutex_unlock(&cmdMutex);

  if (cmd == CMD_BITMAP) {
    remainingRepeat = 0;
    matrix.renderBitmap(frame, 8, 13);
  } else if (cmd == CMD_CLEAR) {
    remainingRepeat = 0;
    matrix.clear();
  }

  if (remainingRepeat != 0) {
    scrollOnce(activeText, activeSpeed);
    if (remainingRepeat > 0) {
      remainingRepeat--;
      if (remainingRepeat == 0) {
        matrix.clear();
      }
    }
  } else {
    delay(10);
  }
}
