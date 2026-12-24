/*
 * This code applies to cokoino mechanical arm
 * Through this link you can download the source code:
 * https://github.com/Cokoino/CKK0022
 * Company web site:www.cokoino.com
 * 
 *  Schematic diagram of the Arm structure and servos position:    
                                
 *                              ________
 *                         ----|servo4| 
 *                        |            --------
 *                    |servo3|   
 *                        |
 *                        |
 *                    |servo2|
 *                        |
 *                        |
 *                        |
 *                  ___________
 *                  |  servo1 |
 *         ____________________
 *         ____________________
 * 
 */



// Joystick Analog Output Pins
#define JOY1_X_PIN 0
#define JOY1_Y_PIN 1
#define JOY2_X_PIN 2
#define JOY2_Y_PIN 3


void setup() {
  Serial.begin(115200);

  pinMode(JOY1_X_PIN, OUTPUT);
  pinMode(JOY1_Y_PIN, OUTPUT);

  pinMode(JOY2_X_PIN, OUTPUT);
  pinMode(JOY2_Y_PIN, OUTPUT);
}

void loop() {
  Serial.print("Joystick1_axis-X_value:");
  Serial.println(analogRead(JOY1_X_PIN));

  Serial.print("Joystick1_axis-Y_value:");
  Serial.println(analogRead(JOY1_Y_PIN));

  Serial.print("Joystick2_axis-X_value:");
  Serial.println(analogRead(JOY2_X_PIN));

  Serial.print("Joystick2_axis-Y_value:");
  Serial.println(analogRead(JOY2_Y_PIN));

  delay(1000);
}






