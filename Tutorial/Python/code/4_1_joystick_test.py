# Joystick reading demo for Thonny + MicroPython
# Output value range: 0 ~ 4095

from machine import ADC
import time

# Define joystick analog pins
JOY1_X_PIN = ADC(0)
JOY1_Y_PIN = ADC(1)
JOY2_X_PIN = ADC(2)
JOY2_Y_PIN = ADC(3)

# Set ADC attenuation to get full range (0 ~ 4095)
JOY1_X_PIN.atten(ADC.ATTN_11DB)
JOY1_Y_PIN.atten(ADC.ATTN_11DB)
JOY2_X_PIN.atten(ADC.ATTN_11DB)
JOY2_Y_PIN.atten(ADC.ATTN_11DB)

def read_joystick(adc_obj):
    # Read raw adc value and clamp to 0 ~ 4095
    raw_val = adc_obj.read()
    if raw_val < 0:
        raw_val = 0
    elif raw_val > 4095:
        raw_val = 4095
    return raw_val

while True:
    j1_x = read_joystick(JOY1_X_PIN)
    j1_y = read_joystick(JOY1_Y_PIN)
    j2_x = read_joystick(JOY2_X_PIN)
    j2_y = read_joystick(JOY2_Y_PIN)

    print("Joystick1_axis-X_value:", j1_x)
    print("Joystick1_axis-Y_value:", j1_y)
    print("Joystick2_axis-X_value:", j2_x)
    print("Joystick2_axis-Y_value:", j2_y)
    print("-" * 30)

    time.sleep(0.1)