# Troubleshooting Guide

## Common Issues and Solutions

### Camera Issues

#### Problem: Camera not detected

**Symptoms:**
- Error: "Could not open camera 0"
- Black screen in video window

**Solutions:**

1. **Check camera connection**
   ```bash
   ls -l /dev/video*
   ```
   Should show `/dev/video0` or similar

2. **Try different device IDs**
   Edit `config.yaml`:
   ```yaml
   camera:
     device_id: 1  # Try 0, 1, 2, etc.
   ```

3. **Test with fswebcam**
   ```bash
   sudo apt-get install fswebcam
   fswebcam test.jpg
   ```

4. **For Pi Camera Module**
   ```bash
   sudo raspi-config
   # Navigate to: Interface Options -> Camera -> Enable
   sudo reboot
   ```

5. **Check permissions**
   ```bash
   sudo usermod -a -G video $USER
   # Log out and back in
   ```

---

### GPIO/Servo Issues

#### Problem: Servos not moving

**Symptoms:**
- No servo movement
- Servos jittering
- Error messages about GPIO

**Solutions:**

1. **Check GPIO permissions**
   ```bash
   groups $USER
   # Should include 'gpio' group
   
   # If not:
   sudo usermod -a -G gpio $USER
   sudo reboot
   ```

2. **Verify wiring**
   - Check signal wire connected to correct GPIO pin
   - Verify servo power from external supply (NOT from Pi)
   - Ensure common ground between Pi and servo power

3. **Test single servo**
   ```python
   import RPi.GPIO as GPIO
   import time
   
   GPIO.setmode(GPIO.BCM)
   GPIO.setup(17, GPIO.OUT)
   pwm = GPIO.PWM(17, 50)
   pwm.start(7.5)
   time.sleep(2)
   pwm.stop()
   GPIO.cleanup()
   ```

4. **Check power supply**
   - Use 5V 2A+ power supply for servos
   - Don't power servos from Pi's 5V pins
   - Check voltage with multimeter

5. **Update config.yaml**
   Verify GPIO pin numbers:
   ```yaml
   servos:
     thumb:
       pin: 17  # BCM numbering
   ```

#### Problem: Servo jittering

**Solutions:**

1. **Add capacitor** (1000µF) across power supply
2. **Check power supply current** (need 2A+ for 5 servos)
3. **Increase action_cooldown** in code
4. **Use separate power supply** for each servo

---

### MediaPipe Issues

#### Problem: MediaPipe not installing

**Symptoms:**
- `pip install mediapipe` fails
- ImportError for mediapipe

**Solutions:**

1. **Update pip and setuptools**
   ```bash
   pip3 install --upgrade pip setuptools wheel
   ```

2. **Install with specific version**
   ```bash
   pip3 install mediapipe==0.10.0
   ```

3. **For Raspberry Pi OS (32-bit)**
   ```bash
   # MediaPipe may not have 32-bit ARM builds
   # Consider using Raspberry Pi OS (64-bit)
   ```

4. **Install dependencies manually**
   ```bash
   sudo apt-get install python3-opencv
   pip3 install numpy
   pip3 install mediapipe --no-deps
   ```

#### Problem: Hand not detected

**Symptoms:**
- No hand landmarks shown
- Camera works but no detection

**Solutions:**

1. **Improve lighting**
   - Use bright, even lighting
   - Avoid backlighting

2. **Adjust detection confidence**
   Edit `config.yaml`:
   ```yaml
   mediapipe:
     min_detection_confidence: 0.5  # Lower threshold
   ```

3. **Check hand distance**
   - Keep hand 30-60cm from camera
   - Ensure hand fully visible in frame

4. **Use plain background**
   - Avoid cluttered backgrounds
   - Use solid color background

5. **Try different model complexity**
   ```yaml
   mediapipe:
     model_complexity: 0  # Lighter model
   ```

---

### AI API Issues

#### Problem: AI API not working

**Symptoms:**
- "AI assistant not available"
- API errors

**Solutions:**

1. **Check API key**
   ```bash
   cat .env
   # Verify GEMINI_API_KEY or OPENAI_API_KEY is set
   ```

2. **Get API key**
   - Gemini: https://makersuite.google.com/app/apikey
   - OpenAI: https://platform.openai.com/api-keys

3. **Test API**
   ```bash
   python3 test_ai.py
   ```

4. **Check internet connection**
   ```bash
   ping google.com
   ```

5. **Install required packages**
   ```bash
   pip3 install google-generativeai  # For Gemini
   pip3 install openai               # For OpenAI
   ```

6. **Check quota/billing**
   - Verify API key is active
   - Check account has credits/quota

---

### Performance Issues

#### Problem: Low FPS / Laggy

**Solutions:**

1. **Reduce camera resolution**
   ```yaml
   camera:
     width: 320
     height: 240
   ```

2. **Use lighter MediaPipe model**
   ```yaml
   mediapipe:
     model_complexity: 0
   ```

3. **Disable display features**
   ```yaml
   display:
     show_landmarks: false
     show_connections: false
   ```

4. **Track fewer hands**
   ```yaml
   mediapipe:
     max_num_hands: 1
   ```

