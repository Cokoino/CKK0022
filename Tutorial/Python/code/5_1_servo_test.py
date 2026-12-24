# Import required MicroPython built-in modules
# Pin: Configure GPIO output pins
# PWM: Generate PWM signal for servo position control
# time: Provide accurate delay function
from machine import Pin, PWM
from time import sleep_ms

# -------------------------- Pin & Parameter Configuration --------------------------
# Define servo control pins
SERVO1_PIN = 4
SERVO2_PIN = 5
SERVO3_PIN = 6
SERVO4_PIN = 7

# Define initial center angle for all servos (90 degrees)
servo1_angle = 90
servo2_angle = 90
servo3_angle = 90
servo4_angle = 90

# Standard servo PWM parameters (50Hz frequency for analog servos)
FREQ = 50

# -------------------------- Servo Initialization --------------------------
# Create PWM objects for four servos
servo1 = PWM(Pin(SERVO1_PIN), freq=FREQ)
servo2 = PWM(Pin(SERVO2_PIN), freq=FREQ)
servo3 = PWM(Pin(SERVO3_PIN), freq=FREQ)
servo4 = PWM(Pin(SERVO4_PIN), freq=FREQ)

def servo_write(servo, angle):
    """
    Convert target angle (0-180°) to servo PWM duty cycle
    Standard analog servo duty range: 400us(0°) ~ 2400us(180°)
    """
    min_duty = 20    # Corresponds to 0 degree
    max_duty = 120   # Corresponds to 180 degree
    duty = int(min_duty + (angle / 180) * (max_duty - min_duty))
    servo.duty(duty)

# Set all servos to initial 90° center position
servo_write(servo1, servo1_angle)
servo_write(servo2, servo2_angle)
servo_write(servo3, servo3_angle)
servo_write(servo4, servo4_angle)

# -------------------------- Main Program Loop --------------------------
# Infinite loop, consistent with Arduino loop() function
if __name__ == "__main__":
    while True:
        # Servo1 sweep from 0° to 180°
        for i in range(0, 181):
            servo_write(servo1, i)
            sleep_ms(15)
        
        # Servo1 sweep from 180° back to 0°
        for i in range(180, -1, -1):
            servo_write(servo1, i)
            sleep_ms(15)