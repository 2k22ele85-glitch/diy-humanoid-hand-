# Hardware Wiring Guide

## Components List

### Required Components
- Raspberry Pi 4 (Model B, 2GB+ RAM recommended)
- USB Camera or Raspberry Pi Camera Module
- 5x Servo Motors (e.g., SG90, MG90S, or MG996R)
- External 5V/6V Power Supply (2A+ for servos)
- Breadboard or PCB
- Jumper wires (male-to-female)
- Common ground connection

### Optional Components
- 6th Servo for wrist rotation
- Capacitor (1000µF) for power smoothing
- Resistors (100-330Ω) for GPIO protection
- Power switch
- LED indicators
- Enclosure/chassis for the hand

## GPIO Pin Connections (BCM Mode)

### Servo Signal Pins (Default Configuration)

```
Raspberry Pi 4                    Servo Motors
GPIO Pins (BCM)                   Signal Wires
───────────────                   ────────────

GPIO 17  ────────────────────►   Thumb Servo
GPIO 27  ────────────────────►   Index Finger Servo
GPIO 22  ────────────────────►   Middle Finger Servo
GPIO 23  ────────────────────►   Ring Finger Servo
GPIO 24  ────────────────────►   Pinky Servo
GPIO 25  ────────────────────►   Wrist Rotation Servo (optional)
```

### Power Connections

```
External Power Supply             Servo Motors & Raspberry Pi
(5V DC, 2A minimum)              
──────────────────               

(+) 5V  ──────┬──────────────►   All Servo VCC (Red wires)
              │
              └──────────────►   (Optional) RPi 5V via buck converter
              
(-) GND  ──────┬──────────────►   All Servo GND (Brown/Black wires)
              │
              └──────────────►   RPi GND (Pin 6, 9, 14, 20, 25, 30, 34, 39)
```

**Important:** 
- Do NOT power servos from Raspberry Pi's 5V pins
- Always use external power supply for servos
- Common ground connection between RPi and servo power is essential

## Detailed Wiring Diagram

```
                    Raspberry Pi 4
                 ┌─────────────────┐
                 │                 │
                 │  ┌───────────┐  │
                 │  │  Camera   │  │
                 │  └───────────┘  │
                 │                 │
       GPIO 17 ──┤ o               │
       GPIO 27 ──┤ o               │
       GPIO 22 ──┤ o               │
       GPIO 23 ──┤ o               │
       GPIO 24 ──┤ o               │
       GPIO 25 ──┤ o               │
           GND ──┤ o               │
                 │                 │
                 └─────────────────┘
                          │
                          │ Common GND
                          │
         ┌────────────────┴────────────────┐
         │                                  │
         │        External 5V Power         │
         │          Supply (2A+)            │
         │                                  │
         └───┬──────────────────────────┬───┘
             │ +5V                  GND │
             │                          │
      ┌──────┴──────┬──────┬──────┬─────┴─────┬──────┐
      │             │      │      │           │      │
   ┌──┴──┐      ┌──┴──┐ ┌─┴───┐ ┌┴────┐  ┌───┴──┐ ┌─┴────┐
   │Thumb│      │Index│ │Mid  │ │Ring │  │Pinky │ │Wrist │
   │Servo│      │Servo│ │Servo│ │Servo│  │Servo │ │Servo │
   └──┬──┘      └──┬──┘ └──┬──┘ └──┬──┘  └───┬──┘ └──┬───┘
      │            │       │       │         │       │
    Signal       Signal  Signal  Signal   Signal  Signal
      │            │       │       │         │       │
   GPIO17      GPIO27  GPIO22  GPIO23    GPIO24  GPIO25
```

## Step-by-Step Wiring Instructions

### Step 1: Prepare the Servos

Each servo has 3 wires:
- **Brown/Black** = Ground (GND)
- **Red** = Power (VCC, 5V)
- **Orange/Yellow/White** = Signal (PWM)

### Step 2: Connect Servo Signals to GPIO

Using jumper wires (female-to-female or male-to-female):

1. **Thumb servo** signal → GPIO 17 (Pin 11)
2. **Index finger** signal → GPIO 27 (Pin 13)
3. **Middle finger** signal → GPIO 22 (Pin 15)
4. **Ring finger** signal → GPIO 23 (Pin 16)
5. **Pinky** signal → GPIO 24 (Pin 18)
6. **Wrist** signal → GPIO 25 (Pin 22) - optional

### Step 3: Connect Power Rails

