# Import required MicroPython built-in modules
# Pin: Used to configure and control GPIO pins
# sleep: Used to implement delay function (unit: second)
from machine import Pin
from time import sleep

# -------------------------- Pin Configuration --------------------------
# Define D4 LED pin as GPIO12, set as output mode
D4_Pin = Pin(12, Pin.OUT)
# Define D5 LED pin as GPIO13, set as output mode
D5_Pin = Pin(13, Pin.OUT)

# -------------------------- Main Program Loop --------------------------
# Infinite loop, equivalent to Arduino loop() function
# Program runs repeatedly after power-on initialization
while True:
    # Set D4 and D5 pin level HIGH, turn on two LEDs simultaneously
    D4_Pin.value(1)
    D5_Pin.value(1)
    
    # Keep LED on state for 1000 milliseconds (1 second)
    sleep(1)
    
    # Set D4 and D5 pin level LOW, turn off two LEDs simultaneously
    D4_Pin.value(0)
    D5_Pin.value(0)
    
    # Keep LED off state for 1000 milliseconds (1 second)
    sleep(1)