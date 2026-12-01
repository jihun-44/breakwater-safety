// UNO: 부저1 + -> D10, 부저2 + -> D11, 각각 - -> GND
// 수동 피에조 기본. 능동 부저라면 ACTIVE_BUZZER = true 로 변경.
// 시리얼 9600bps: BUZZER:1 / BUZZER:0 (줄바꿈 포함)
// 통신이 3초 끊기면 소리를 멈춤. 온습도 스케치와는 별도 보드용.
const bool ACTIVE_BUZZER = false;
const byte PIN_A = 10, PIN_B = 11;
bool alarmOn = false, level = false;
unsigned long lastCommand = 0, lastToggle = 0;
char command[24];
byte used = 0;

void silence() {
  digitalWrite(PIN_A, LOW);
  digitalWrite(PIN_B, LOW);
  level = false;
}

void setup() {
  pinMode(PIN_A, OUTPUT);
  pinMode(PIN_B, OUTPUT);
  silence();
  Serial.begin(9600);
  Serial.println("BUZZER READY");
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      command[used] = '\0';
      if (strcmp(command, "BUZZER:1") == 0) {
        alarmOn = true;
        lastCommand = millis();
      } else if (strcmp(command, "BUZZER:0") == 0) {
        alarmOn = false;
        lastCommand = millis();
      }
      used = 0;
    } else if (c != '\r') {
      if (used < sizeof(command) - 1) command[used++] = c;
      else used = 0;
    }
  }
  if (millis() - lastCommand > 3000) alarmOn = false;
  if (!alarmOn) { silence(); return; }
  // 300ms 켬 / 200ms 쉼. 두 핀을 함께 구동 (UNO tone()은 한 번에 한 핀만 지원).
  if (millis() % 500 >= 300) { silence(); return; }
  if (ACTIVE_BUZZER) {
    digitalWrite(PIN_A, HIGH);
    digitalWrite(PIN_B, HIGH);
  } else if (micros() - lastToggle >= 250) {
    lastToggle = micros();
    level = !level;
    digitalWrite(PIN_A, level);
    digitalWrite(PIN_B, level);
  }
}