1. Connect external power supply **+5V** to a power rail on breadboard
2. Connect external power supply **GND** to a ground rail on breadboard
3. Connect all servo **Red wires** to the +5V rail
4. Connect all servo **Brown/Black wires** to the GND rail

### Step 4: Common Ground Connection

**Critical:** Connect the breadboard GND rail to Raspberry Pi GND
- Use a jumper wire from breadboard GND to any RPi GND pin (e.g., Pin 6)

### Step 5: Camera Connection

**USB Camera:**
- Simply plug into any USB port on Raspberry Pi

**Raspberry Pi Camera Module:**
- Connect ribbon cable to CSI camera port
- Ensure cable orientation is correct (blue side facing ethernet port)
- Enable camera: `sudo raspi-config` → Interface Options → Camera

### Step 6: Optional Protection Circuit

For added GPIO protection (recommended):

```
GPIO Pin ──[100Ω - 330Ω Resistor]── Servo Signal Wire
```

Add resistor inline between GPIO pin and servo signal wire.

## Pin Reference Table

| Servo Motor    | GPIO (BCM) | Physical Pin | Servo Wire Color |
|----------------|------------|--------------|------------------|
| Thumb          | GPIO 17    | Pin 11       | Orange/Yellow    |
| Index Finger   | GPIO 27    | Pin 13       | Orange/Yellow    |
| Middle Finger  | GPIO 22    | Pin 15       | Orange/Yellow    |
| Ring Finger    | GPIO 23    | Pin 16       | Orange/Yellow    |
| Pinky          | GPIO 24    | Pin 18       | Orange/Yellow    |
| Wrist Rotation | GPIO 25    | Pin 22       | Orange/Yellow    |
| Ground         | GND        | Pins 6,9,14,20,25,30,34,39 | Brown/Black |

## Power Supply Considerations

### Calculating Power Requirements

- Each SG90 servo: ~100mA idle, ~500mA under load
- 5 servos max: 5 × 500mA = 2.5A
- Recommended: **5V 3A power supply**

### Power Supply Options

1. **AC to DC adapter:** 5V 3A wall adapter
2. **Battery pack:** 4× AA batteries (6V) with voltage regulator
3. **USB power bank:** 5V 2A+ (ensure it doesn't auto-shutoff)
4. **Buck converter:** Step down from 12V to 5V

## Safety Checklist

- [ ] External power supply for servos (not from RPi)
- [ ] Common ground between RPi and servo power
- [ ] Correct voltage (5V-6V for most hobby servos)
- [ ] Adequate current rating (2A+ for 5 servos)
- [ ] No reversed polarity
- [ ] Secure connections (no loose wires)
- [ ] Optional: GPIO protection resistors
- [ ] Optional: Capacitor across power supply
- [ ] Test each servo individually before connecting all

## Testing Individual Connections

Before running the full system, test each component:

### Test Single Servo
```python
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setup(17, GPIO.OUT)  # Test GPIO 17
pwm = GPIO.PWM(17, 50)
pwm.start(7.5)            # Center position
time.sleep(2)
pwm.ChangeDutyCycle(5)    # Min position
time.sleep(2)
pwm.ChangeDutyCycle(10)   # Max position
time.sleep(2)
pwm.stop()
GPIO.cleanup()
```

### Test Camera
```bash
# USB camera
python3 test_camera.py

# Pi Camera Module
raspistill -o test.jpg
```

## Troubleshooting Wiring Issues

### Servo Not Moving
- Check signal wire connection to correct GPIO pin
- Verify power supply is adequate
- Ensure common ground connection
- Test servo with another power source
- Check servo isn't mechanically blocked

### Servo Jittering
- Insufficient power supply current
- Add capacitor (1000µF) across power supply
- Separate power supply for servos

### Raspberry Pi Rebooting
- Servos drawing power from RPi pins
- Use external power supply only
- Check for short circuits

### Wrong Servo Responding
- Verify GPIO pin numbers in config.yaml
- Check BCM vs BOARD mode
- Trace physical wire connections

## Mechanical Assembly Tips

1. Mount servos securely to hand structure
2. Attach servo horns with included screws
3. Connect fishing line or flexible cable to fingers
4. Ensure smooth mechanical movement
5. Calibrate servo angle ranges in config.yaml
6. Test range of motion before final assembly

## Advanced: Adding Sensors

### Force Sensors (FSR)
- Connect to analog pins via ADC (e.g., MCP3008)
- Detect grip force feedback

### Position Sensors
- Potentiometers for finger angle feedback
- Connect via ADC for closed-loop control

### Current Sensors
- INA219 module on I2C bus
- Monitor servo current draw

---

**Always double-check connections before powering on!**