5. **Overclock Raspberry Pi** (careful!)
   ```bash
   sudo raspi-config
   # Performance Options -> Overclock
   ```

6. **Close other applications**
   ```bash
   # Free up system resources
   top
   # Press 'k' and enter PID to kill processes
   ```

---

### System Issues

#### Problem: Raspberry Pi rebooting

**Symptoms:**
- Random reboots during operation
- Undervoltage warnings

**Solutions:**

1. **Use proper power supply**
   - Official Raspberry Pi 4 power supply (5V 3A)
   - USB-C cable in good condition

2. **Don't power servos from Pi**
   - Use external power supply
   - Common ground required

3. **Check for shorts**
   - Inspect wiring
   - Use multimeter to check continuity

4. **Add cooling**
   - Heatsinks on CPU
   - Small fan for active cooling

#### Problem: Permission denied errors

**Solutions:**

1. **Fix GPIO permissions**
   ```bash
   sudo usermod -a -G gpio $USER
   ```

2. **Fix camera permissions**
   ```bash
   sudo usermod -a -G video $USER
   ```

3. **Log out and back in**
   ```bash
   # After adding to groups
   logout
   ```

4. **Run with sudo** (not recommended)
   ```bash
   sudo python3 main.py
   ```

---

### Software Issues

#### Problem: Module import errors

**Symptoms:**
- ImportError or ModuleNotFoundError
- "No module named 'cv2'" etc.

**Solutions:**

1. **Reinstall packages**
   ```bash
   pip3 install -r requirements.txt --force-reinstall
   ```

2. **Check Python version**
   ```bash
   python3 --version  # Should be 3.7+
   ```

3. **Use virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Install system packages**
   ```bash
   sudo apt-get install python3-opencv python3-yaml
   ```

#### Problem: Config file errors

**Symptoms:**
- "Error loading config.yaml"
- YAML parsing errors

**Solutions:**

1. **Validate YAML syntax**
   ```bash
   python3 -c "import yaml; yaml.safe_load(open('config.yaml'))"
   ```

2. **Check indentation**
   - Use spaces, not tabs
   - Consistent 2-space indentation

3. **Restore default config**
   ```bash
   git checkout config.yaml
   ```

---

### Gesture Recognition Issues

#### Problem: Gestures not recognized

**Solutions:**

1. **Check finger states**
   - Enable display to see detected states
   - Compare with gesture definitions

2. **Adjust finger detection**
   - May need to modify `_get_finger_states()` in `hand_tracker.py`
   - Depends on hand size and camera angle

3. **Use closest match**
   - Try `find_closest_gesture()` with lower threshold

4. **Train custom gestures**
   - Press 'A' in application
   - Train gestures that work for your hand

5. **Improve hand positioning**
   - Face palm toward camera
   - Spread fingers clearly
   - Keep hand flat

---

### Debugging Tips

#### Enable verbose logging

Add to your script:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### Check system resources

```bash
# CPU usage
top

# Memory
free -h

# Temperature
vcgencmd measure_temp

# Throttling
vcgencmd get_throttled
```

#### Test components individually

```bash
python3 test_camera.py   # Test camera only
python3 test_servos.py   # Test servos only
python3 test_ai.py       # Test AI API only
```

#### Run in simulation mode

If you don't have hardware connected, the system will run in simulation mode:
- Servo movements are printed to console
- Good for testing gesture recognition logic

---

### Getting Help

If issues persist:

1. **Check documentation**
   - README.md
   - API_DOCUMENTATION.md
   - WIRING_GUIDE.md

2. **Run diagnostics**
   ```bash
   python3 -c "
   import cv2
   import yaml
   print('OpenCV:', cv2.__version__)
   print('Config:', yaml.safe_load(open('config.yaml')).keys())
   "
   ```

3. **Open GitHub issue**
   - Describe the problem
   - Include error messages
   - System info (OS, Python version)
   - Steps to reproduce

4. **Community support**
   - Raspberry Pi forums
   - OpenCV/MediaPipe communities
   - Stack Overflow

---

## Error Messages Reference

| Error Message | Cause | Solution |
|--------------|-------|----------|
| "Could not open camera" | Camera not connected | Check USB/CSI connection |
| "GPIO setup error" | Permission issue | Add user to gpio group |
| "No module named 'mediapipe'" | Package not installed | `pip3 install mediapipe` |
| "API key not set" | Missing .env file | Copy .env.example to .env |
| "Hand not detected" | Detection issue | Improve lighting, adjust config |
| "Servo not found" | Config mismatch | Check servo names in config |
| "PWM error" | GPIO conflict | Check pin isn't used elsewhere |
| "Import error: RPi.GPIO" | Not on Raspberry Pi | Normal, runs in simulation mode |

---

## Prevention Tips

1. **Regular backups** of custom_gestures.json
2. **Test after each change** to config.yaml
3. **Use external power** for all servos
4. **Proper shutdown** with cleanup()
5. **Monitor temperature** during extended use
6. **Keep software updated** but test after updates
7. **Document modifications** you make
8. **Start simple** then add complexity

---

**Still having issues? Open a GitHub issue with:**
- Full error message
- Output of `python3 --version`
- Output of `uname -a`
- Contents of config.yaml (if relevant)
- Steps you've already tried
