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


#include <WiFi.h>
#include <WebServer.h>
#include <ESP32Servo.h>

// ==============================================
// Basic Parameter Configuration
// ==============================================
const char* ssid = "ESP32_Arm_Control";
const char* password = "12345678";

#define SERVO1_PIN 4
#define SERVO2_PIN 5
#define SERVO3_PIN 6
#define SERVO4_PIN 7

#define JOY1_X_PIN 0
#define JOY1_Y_PIN 1
#define JOY2_X_PIN 2
#define JOY2_Y_PIN 3

#define BUZZER_PIN 10

#define ANGLE_STEP 1 //Define the step size for each servo movement.

//Define the maximum and minimum rotation angles for Servo 1, 2 and 3.
#define MIN_ANGLE 0
#define MAX_ANGLE 180

//Define the maximum and minimum rotation angles for Servo 4.
#define MIN_ANGLE1 6   //Due to assembly tolerances, the claw may close fully before the servo reaches 0°. 
                       //Here, the minimum rotation angle for servo 4 is set to 6°. 
                       //If the claw does not close completely when servo 4 reaches this minimum angle during your actual operation, 
                       //you may lower this value down to 0°.
#define MAX_ANGLE1 135 //Set the maximum opening angle of the claw to 135°.
#define CLAW_CLOSE_ANGLE 6 //This value must match MIN_ANGLE1. If you change the value of MIN_ANGLE1, be sure to update this value accordingly.
#define CLAW_RELEASE_ANGLE (CLAW_CLOSE_ANGLE + 1)



// ========== Servo2 Anti-shake Special Parameters ==========
// Servo2 carries upper arm weight, easy to shake under load
#define JOY2_FILTER_SAMPLE_CNT 16    // Sliding filter sample count, larger = smoother, slower response
#define SERVO2_MAX_STEP_PER_LOOP 2   // Max angle change per loop for servo2, limit impact
#define SERVO2_SMALL_STEP 1          // Small step when near dead zone
#define SERVO2_BIG_STEP 2            // Large step when joystick is far from center
// ===========================================================

const long HOLD_TIME = 1500;

const int JOY_THRESHOLD = 1500;
const int JOY_CENTER = 2048;

// ==============================================
// Global Status Variables
// ==============================================
bool clawProtected = false;
unsigned long clawCloseTime = 0;

int movingServo = 0;
int moveDir = 0;

Servo servo1, servo2, servo3, servo4;
WebServer server(80);

int servo1_angle = 90;
int servo2_angle = 90;
int servo3_angle = 90;
int servo4_angle = 90;

// Buffer for Servo2 joystick Y sliding average filter
int joy1YFilterBuf[JOY2_FILTER_SAMPLE_CNT];
int filterIndex = 0;

// ==============================================
// Mobile Web Control Page
// ==============================================
const char* htmlPage = R"HTML(
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
    <title>Robotic Arm Control</title>
    <style>
        * {
            margin:0; padding:0; box-sizing:border-box;
            -webkit-touch-callout: none !important;
            -webkit-user-select: none !important;
            user-select: none !important;
            -webkit-tap-highlight-color: transparent !important;
            touch-action: none !important;
        }
        body{
            font-family: Arial;
            text-align: center;
            background: #f5f5f5;
            padding: 6px;
        }
        h1 {
            font-size: 18px;
            margin: 4px 0 8px 0;
        }
        .control-btn{
            width: 58px;
            height: 58px;
            font-size: 22px;
            margin: 3px;
            border: none;
            border-radius: 10px;
            background: #4CAF50;
            color: white;
        }
        .control-btn:active{
            background:#2e7d32;
        }
        .axis {
            margin: 8px 0;
        }
        .axis h3 {
            font-size: 13px;
            margin-bottom: 3px;
        }
        .axis p {
            font-size: 12px;
        }
    </style>
</head>
<body>

<h1>Robotic Arm Control</h1>

<div class="axis">
    <h3>Axis 1 Base</h3>
    <button class="control-btn"
        onmousedown="start(1,-1)"
        onmouseup="stop()"
        ontouchstart="start(1,-1); event.preventDefault();"
        ontouchend="stop()">◀</button>
    <button class="control-btn"
        onmousedown="start(1,1)"
        onmouseup="stop()"
        ontouchstart="start(1,1); event.preventDefault();"
        ontouchend="stop()">▶</button>
    <p>Angle: <span id="s1">90</span></p>
</div>

