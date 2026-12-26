from evdev import InputDevice, categorize, ecodes

device = InputDevice('/dev/input/event4')

print("Controller:", device.name)
print("Capabilities:", device.capabilities(verbose=True))

print("\nMove the joysticks and press buttons...")

for event in device.read_loop():

    if event.type == ecodes.EV_ABS:
        print(categorize(event))

    elif event.type == ecodes.EV_KEY:
        print(categorize(event))
