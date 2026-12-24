from machine import Pin, ADC, PWM
import time
import network
import socket

# ---------------------- Pin Definition ----------------------
# Define servo control pins and buzzer pin
SERVO_PIN_1 = 4
SERVO_PIN_2 = 5
SERVO_PIN_3 = 6
SERVO_PIN_4 = 7
BUZZER_PIN = 10

# Define ADC pins for two joysticks
JOY1_X_PIN = ADC(Pin(0))
JOY1_Y_PIN = ADC(Pin(1))
JOY2_X_PIN = ADC(Pin(2))
JOY2_Y_PIN = ADC(Pin(3))

# Set ADC attenuation to 11dB, suitable for 0~3.3V input
JOY1_X_PIN.atten(ADC.ATTN_11DB)
JOY1_Y_PIN.atten(ADC.ATTN_11DB)
JOY2_X_PIN.atten(ADC.ATTN_11DB)
JOY2_Y_PIN.atten(ADC.ATTN_11DB)

# Servo PWM parameters
SERVO_FREQ = 50                # Standard servo frequency: 50Hz
DUTY_MIN = 25                  # Minimum PWM duty for servo
DUTY_MAX = 125                 # Maximum PWM duty for servo

# Angle limit configuration for each servo
MIN_ANGLE_123 = 0
MAX_ANGLE_123 = 180
MIN_ANGLE_4 = 6                # Due to assembly tolerances, the claw may close fully before the servo reaches 0°. 
                               # Here, the minimum rotation angle for servo 4 is set to 6°. 
                               # If the claw does not close completely when servo 4 reaches this minimum angle during your actual operation, 
                               # you may lower this value down to 0°.
MAX_ANGLE_4 = 135

# Claw trigger parameters
CLAW_CLOSE_ANGLE = 6           # This value must match MIN_ANGLE1. If you change the value of MIN_ANGLE1, be sure to update this value accordingly.
CLAW_RELEASE_ANGLE = CLAW_CLOSE_ANGLE + 1
HOLD_TIME = 1500               # Hold duration before auto release (ms)

DEAD_ZONE = 1200               # Joystick dead zone, ignore small drift
STEP_LIMIT = 4.0               # Max angle change per loop for smooth movement
WEB_STEP = 3.0                 # Angle increment when web button pressed

web_servo = 0                  # Selected servo index from web control, 0 = none
web_dir = 0                    # Direction from web: +1 / -1

def adc_to_4095(raw_u16):
    """
    Convert MicroPython ADC raw u16 reading (0~65535) to 0~4095 range
    Match Arduino analogRead scale requirement
    """
    return int(raw_u16 * 4095 / 65535)

def get_adc_center(adc_obj):
    """
    Calibrate joystick center value by sampling multiple times
    Return average center value for neutral position
    """
    sum_val = 0
    for _ in range(10):
        sum_val += adc_to_4095(adc_obj.read_u16())
        time.sleep_ms(2)
    return sum_val // 10

# Calibrate neutral center for each joystick axis
center_x1 = get_adc_center(JOY1_X_PIN)
center_y1 = get_adc_center(JOY1_Y_PIN)
center_x2 = get_adc_center(JOY2_X_PIN)
center_y2 = get_adc_center(JOY2_Y_PIN)

# Initial servo angle, set to middle position
angle1 = 90.0
angle2 = 90.0
angle3 = 90.0
angle4 = 90.0

# Initialize PWM objects for servos
servo1 = PWM(Pin(SERVO_PIN_1), freq=SERVO_FREQ)
servo2 = PWM(Pin(SERVO_PIN_2), freq=SERVO_FREQ)
servo3 = PWM(Pin(SERVO_PIN_3), freq=SERVO_FREQ)
servo4 = PWM(Pin(SERVO_PIN_4), freq=SERVO_FREQ)
buzzer = Pin(BUZZER_PIN, Pin.OUT)

def angle_to_duty(angle):
    """
    Convert target servo angle to PWM duty cycle
    Linear mapping from 0~180 degree to duty range
    """
    duty = int(DUTY_MIN + (angle / 180) * (DUTY_MAX - DUTY_MIN))
    return duty

def set_servo_angle(pwm_obj, angle, ang_min, ang_max):
    """
    Limit angle within safe range and apply PWM signal to servo
    Return clamped actual angle
    """
    a = max(ang_min, min(ang_max, angle))
    pwm_obj.duty(angle_to_duty(a))
    return a

def read_filtered(adc_obj):
    """
    Simple moving average filter to reduce ADC noise
    Return filtered ADC value scaled to 0~4095
    """
    total = 0
    for _ in range(5):
        total += adc_to_4095(adc_obj.read_u16())
        time.sleep_ms(1)
    return total // 5

def joy_to_target(raw_val, center):
    """
    Map joystick ADC value to target servo angle
    Return None if inside dead zone (no movement)
    """
    offset = raw_val - center
    if abs(offset) < DEAD_ZONE:
        return None

    if raw_val < center:
        span = center
        ratio = offset / span
        target = 90.0 + ratio * 90.0
    else:
        span = 4095 - center
        ratio = offset / span
        target = 90.0 + ratio * 90.0
    target = max(0.0, min(180.0, target))
    return target

def smooth_move(current, target):
    """
    Smooth angle transition, restrict single step size
    Avoid sudden servo jump and jitter
    """
    if target is None:
        return current
    diff = target - current
    if diff > STEP_LIMIT:
        return current + STEP_LIMIT
    elif diff < -STEP_LIMIT:
        return current - STEP_LIMIT
    return target