<div class="axis">
    <h3>Axis 2 Upper Arm</h3>
    <button class="control-btn"
        onmousedown="start(2,-1)"
        onmouseup="stop()"
        ontouchstart="start(2,-1); event.preventDefault();"
        ontouchend="stop()">▲</button>
    <button class="control-btn"
        onmousedown="start(2,1)"
        onmouseup="stop()"
        ontouchstart="start(2,1); event.preventDefault();"
        ontouchend="stop()">▼</button>
    <p>Angle: <span id="s2">90</span></p>
</div>

<div class="axis">
    <h3>Axis 3 Forearm</h3>
    <button class="control-btn"
        onmousedown="start(3,-1)"
        onmouseup="stop()"
        ontouchstart="start(3,-1); event.preventDefault();"
        ontouchend="stop()">▲</button>
    <button class="control-btn"
        onmousedown="start(3,1)"
        onmouseup="stop()"
        ontouchstart="start(3,1); event.preventDefault();"
        ontouchend="stop()">▼</button>
    <p>Angle: <span id="s3">90</span></p>
</div>

<div class="axis">
    <h3>Axis 4 Claw</h3>
    <button class="control-btn"
        onmousedown="start(4,-1)"
        onmouseup="stop()"
        ontouchstart="start(4,-1); event.preventDefault();"
        ontouchend="stop()">✊</button>
    <button class="control-btn"
        onmousedown="start(4,1)"
        onmouseup="stop()"
        ontouchstart="start(4,1); event.preventDefault();"
        ontouchend="stop()">✋</button>
    <p>Angle: <span id="s4">90</span></p>
</div>

<script>
document.addEventListener('contextmenu', e => e.preventDefault());
function start(servo, dir) {
    fetch(`/start?s=${servo}&d=${dir}`);
}
function stop() {
    fetch('/stop');
}
setInterval(()=>{
    fetch('/status').then(r=>r.text()).then(data=>{
        let a = data.split(',');
        document.getElementById("s1").textContent = a[0];
        document.getElementById("s2").textContent = a[1];
        document.getElementById("s3").textContent = a[2];
        document.getElementById("s4").textContent = a[3];
    });
}, 100);
</script>
</body>
</html>
)HTML";

// ==============================================
// Function Prototype
// ==============================================
void initServos();
void initWiFi();
void handleStart();
void handleStop();
void handleStatus();
void readJoysticks();
void setServo(Servo &servo, int &angle, int num);
void beep(int times);
void protectClaw();
void handleWebMove();
int filterJoy1Y(int rawVal); // Sliding filter for servo2 joystick Y channel

// ==============================================
void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  Serial.begin(115200);

  // Initialize filter buffer with joystick center value
  for(int i = 0; i < JOY2_FILTER_SAMPLE_CNT; i++){
    joy1YFilterBuf[i] = JOY_CENTER;
  }
  filterIndex = 0;

  initServos();
  initWiFi();
  server.on("/",       [](){ server.send(200,"text/html",htmlPage); });
  server.on("/start",  handleStart);
  server.on("/stop",   handleStop);
  server.on("/status", handleStatus);
  server.begin();
}

void loop() {
  digitalWrite(BUZZER_PIN, LOW);
  server.handleClient();   // Process web client request
  handleWebMove();         // Process button movement from web page
  readJoysticks();         // Read analog joystick value
  protectClaw();           // Claw auto release protection
  delay(10);
}

// Initialize all servo motors and set initial angle
void initServos() {
  servo1.attach(SERVO1_PIN);
  servo2.attach(SERVO2_PIN);
  servo3.attach(SERVO3_PIN);
  servo4.attach(SERVO4_PIN);
  
  servo1.write(servo1_angle);
  servo2.write(servo2_angle);
  servo3.write(servo3_angle);
  servo4.write(servo4_angle);
}

// Initialize ESP32 SoftAP WiFi
void initWiFi() {
  WiFi.softAP(ssid, password);
  IPAddress ip = WiFi.softAPIP();
  Serial.print("Control IP Address: ");
  Serial.println(ip);
}

// Handle web start moving request
void handleStart() {
  movingServo = server.arg("s").toInt();
  moveDir = server.arg("d").toInt();
  server.send(200);
}

// Handle web stop moving request
void handleStop() {
  movingServo = 0;
  moveDir = 0;
  server.send(200);
}

// Return current servo angles for web page refresh
void handleStatus() {
  String res = String(servo1_angle)+","+String(servo2_angle)+","+
               String(servo3_angle)+","+String(servo4_angle);
  server.send(200,"text/plain",res);
}

