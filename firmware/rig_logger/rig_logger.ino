
#include <Wire.h>
#include <Adafruit_BMP280.h>

#define IR_PIN          2
#define ARM_US          3000UL
#define MARKS_PER_REV   1
#define MIN_PERIOD_US   2000UL
#define TIMEOUT_US      500000UL
#define SAMPLE_MS       20
#define AMBIENT_N       100

Adafruit_BMP280 bmp;

volatile unsigned long lastPulseUs = 0;
volatile unsigned long lastPeriodUs = 0;
volatile unsigned long accPeriodUs = 0;
volatile unsigned int  accCount = 0;
volatile unsigned long totalPulses = 0;

volatile unsigned long lastRiseUs = 0;

void onPulse() {
  unsigned long now = micros();
  if (digitalRead(IR_PIN) == HIGH) {
    lastRiseUs = now;
    return;
  }
  if (now - lastRiseUs < ARM_US) return;
  unsigned long period = now - lastPulseUs;
  if (period < MIN_PERIOD_US) return;
  totalPulses++;
  if (lastPulseUs != 0) {
    accPeriodUs += period;
    accCount++;
    lastPeriodUs = period;
  }
  lastPulseUs = now;
}

float ambientPa = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin();
  Wire.setClock(400000);

  if (!bmp.begin(0x76)) {
    Serial.println(F("ERROR: BMP280 not found at 0x76"));
    while (1) delay(10);
  }
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL,
                  Adafruit_BMP280::SAMPLING_X1,
                  Adafruit_BMP280::SAMPLING_X4,
                  Adafruit_BMP280::FILTER_OFF,
                  Adafruit_BMP280::STANDBY_MS_1);

  delay(1000);
  double sum = 0;
  for (int i = 0; i < AMBIENT_N; i++) {
    sum += bmp.readPressure();
    delay(20);
  }
  ambientPa = (float)(sum / AMBIENT_N);
  Serial.print(F("AMBIENT,"));
  Serial.println(ambientPa, 1);

  pinMode(IR_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(IR_PIN), onPulse, CHANGE);
}

void loop() {
  static unsigned long nextMs = 0;
  unsigned long nowMs = millis();
  if (nowMs < nextMs) return;
  nextMs = nowMs + SAMPLE_MS;

  noInterrupts();
  unsigned long accP = accPeriodUs;
  unsigned int  accN = accCount;
  unsigned long lastP = lastPeriodUs;
  unsigned long lastT = lastPulseUs;
  accPeriodUs = 0;
  accCount = 0;
  interrupts();

  float rpm = 0;
  if (accN > 0) {
    rpm = 60.0e6f * accN / ((float)accP * MARKS_PER_REV);
  } else if (lastP > 0 && (micros() - lastT) < TIMEOUT_US) {
    rpm = 60.0e6f / ((float)lastP * MARKS_PER_REV);
  }

  float gauge = bmp.readPressure() - ambientPa;

  Serial.print(rpm, 0);
  Serial.print(',');
  Serial.println(gauge, 1);

  static unsigned long nextPulseMs = 0;
  if (nowMs >= nextPulseMs) {
    nextPulseMs = nowMs + 1000;
    noInterrupts();
    unsigned long tp = totalPulses;
    interrupts();
    Serial.print(F("PULSES,"));
    Serial.println(tp);
  }
}
