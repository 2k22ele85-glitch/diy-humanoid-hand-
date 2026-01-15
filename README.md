# DIY Humanoid Hand Control System

A complete hand gesture recognition and control system for Raspberry Pi 4 using Google MediaPipe, with AI-powered gesture interpretation and GPIO-based servo motor control.

## Features

✨ **Hand Tracking & Gesture Recognition**
- Real-time hand detection and tracking using Google MediaPipe
- 21 hand landmark points tracking
- Finger state detection (open/closed) for all 5 fingers
- Pre-defined gesture library with customizable gestures
- Training mode to add new custom gestures

🤖 **Robotic Hand Control**
- GPIO PWM-based servo motor control for Raspberry Pi 4
- Supports up to 6 servos (5 fingers + wrist rotation)
- Configurable angle ranges and default positions
- Smooth servo transitions
- Mirror mode to replicate human hand gestures

🧠 **AI Integration**
- Support for Google Gemini API and OpenAI ChatGPT
- AI-powered gesture interpretation
- Intelligent gesture suggestions
- Context-aware action recommendations

⚙️ **Flexible Configuration**
- YAML-based configuration system
- Customizable gesture-to-action mappings
- Adjustable camera and MediaPipe settings
- Environment-based API key management

## Hardware Requirements

- Raspberry Pi 4 (or compatible)
- USB Camera or Raspberry Pi Camera Module
- 5-6 Servo Motors (SG90, MG90S, or similar)
- External 5V power supply for servos
- Jumper wires for GPIO connections

## GPIO Pin Mapping (BCM Mode)

Default pin configuration (can be customized in `config.yaml`):

| Servo Motor    | GPIO Pin (BCM) |
|----------------|----------------|
| Thumb          | GPIO 17        |
| Index Finger   | GPIO 27        |
| Middle Finger  | GPIO 22        |
| Ring Finger    | GPIO 23        |
| Pinky          | GPIO 24        |
| Wrist Rotation | GPIO 25        |

## Installation

### 1. System Setup (Raspberry Pi)

```bash
# Update system packages
sudo apt-get update
sudo apt-get upgrade -y

# Install system dependencies
sudo apt-get install -y python3-pip python3-opencv
sudo apt-get install -y libatlas-base-dev libhdf5-dev libhdf5-serial-dev
sudo apt-get install -y libjasper-dev libqtgui4 libqt4-test
```

### 2. Install Python Dependencies

```bash
# Clone the repository
git clone https://github.com/2k22ele85-glitch/diy-humanoid-hand-.git
cd diy-humanoid-hand-

# Install Python packages
pip3 install -r requirements.txt
```

### 3. Configure API Keys (Optional)

If you want to use AI features:

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API keys
nano .env
```

Add your API keys:
```
GEMINI_API_KEY=your_actual_gemini_api_key
OPENAI_API_KEY=your_actual_openai_api_key
```

Get API keys from:
- Google Gemini: https://makersuite.google.com/app/apikey
- OpenAI: https://platform.openai.com/api-keys

## Configuration

Edit `config.yaml` to customize:

- Camera settings (device, resolution, FPS)
- MediaPipe parameters (detection confidence, model complexity)
- Servo motor GPIO pins and angle ranges
- PWM frequency and pulse width
- Gesture definitions and actions
- AI API provider and model selection

## Usage

### Basic Operation

```bash
# Run the main application
python3 main.py

# Use custom configuration file
python3 main.py --config my_config.yaml
```

### Keyboard Controls

During operation:

- **Q** - Quit application
- **R** - Reset all servos to default positions
- **A** - Add custom gesture (training mode)
- **L** - List all defined gestures
- **I** - Get AI interpretation of current gesture
- **SPACE** - Toggle gesture recognition on/off

### Pre-defined Gestures

The system comes with these built-in gestures:

| Gesture     | Finger States           | Action          |
|-------------|-------------------------|-----------------|
| fist        | [0, 0, 0, 0, 0]         | Close all       |
| open_palm   | [1, 1, 1, 1, 1]         | Open all        |
| peace       | [0, 1, 1, 0, 0]         | Mirror gesture  |
| thumbs_up   | [1, 0, 0, 0, 0]         | Mirror gesture  |
| pointing    | [0, 1, 0, 0, 0]         | Mirror gesture  |
| rock        | [0, 1, 0, 0, 1]         | Mirror gesture  |
| ok_sign     | [1, 1, 0, 0, 0]         | Mirror gesture  |

*Finger states format: [Thumb, Index, Middle, Ring, Pinky] where 0=closed, 1=open*

### Adding Custom Gestures

1. Run the application
2. Press **A** to enter training mode
3. Position your hand in the desired gesture
4. Press **ENTER** to capture the gesture
5. Enter a name for the gesture
6. Select an action to associate with it

Custom gestures are saved to `custom_gestures.json` and persist between sessions.

## Project Structure

```
diy-humanoid-hand-/
├── main.py                 # Main application entry point
├── hand_tracker.py         # MediaPipe hand tracking module
├── gesture_recognizer.py   # Gesture recognition and training
├── servo_controller.py     # GPIO servo motor control
├── ai_assistant.py         # AI API integration
├── config.yaml            # Configuration file
├── requirements.txt       # Python dependencies
├── .env.example          # Example environment variables
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Module Documentation

