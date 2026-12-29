// ECG con AD8232 y Arduino Mega
// OUTPUT -> A0, LO+ -> 10, LO- -> 11, 3.3V -> 3.3V, GND -> GND
const int PIN_ECG = A0;
const int PIN_LO_MAS = 10;
const int PIN_LO_MENOS = 11;
const unsigned long PERIODO_US = 4000;  // 250 Hz
unsigned long siguiente = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LO_MAS, INPUT);
  pinMode(PIN_LO_MENOS, INPUT);
  siguiente = micros();
}

void loop() {
  if (micros() - siguiente >= PERIODO_US) {
    siguiente += PERIODO_US;
    bool suelto = digitalRead(PIN_LO_MAS) == HIGH ||
                  digitalRead(PIN_LO_MENOS) == HIGH;
    int ecg = analogRead(PIN_ECG);
    Serial.print("ecg:");
    Serial.print(ecg);
    Serial.print(",suelto:");
    Serial.println(suelto ? 1000 : 0);
  }
}
