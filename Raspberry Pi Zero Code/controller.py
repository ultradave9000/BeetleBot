from evdev import ecodes # for reading controller

# ===========================================================================
# Controller Class
# ===========================================================================

# v0.2
# 21 Nov 26

#Constatnts for PS3 SIXAXIS
AXIS_RANGE = 127.5


class Controller:

    def __init__(self, device, dead_zone, axis_range):
        
        self.connected = False
        self.dead_zone = dead_zone
        self.axis_range = axis_range
        #put Try here
        
        self.device = device # an evdev InputDevice object
        self.initialise_values()
        self.connected = True
        print("Connected to:", self.device.name)
        

    def disconnect(self):
        self.initialise_values() # make sure everything set to zero to avoid bot continuing on last input
        # not sure if we actually need to end the InputDevice object here?
        self.connected = False
        print(self.device.name, "disconnected")


    def initialise_values(self):
        # Set all iputs to zero / false
    
        self.left_x = 0.0
        self.left_y = 0.0
        self.right_x = 0.0
        self.right_y = 0.0

        self.cross = False
        self.circle = False
        self.square = False
        self.triangle = False
        
        self.up = False
        self.down = False
        self.left = False
        self.right = False

        self.l1 = False
        self.r1 = False
        self.l2 = False
        self.r2 = False

        self.start = False
        self.select = False
        
    def read_inputs(self, event):
        # read controller axes and buttons and store them in variables
        
        if event.type == ecodes.EV_ABS:

            if event.code == ecodes.ABS_X:
                self.left_x = self.process_axis(event.value)

            elif event.code == ecodes.ABS_Y:
                self.left_y = event.value / 32767.0

            elif event.code == ecodes.ABS_RX:
                self.right_x = event.value / 32767.0

            elif event.code == ecodes.ABS_RY:
                self.right_y = event.value / 32767.0
            
            return 1

        elif event.type == ecodes.EV_KEY:

            pressed = event.value == 1 # so False if released (value=0) or held (value=2), True if pressed (value=1)
            #print(pressed)
            if event.code == ecodes.BTN_SOUTH:
                self.cross = pressed

            elif event.code == ecodes.BTN_EAST:
                self.circle = pressed

            elif event.code == ecodes.BTN_WEST:
                self.square = pressed

            elif event.code == ecodes.BTN_NORTH:
                self.triangle = pressed

            elif event.code == ecodes.BTN_TL:
                self.l1 = pressed

            elif event.code == ecodes.BTN_TR:
                self.r1 = pressed
            

    def process_axis(self, value):
        # Process a PS3 controller analague input, to give a value -1 to 1 with a deadzone
        
        # centre around 0
        v = value - self.axis_range 

        # scale -1 to 1
        v = v / self.axis_range

        # incorporate deadzone:
        if v >= -self.dead_zone and v <= self.dead_zone:
            v = 0
        elif v < 0:
            v = v + self.dead_zone # ensure starts at zero
            v = v * (1 / (1 - self.dead_zone)) # scale to 1 at max extent
        elif v > 0:
            v = v - self.dead_zone
            v = v * (1 / (1 - self.dead_zone))
        
        return v    



