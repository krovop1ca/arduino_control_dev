#include <SPI.h>
#include <MFRC522.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

#define SS_PIN 10
#define RST_PIN 9

MFRC522 rfid(SS_PIN, RST_PIN);
LiquidCrystal_I2C lcd(0x27, 16, 2);

String lastUID = "";
unsigned long lastHandledMillis = 0;
const unsigned long TIMEOUT_MS = 3000; // таймаут после сканирования
bool showingWait = true;               // экран WAIT или результат

void setup() {
  Serial.begin(9600);
  SPI.begin();
  rfid.PCD_Init();

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0,0);
  lcd.print("WAIT...");
}

void loop() {
  unsigned long currentMillis = millis();

  if (lastHandledMillis != 0 && currentMillis - lastHandledMillis >= TIMEOUT_MS) {
    if (!showingWait) {
      lcd.clear();
      lcd.setCursor(0,0);
      lcd.print("WAIT...");
      showingWait = true;
      lastUID = "";
    }
  }

  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial())
    return;

  if (currentMillis - lastHandledMillis < TIMEOUT_MS)
    return;

  String uid = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) uid += "0";
    uid += String(rfid.uid.uidByte[i], HEX);
    if (i < rfid.uid.size - 1) uid += ":";
  }
  uid.toUpperCase();

  lastUID = uid;
  lastHandledMillis = currentMillis;

  Serial.println(uid);

  String response = "";
  unsigned long start = millis();
  while (millis() - start < TIMEOUT_MS) {
    if (Serial.available()) {
      response = Serial.readStringUntil('\n');
      response.trim();
      if (response.length() > 0) break;
    }
    delay(10);
  }

  lcd.clear();
  lcd.setCursor(0,0);
  lcd.print("UID:");
  lcd.setCursor(4,0);
  lcd.print(uid);
  lcd.setCursor(0,1);
  if (response == "1") {
    lcd.print("ACCESS GRANT");
  } else if (response == "0") {
    lcd.print("ACCESS DENY");
  } else {
    lcd.print("No response");
  }

  showingWait = false;
  rfid.PICC_HaltA();
}
