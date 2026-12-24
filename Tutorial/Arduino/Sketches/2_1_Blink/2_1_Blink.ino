#define D4_Pin 12
#define D5_Pin 13

void setup() {
  // put your setup code here, to run once:
  pinMode(D4_Pin, OUTPUT);
  pinMode(D5_Pin, OUTPUT);
}

void loop() {
  // put your main code here, to run repeatedly:
  digitalWrite(D4_Pin, HIGH);         // turn the LED on (HIGH is the voltage level)
  digitalWrite(D5_Pin, HIGH);         // turn the LED on (HIGH is the voltage level)
  delay(1000);                       // wait for a second
  digitalWrite(D4_Pin, LOW);         // turn the LED off by making the voltage LOW
  digitalWrite(D5_Pin, LOW);         // turn the LED off by making the voltage LOW
  delay(1000);                      // wait for a second
}
