# Import required MicroPython built-in modules
# Pin: Used to configure and control GPIO output pins
# sleep_ms: Used to implement precise millisecond delay
from machine import Pin
from time import sleep_ms

# -------------------------- Pin Configuration --------------------------
# Define buzzer control pin as GPIO10 and set to output mode
BUZZER_PIN = Pin(10, Pin.OUT)

# Initialize buzzer to low level (buzzer off) after power on
# Equivalent to Arduino setup() initialization logic
BUZZER_PIN.value(0)

# -------------------------- Main Program Loop --------------------------
# Infinite loop, consistent with Arduino loop() function
while True:
    # Loop 30 times to realize intermittent buzzer beep
    for i in range(30):
        # Set pin high level, activate active buzzer (beep on)
        BUZZER_PIN.value(1)
        # Keep beep state for 100 milliseconds
        sleep_ms(100)
        
        # Set pin low level, stop buzzer sound (beep off)
        BUZZER_PIN.value(0)
        # Keep silent state for 100 milliseconds
        sleep_ms(100)