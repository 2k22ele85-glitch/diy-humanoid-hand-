# Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Hardware Setup

1. **Connect servos to Raspberry Pi:**
   - Connect servo signal wires to GPIO pins (see README.md for pin mapping)
   - Connect servo power (5V) to external power supply
   - Connect servo ground to both power supply GND and Pi GND

2. **Connect camera:**
   - USB camera → USB port
   - OR Pi Camera Module → CSI port

### Step 2: Software Installation

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-opencv

# Install Python packages
pip3 install -r requirements.txt
```

### Step 3: Configuration

```bash
# Copy example environment file (if using AI)
cp .env.example .env

# Edit with your API keys (optional)
nano .env
```

### Step 4: Test Hardware

```bash
# Test camera
python3 test_camera.py

# Test servos
python3 test_servos.py

# Test AI (if configured)
python3 test_ai.py
```

### Step 5: Run the Application

```bash
python3 main.py
```

## First Time Use

1. **Position your hand** in front of the camera
2. The system will detect your hand and show landmarks
3. **Try gestures** like:
   - Open palm (all fingers open)
   - Fist (all fingers closed)
   - Peace sign (index and middle fingers up)
4. The robotic hand will mirror your gestures!

## Controls

- **Q** - Quit
- **R** - Reset servos
- **A** - Add custom gesture
- **L** - List gestures
- **I** - Get AI interpretation
- **SPACE** - Toggle recognition

## Troubleshooting

### Camera not detected
```bash
ls -l /dev/video*
# Update device_id in config.yaml
```

### Servos not moving
- Check GPIO connections
- Verify external power supply
- Run test_servos.py

### GPIO permission error
```bash
sudo usermod -a -G gpio $USER
sudo reboot
```

### MediaPipe not working
```bash
pip3 install mediapipe==0.10.0 --no-deps
pip3 install opencv-python numpy
```

## Tips for Best Results

1. **Lighting:** Use good lighting for better hand detection
2. **Background:** Plain background works best
3. **Distance:** Keep hand 30-60cm from camera
4. **Position:** Center your hand in the frame
5. **Calibration:** Adjust `min_detection_confidence` in config.yaml if needed

## Adding Custom Gestures

1. Press **A** during operation
2. Position your hand in desired gesture
3. Press **ENTER** to capture
4. Enter a name
5. Select an action
6. Done! Try your new gesture

## Next Steps

- Experiment with different gestures
- Train custom gestures for specific tasks
- Adjust servo angles in config.yaml
- Try AI interpretation with **I** key
- Check out advanced features in README.md

## Need Help?

- Read the full README.md
- Check troubleshooting section
- Run test scripts to diagnose issues
- Open an issue on GitHub

---

**Enjoy your DIY Humanoid Hand! 🤖✋**
