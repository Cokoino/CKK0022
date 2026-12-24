# Import required MicroPython built-in modules
# Pin: Configure GPIO output pins for servo control
# PWM: Generate standard 50Hz PWM signal to drive analog servos
# time_ms: Implement millisecond delay function
from machine import Pin, PWM
from time import sleep_ms

# -------------------------- Pin Configuration --------------------------
# Define control pins for four servo motors
SERVO1_PIN = 4
SERVO2_PIN = 5
SERVO3_PIN = 6
SERVO4_PIN = 7

# Standard analog servo operating frequency (50Hz)
SERVO_FREQ = 50

# -------------------------- Servo Angle Conversion Function --------------------------
def servo_set_angle(servo_pwm, angle):
    """
    Convert 0-180 degree angle to PWM duty cycle for standard analog servo
    Servo parameter range: 0° = 20 duty, 180° = 120 duty
    """
    min_duty = 20
    max_duty = 120
    duty_value = int(min_duty + (angle / 180) * (max_duty - min_duty))
    servo_pwm.duty(duty_value)

# -------------------------- Hardware Initialization (Setup Equivalent) --------------------------
# Initialize PWM objects for all servos
myservo1 = PWM(Pin(SERVO1_PIN), freq=SERVO_FREQ)
myservo2 = PWM(Pin(SERVO2_PIN), freq=SERVO_FREQ)
myservo3 = PWM(Pin(SERVO3_PIN), freq=SERVO_FREQ)
myservo4 = PWM(Pin(SERVO4_PIN), freq=SERVO_FREQ)

# 100ms startup delay to stabilize servo hardware state
sleep_ms(100)

# -------------------------- Main Program Loop (Loop Equivalent) --------------------------
# Infinite loop for continuous servo position locking
while True:
    # Set all four servos to 90 degrees center position
    servo_set_angle(myservo1, 90)
    servo_set_angle(myservo2, 90)
    servo_set_angle(myservo3, 90)
    servo_set_angle(myservo4, 90)

    # Keep position for 1000ms before next refresh
    sleep_ms(1000)