/*
 * SARATHI — Physical Jaw Servo Firmware (Arduino Uno)
 * Pin 9 -> Servo Signal | 115200 baud USB Serial
 * Receives newline-terminated integer angles (0 to 135) from Web Serial or Python pyserial.
 */
#include <Servo.h>

const int SERVO_PIN = 9;
const int MIN_ANGLE = 0;
const int MAX_ANGLE = 135;

Servo jawServo;
String inputBuffer = "";

void setup() {
  Serial.begin(115200);
  jawServo.attach(SERVO_PIN);
  jawServo.write(MIN_ANGLE);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (inputBuffer.length() > 0) {
        int angle = constrain(inputBuffer.toInt(), MIN_ANGLE, MAX_ANGLE);
        jawServo.write(angle);
        inputBuffer = "";
      }
    } else if (isDigit(c)) {
      inputBuffer += c;
    }
  }
}
