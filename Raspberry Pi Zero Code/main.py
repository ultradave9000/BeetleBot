# v0.14
# 28 Nov 26

# Code for Pi Zero 2W
# Interfaces with Pimoroni Servo 2040 via I2C

#Roles:

# Pi:
    # Read joypad
    # Gait control
    # IK


# Servo 2040: (address 0x42)
    # Interpolation / smoothing?
    # Drive servos

# INA260: (address 0x40)
    # Current and Voltage monitoring
    
# Squid LED:
    # Operator feedback


#import math
from INA260_MINIMAL import INA260 # Charkster's minimal package for the INA260 https://github.com/charkster/INA260
from evdev import InputDevice
from numpy import clip # clamps a number between upper and lower bound
import asyncio # asynchronous functions
#import time
from smbus2 import SMBus # i2c (low level for communication with I2CTarget on Servo 2040)
from gpiozero import RGBLED # for Squid LED (see info here https://gpiozero.readthedocs.io/en/stable/api_output.html#rgbled)
from colorzero import Color # colour library for referencing convenient colours

from servo2040 import Servo2040 # custom servo class for Pimoroni Servo2040 board
from controller import Controller # customer controller class for PS3 controller

# ============================================================
# Configuration
# ============================================================

# I2C
#I2C_BUS = 1
SERVO2040_ADDRESS = 0x42
INA260_ADDRESS = 0x40
I2C_BUS = SMBus(1) # initiate I2C bus for INA260 and Servo2040 communication
i2c_lock = asyncio.Lock()

# Servos
NUM_SERVOS = 18
REG_SERVO_START = 0x00
REG_ENABLE_MASK = 0x20
REG_STATUS = 0x30
REG_VERSION = 0x31

# Servo2040 Board
servo = Servo2040(I2C_BUS, SERVO2040_ADDRESS, NUM_SERVOS, REG_SERVO_START, REG_ENABLE_MASK, REG_STATUS, REG_VERSION)

# INA260
ina260 = INA260(I2C_BUS, INA260_ADDRESS);
ina260.reset_chip()

# Squid LED:
led = RGBLED(18, 23, 24) # numbers are the GPIO (broadcom) pins
eye_colour = Color('black') # initial mode colour
led.off() 

# Battery
BATTERY_CELLS = 2
MIN_CELL_VOLTAGE = 3.4
MAX_CELL_VOLTAGE = 4.2
WARN_CELL_VOLTAGE = 3.6
ALARM_CELL_VOLTAGE = 3.4
VOLTAGE_MONITOR_INTERVAL = 10 # seconds
CURRENT_MONITOR_INTERVAL = 0.1  # seconds

# PS3 Controller
CONTROLLER_DEVICE = "/dev/input/event4"
DEAD_ZONE = 0.08
AXIS_RANGE = 127.5
try:
    device = InputDevice(CONTROLLER_DEVICE) # an evdev InputDevice object
    controller = Controller(device, DEAD_ZONE, AXIS_RANGE) # my custom controller class
except:
    print("PS3 controller not connected")
    controller = False


# ============================================================
# Helper Functions
# ============================================================

def calc_batt_level(battery_voltage):
    # Calculate battery stored energy level based on online curve-fitted formala for LiPo cell
    
    cell_voltage = battery_voltage / BATTERY_CELLS # ensure the voltage is taken on a per-cell basis
    volt_range = MAX_CELL_VOLTAGE - MIN_CELL_VOLTAGE
    battery_percent = (cell_voltage - MIN_CELL_VOLTAGE) / volt_range
    
    return clip(battery_percent, 0.0, 1.0)


def percent_colour_scale(percent):
    # Convert a percentage to a green to yellow to red colour
    
    pct_diff = 1.0 - percent
    red_level = min(1, pct_diff * 2)
    green_level = min(1, percent * 2)
    colour = (red_level, green_level, 0)

    return colour


# ============================================================
# Asynchronous Functions
# ============================================================


async def monitor_voltage():
   # use ina260 to monitor voltage, and update LED accoring to % remaining
   # LED blinks a colour relating to battery voltage, and also blinks medium and fast red corresponding to low volt warn and alarm
   
   # NB new led.blink commands replace prior ones.
   
    await asyncio.sleep(1) # INA260 seems to need a short while to wake up.  so pause a second when running this
    
    voltage_alarm = False
    voltage_warn = False
    if eye_colour != None:
        blink_off_colour = eye_colour
    else:
        blink_off_colour = Color('black')
    
    while True:

        batt_voltage = ina260.get_bus_voltage()
        batt_percent = calc_batt_level(batt_voltage)
        voltage_colour = percent_colour_scale(batt_percent)

        print("Battery voltage:", round(batt_voltage, 2), "v (", round(batt_percent * 100), "%)")
        
        if batt_voltage < ALARM_CELL_VOLTAGE * BATTERY_CELLS:
            if voltage_alarm == False:
                led.blink(on_time = 0.25, off_time = 0.25, on_color = Color('red'), off_color = blink_off_colour) 
                voltage_alarm = True
                voltage_warn = False
        elif batt_voltage < WARN_CELL_VOLTAGE * BATTERY_CELLS:
            if voltage_warn == False:
                led.blink(on_time = 0.25, off_time = 1, on_color = Color('red'), off_color = blink_off_colour) 
                voltage_warn = True
                voltage_alarm = False
        else:
            voltage_warn = False
            voltage_alarm = False
            led.blink(on_time = 0.25, off_time = 2, on_color = voltage_colour, off_color = blink_off_colour)

        await asyncio.sleep(VOLTAGE_MONITOR_INTERVAL)


async def monitor_current():
   # use ina260 to monitor current.  Placeholder
        
    #current_alarm = False
    #current_warn = False
    peak_current = 0

    while True:

        current = ina260.get_current()
        if current > peak_current:
            peak_current = current
            # not sure what to do with this info just yet
        await asyncio.sleep(CURRENT_MONITOR_INTERVAL)


async def monitor_controller():
    # Check the status of controller inputs.  Updates the controller object accordingly
   
    #separate axes and buttons in the controller class. axes are continuously read; buttons return something only when a button is pressed?    
          
    async for event in device.async_read_loop():
        controller.read_inputs(event)
        

async def user_inputs():
    while True:

        #if controller.triangle == True:
            #pass
        #print(controller.left_x)
        servo.set_servo(0, controller.left_x * 60)
        await asyncio.sleep(0.05)




# ============================================================
# Main sequence
# ============================================================

async def main():
   
   # replace some of this stuff with a 'startup' function
   
    global eye_colour
    eye_colour = Color('blue') # eventually this will correspond to operating mode (or something)


    # Print some basic status info
    try:
        version = servo.get_version()
        print(
            "Protocol version: {}"
            .format(version)
        )

        status = servo.get_status()
        print(
            "Status: 0x{:02X}"
            .format(status)
        )
    
    except:
        print("Problem getting Servo 2040 status")

    
    # Commence asynchonous tasks
    async_tasks = []
    
    async_tasks.append(asyncio.create_task(monitor_voltage())) 
    
    if controller: # create following tasks only if a controller is connected
        async_tasks.append(asyncio.create_task(monitor_controller()))
        async_tasks.append(asyncio.create_task(user_inputs()))
    
    try:
        await asyncio.gather(*async_tasks) # runs multiple tasks concurrently
    

    finally:
        print("Stopping the programme")
        led.off()
        for task in async_tasks:
            task.cancel()
        servo.disable_all()
        servo.close()
        controller.disconnect()
        


if __name__ == "__main__":
    # this section runs only if the python script is called directly (instead of when imported as a module in another script)
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Program terminated")
    
