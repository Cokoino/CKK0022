/*
 * This code applies to cokoino mechanical arm kit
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
#include <ESP32Servo.h>

// servo configuration
#define SERVO1_PIN 4    // GPIO pin used to connect the servo control (digital out)
#define SERVO2_PIN 5
#define SERVO3_PIN 6
#define SERVO4_PIN 7

// servo object
Servo servo1, servo2, servo3, servo4;
int servo1_angle = 90;
int servo2_angle = 90;
int servo3_angle = 90;
int servo4_angle = 90;

void setup() {
  Serial.begin(115200); // Set the baud rate and enable serial port printing
  // Attach the servo to the corresponding pin
  servo1.attach(SERVO1_PIN);  
  servo2.attach(SERVO2_PIN);
  servo3.attach(SERVO3_PIN);
  servo4.attach(SERVO4_PIN);
 // Set the initial angle
  servo1.write(servo1_angle);
  servo2.write(servo2_angle);
  servo3.write(servo3_angle);
  servo4.write(servo4_angle);
  
}

void loop() //Take servo1 as an example. To test servo2, 3, and 4, simply change X in servoX.write(i) to the corresponding 2, 3, or 4.
{
  for(char i=0; i<180; i++){
    servo1.write(i);          //servoX.write(i)，What number servo does X represent
    delay(15);
  }
  for(char i=180; i>0; i--){
    servo1.write(i);
    delay(15);
  }
}