def buzzer_three_beep():
    """
    Trigger 3 short beeps when claw close condition is reached
    Audio feedback signal
    """
    for _ in range(3):
        buzzer.on()
        time.sleep_ms(100)
        buzzer.off()
        time.sleep_ms(100)

# HTML web page for robotic arm control
HTML = """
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
"""

# AP Access Point initialization
try:
    ap = network.WLAN(network.WLAN.IF_AP)
except Exception:
    ap = network.WLAN(network.AP_IF)

ap.active(True)
ap.config(ssid="RoboticArm", password="12345678")
# Wait until AP is fully active
while not ap.active():
    time.sleep_ms(100)
ip_info = ap.ifconfig()
print("AP ready, IP:", ip_info[0])

# Initialize non-blocking web socket server
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)
s.setblocking(False)
print("Web server listening on 0.0.0.0:80")

# Move servos to home position after power on
angle1 = set_servo_angle(servo1, angle1, MIN_ANGLE_123, MAX_ANGLE_123)
angle2 = set_servo_angle(servo2, angle2, MIN_ANGLE_123, MAX_ANGLE_123)
angle3 = set_servo_angle(servo3, angle3, MIN_ANGLE_123, MAX_ANGLE_123)
angle4 = set_servo_angle(servo4, angle4, MIN_ANGLE_4, MAX_ANGLE_4)
time.sleep_ms(500)
print("Cal centers: ", center_x1, center_y1, center_x2, center_y2)

# Claw finite state machine
# IDLE: ready for joystick / web command
# HOLD: keep closed after trigger, wait for auto release
# RELEASE: transition state, return to IDLE
claw_state = "IDLE"
claw_start_tick = 0

# Main program loop
while True:
    now = time.ticks_ms()

    # Non-blocking web server handler
    try:
        conn, addr = s.accept()
        conn.setblocking(False)
        try:
            req = conn.recv(1024).decode()
            if "GET /start" in req:
                qs = req.split("?")[1].split(" ")[0]
                params = {}
                for kv in qs.split("&"):
                    k, v = kv.split("=")
                    params[k] = int(v)
                web_servo = params.get("s", 0)
                web_dir = params.get("d", 0)
                resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nOK"
            elif "GET /stop" in req:
                web_servo = 0
                web_dir = 0
                resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nOK"
            elif "GET /status" in req:
                status_str = f"{angle1:.0f},{angle2:.0f},{angle3:.0f},{angle4:.0f}"
                resp = ("HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\n" + status_str).encode()
            else:
                resp = ("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + HTML).encode()
            conn.sendall(resp)
        except Exception:
            pass
        finally:
            conn.close()
    except OSError:
        pass

    # Read filtered joystick values every loop
    j1x = read_filtered(JOY1_X_PIN)
    j1y = read_filtered(JOY1_Y_PIN)
    j2x = read_filtered(JOY2_X_PIN)
    j2y = read_filtered(JOY2_Y_PIN)

    # Convert ADC reading to target servo angle
    t1 = joy_to_target(j1x, center_x1)
    t2 = joy_to_target(j1y, center_y1)
    t3 = joy_to_target(j2x, center_x2)
    t4 = joy_to_target(j2y, center_y2)

    # Axis 1~3: follow joystick target when valid
    if t1 is not None:
        angle1 = smooth_move(angle1, t1)
    if t2 is not None:
        angle2 = smooth_move(angle2, t2)
    if t3 is not None:
        angle3 = smooth_move(angle3, t3)

    # Apply web control increment for axis 1~3
    if web_servo == 1:
        angle1 += web_dir * WEB_STEP
    elif web_servo == 2:
        angle2 += web_dir * WEB_STEP
    elif web_servo == 3:
        angle3 += web_dir * WEB_STEP

    # Claw state machine logic
    if claw_state == "IDLE":
        if t4 is not None:
            angle4 = smooth_move(angle4, t4)
        if web_servo == 4:
            angle4 += web_dir * WEB_STEP
        # Trigger close action and buzzer feedback
        if angle4 <= CLAW_CLOSE_ANGLE:
            buzzer_three_beep()
            claw_state = "HOLD"
            claw_start_tick = now
    elif claw_state == "HOLD":
        # Auto release after preset hold time
        if time.ticks_diff(now, claw_start_tick) >= HOLD_TIME:
            angle4 = CLAW_RELEASE_ANGLE
            claw_state = "RELEASE"
    elif claw_state == "RELEASE":
        claw_state = "IDLE"

    # Output final angle to each servo
    angle1 = set_servo_angle(servo1, angle1, MIN_ANGLE_123, MAX_ANGLE_123)
    angle2 = set_servo_angle(servo2, angle2, MIN_ANGLE_123, MAX_ANGLE_123)
    angle3 = set_servo_angle(servo3, angle3, MIN_ANGLE_123, MAX_ANGLE_123)
    angle4 = set_servo_angle(servo4, angle4, MIN_ANGLE_4, MAX_ANGLE_4)

    # Serial debug print: joystick raw value + servo angle + state
    print("J:{:4d} {:4d} {:4d} {:4d} | A:{:3.0f} {:3.0f} {:3.0f} {:3.0f} | STATE:{}".format(
        j1x, j1y, j2x, j2y,
        angle1, angle2, angle3, angle4,
        claw_state
    ))
    time.sleep_ms(20)