### hand_tracker.py

Handles hand detection and tracking using MediaPipe:
- Processes video frames to detect hands
- Extracts 21 landmark points per hand
- Determines finger states (open/closed)
- Provides hand center calculation

### gesture_recognizer.py

Manages gesture recognition and custom gesture training:
- Recognizes gestures from finger states
- Adds/removes custom gestures
- Calculates gesture similarity
- Persists custom gestures to JSON

### servo_controller.py

Controls servo motors via Raspberry Pi GPIO:
- PWM signal generation for servo control
- Angle-to-duty-cycle conversion
- Smooth servo transitions
- Simulation mode for testing without hardware

### ai_assistant.py

Integrates with AI APIs for gesture interpretation:
- Supports Google Gemini and OpenAI APIs
- Interprets gestures with context
- Suggests custom gesture definitions
- Handles API authentication and errors

## Troubleshooting

### Camera Issues

If camera doesn't open:
```bash
# Check available cameras
ls -l /dev/video*

# Test camera with fswebcam
fswebcam test.jpg
```

Update `device_id` in `config.yaml` if needed.

### GPIO Permission Issues

If you get GPIO access errors:
```bash
# Add user to gpio group
sudo usermod -a -G gpio $USER

# Reboot
sudo reboot
```

### MediaPipe Installation Issues

On Raspberry Pi, if MediaPipe installation fails:
```bash
# Try installing with specific version
pip3 install mediapipe==0.10.0 --no-deps
pip3 install opencv-python numpy
```

### Servo Not Moving

1. Check GPIO pin connections
2. Verify external power supply to servos
3. Test servo with a simple script:

```python
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setup(17, GPIO.OUT)
pwm = GPIO.PWM(17, 50)
pwm.start(7.5)  # Center position
time.sleep(2)
pwm.stop()
GPIO.cleanup()
```

## Performance Optimization

For better performance on Raspberry Pi 4:

1. **Reduce camera resolution** in `config.yaml`:
   ```yaml
   camera:
     width: 320
     height: 240
   ```

2. **Use lighter MediaPipe model**:
   ```yaml
   mediapipe:
     model_complexity: 0  # Lite model
   ```

3. **Disable display features**:
   ```yaml
   display:
     show_landmarks: false
   ```

4. **Run without AI features** if not needed:
   ```yaml
   ai_api:
     provider: "none"
   ```

## Safety Notes

⚠️ **Important Safety Guidelines:**

1. Always use an external power supply for servos (not Raspberry Pi power)
2. Add current-limiting resistors to GPIO pins if needed
3. Keep servo wires organized to prevent shorts
4. Test servos individually before full integration
5. Use proper voltage levels (5V for most hobby servos)
6. Include emergency stop mechanism in your setup

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## License

This project is open source and available for educational and personal use.

## Acknowledgments

- Google MediaPipe for hand tracking solution
- OpenCV for computer vision capabilities
- Raspberry Pi Foundation for the platform
- AI providers (Google Gemini, OpenAI) for API access

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review troubleshooting section above

## Future Enhancements

Potential improvements and features:

- [ ] Multi-hand gesture combinations
- [ ] Gesture sequences and macros
- [ ] Web interface for remote control
- [ ] Mobile app integration
- [ ] Voice command integration
- [ ] Advanced AI gesture prediction
- [ ] Haptic feedback support
- [ ] 3D printed hand model STL files
- [ ] Video tutorial series
- [ ] Gesture recording and playback

---

**Happy Building! 🤖✋**