// Process movement command from web button
void handleWebMove() {
  if (movingServo == 0) return;
  switch(movingServo) {
    case 1:
      servo1_angle = constrain(servo1_angle + moveDir*ANGLE_STEP, MIN_ANGLE, MAX_ANGLE);
      setServo(servo1, servo1_angle, 1);
      break;
    case 2:
      // Limit servo2 max step even when controlled by web button
      servo2_angle = constrain(servo2_angle + moveDir*SERVO2_MAX_STEP_PER_LOOP, MIN_ANGLE, MAX_ANGLE);
      setServo(servo2, servo2_angle, 2);
      break;
    case 3:
      servo3_angle = constrain(servo3_angle + moveDir*ANGLE_STEP, MIN_ANGLE, MAX_ANGLE);
      setServo(servo3, servo3_angle, 3);
      break;
    case 4:
      if (clawProtected && moveDir == -1) break;
      if (clawProtected && moveDir == 1) {
        clawProtected = false;
      }
      servo4_angle = constrain(servo4_angle + moveDir*ANGLE_STEP, MIN_ANGLE1, MAX_ANGLE1);
      setServo(servo4, servo4_angle, 4);
      break;
  }
  delay(20);
}

// Sliding average filter for joystick Y (control servo2)
int filterJoy1Y(int rawVal){
  joy1YFilterBuf[filterIndex] = rawVal;
  filterIndex = (filterIndex + 1) % JOY2_FILTER_SAMPLE_CNT;
  long sum = 0;
  for(int i = 0; i < JOY2_FILTER_SAMPLE_CNT; i++) sum += joy1YFilterBuf[i];
  return sum / JOY2_FILTER_SAMPLE_CNT;
}

// Read joystick ADC value and control each servo
void readJoysticks() {
  int j1x = analogRead(JOY1_X_PIN);
  int j1yRaw = analogRead(JOY1_Y_PIN);
  int j1y = filterJoy1Y(j1yRaw); // Filter value for servo2
  int j2x = analogRead(JOY2_X_PIN);
  int j2y = analogRead(JOY2_Y_PIN);

  // Servo1 Base Rotation
  if (j1x > JOY_CENTER + JOY_THRESHOLD) servo1_angle++;
  else if (j1x < JOY_CENTER - JOY_THRESHOLD) servo1_angle--;
  servo1_angle = constrain(servo1_angle, MIN_ANGLE, MAX_ANGLE);
  setServo(servo1, servo1_angle, 1);

  // ========== Servo2 Upper Arm [Optimized Variable Step] ==========
  int err = j1y - JOY_CENTER;
  if(abs(err) > JOY_THRESHOLD){
    int step;
    // Larger deviation = bigger step; near dead zone use small step
    if(abs(err) > JOY_THRESHOLD * 2){
      step = SERVO2_BIG_STEP;
    }else{
      step = SERVO2_SMALL_STEP;
    }
    if(err > 0){
      servo2_angle += step;
    }else{
      servo2_angle -= step;
    }
  }
  servo2_angle = constrain(servo2_angle, MIN_ANGLE, MAX_ANGLE);
  setServo(servo2, servo2_angle, 2);

  // Servo3 Forearm, original logic unchanged
  if (j2x > JOY_CENTER + JOY_THRESHOLD) servo3_angle++;
  else if (j2x < JOY_CENTER - JOY_THRESHOLD) servo3_angle--;
  servo3_angle = constrain(servo3_angle, MIN_ANGLE, MAX_ANGLE);
  setServo(servo3, servo3_angle, 3);

  // Servo4 Claw
  if (j2y > JOY_CENTER + JOY_THRESHOLD) {
    if (clawProtected) {
      clawProtected = false;
    }
    servo4_angle++;
  } else if (j2y < JOY_CENTER - JOY_THRESHOLD && !clawProtected) {
    servo4_angle--;
  }
  servo4_angle = constrain(servo4_angle, MIN_ANGLE1, MAX_ANGLE1);
  setServo(servo4, servo4_angle, 4);
}

// Write angle to servo only when angle changed, avoid redundant PWM update
void setServo(Servo &servo, int &angle, int num) {
  static int last[5] = {90,90,90,90,90};
  if (angle == last[num]) return;
  last[num] = angle;
  servo.write(angle);
  if (num == 4 && angle == CLAW_CLOSE_ANGLE) {
    beep(3);
    clawCloseTime = millis();
  }
}

// Buzzer beep function
void beep(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(BUZZER_PIN, HIGH);
    delay(100);
    digitalWrite(BUZZER_PIN, LOW);
    delay(100);
  }
}

// Claw auto release protection after holding time
void protectClaw() {
  if (servo4_angle == CLAW_CLOSE_ANGLE && !clawProtected) {
    if (millis() - clawCloseTime >= HOLD_TIME) {
      servo4_angle = CLAW_RELEASE_ANGLE;
      servo4.write(servo4_angle);
      clawProtected = true;
    }
  }
}