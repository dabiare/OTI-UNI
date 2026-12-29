const int LED = 13;

void setup() {
  pinMode(LED, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    if (cmd == "ON") {
      digitalWrite(LED, HIGH);
      Serial.println("LED encendido");
    } else if (cmd == "OFF") {
      digitalWrite(LED, LOW);
      Serial.println("LED apagado");
    } else {
      Serial.println("Comando no reconocido");
    }
  }
}
