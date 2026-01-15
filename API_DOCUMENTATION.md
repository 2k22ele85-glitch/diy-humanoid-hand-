# API Documentation

## Module Overview

The DIY Humanoid Hand Control System consists of five main modules:

1. **hand_tracker.py** - MediaPipe hand tracking
2. **gesture_recognizer.py** - Gesture recognition and training
3. **servo_controller.py** - Servo motor control
4. **ai_assistant.py** - AI API integration
5. **main.py** - Main application

---

## hand_tracker.py

### Class: `HandTracker`

MediaPipe-based hand tracking and landmark detection.

#### Methods

##### `__init__(config: dict)`
Initialize the hand tracker with configuration.

**Parameters:**
- `config` (dict): Configuration dictionary with MediaPipe settings

**Example:**
```python
config = yaml.safe_load(open('config.yaml'))
tracker = HandTracker(config)
```

##### `process_frame(frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]`
Process a video frame to detect hands and landmarks.

**Parameters:**
- `frame` (np.ndarray): Input BGR image from camera

**Returns:**
- Tuple of (processed_frame, list of hand data dictionaries)

**Hand Data Dictionary Structure:**
```python
{
    'landmarks': MediaPipe landmarks object,
    'handedness': 'Left' or 'Right',
    'score': confidence score (0.0-1.0),
    'landmarks_list': List of 21 landmarks with coordinates,
    'finger_states': [thumb, index, middle, ring, pinky] (0 or 1)
}
```

**Example:**
```python
frame, hands_data = tracker.process_frame(frame)
if hands_data:
    print(f"Detected {len(hands_data)} hand(s)")
    print(f"Finger states: {hands_data[0]['finger_states']}")
```

##### `get_hand_center(landmarks_list: List[Dict]) -> Tuple[int, int]`
Calculate the center point of the hand.

**Parameters:**
- `landmarks_list` (List[Dict]): List of landmark dictionaries

**Returns:**
- Tuple of (center_x, center_y) in pixels

##### `close()`
Release MediaPipe resources.

---

## gesture_recognizer.py

### Class: `GestureRecognizer`

Recognize and manage hand gestures.

#### Methods

##### `__init__(config: dict)`
Initialize gesture recognizer with configuration.

##### `recognize_gesture(finger_states: List[int]) -> Optional[str]`
Recognize a gesture from finger states.

**Parameters:**
- `finger_states` (List[int]): List of 5 integers (0 or 1) for finger states

**Returns:**
- Name of recognized gesture or None

**Example:**
```python
recognizer = GestureRecognizer(config)
gesture_name = recognizer.recognize_gesture([1, 1, 1, 1, 1])
print(f"Gesture: {gesture_name}")  # Output: "open_palm"
```

##### `add_custom_gesture(name: str, finger_states: List[int]) -> bool`
Add a new custom gesture.

**Parameters:**
- `name` (str): Name of the gesture
- `finger_states` (List[int]): List of 5 finger states

**Returns:**
- True if successful, False otherwise

**Example:**
```python
success = recognizer.add_custom_gesture("victory", [0, 1, 1, 0, 0])
```

##### `remove_gesture(name: str) -> bool`
Remove a custom gesture.

##### `list_gestures() -> Dict[str, List[int]]`
Get all defined gestures.

**Returns:**
- Dictionary mapping gesture names to finger state patterns

##### `find_closest_gesture(finger_states: List[int], threshold: float = 0.8) -> Tuple[Optional[str], float]`
Find the closest matching gesture.

**Parameters:**
- `finger_states` (List[int]): Current finger states
- `threshold` (float): Minimum similarity threshold (0.0-1.0)

**Returns:**
- Tuple of (gesture_name, similarity_score)

**Example:**
```python
gesture, score = recognizer.find_closest_gesture([1, 1, 0, 0, 0])
if gesture:
    print(f"Closest match: {gesture} ({score*100:.1f}% similar)")
```

##### `format_finger_states(finger_states: List[int]) -> str`
Format finger states as a readable string.

---

## servo_controller.py

### Class: `ServoController`

Control servo motors via Raspberry Pi GPIO pins.

#### Methods

##### `__init__(config: dict)`
Initialize servo controller with configuration.

**Note:** Automatically detects if RPi.GPIO is available. Falls back to simulation mode if not.

##### `set_angle(servo_name: str, angle: float, smooth: bool = False) -> bool`
Set servo to a specific angle.

**Parameters:**
- `servo_name` (str): Name of the servo (e.g., 'thumb', 'index_finger')
- `angle` (float): Target angle (0-180 degrees)
- `smooth` (bool): If True, move smoothly to target angle

**Returns:**
- True if successful

**Example:**
```python
controller = ServoController(config)
controller.set_angle('thumb', 90)  # Move thumb to 90 degrees
controller.set_angle('index_finger', 180, smooth=True)  # Smooth movement
```

##### `get_angle(servo_name: str) -> Optional[float]`
Get current angle of a servo.

##### `set_all_angles(angles: Dict[str, float])`
Set multiple servos at once.

**Parameters:**
- `angles` (dict): Dictionary mapping servo names to target angles

**Example:**
```python
controller.set_all_angles({
    'thumb': 90,
    'index_finger': 180,
    'middle_finger': 180
})
```

##### `reset_to_defaults()`
Reset all servos to their default positions.

##### `mirror_finger_states(finger_states: list)`
Mirror hand gesture to robotic hand.

**Parameters:**
- `finger_states` (list): List of 5 finger states (0=closed, 1=open)

**Example:**
```python
# Mirror detected hand gesture
controller.mirror_finger_states([1, 1, 1, 1, 1])  # Open all fingers
```

##### `close_all_fingers()`
Close all finger servos.

##### `open_all_fingers()`
Open all finger servos.

##### `cleanup()`
Clean up GPIO resources. Always call this before exiting.

---

## ai_assistant.py

### Class: `AIAssistant`

AI-powered gesture interpretation using Gemini or OpenAI APIs.

#### Methods

##### `__init__(config: dict)`
Initialize AI assistant with configuration.

**Note:** Requires API keys in .env file.

##### `interpret_gesture(gesture_name: str, finger_states: list, context: str = "") -> Optional[str]`
Use AI to interpret gesture and suggest actions.

**Parameters:**
- `gesture_name` (str): Name of detected gesture
- `finger_states` (list): List of finger states
- `context` (str): Additional context for interpretation

**Returns:**
- AI interpretation text or None

**Example:**
```python
assistant = AIAssistant(config)
if assistant.is_available():
    interpretation = assistant.interpret_gesture(
        "peace", 
        [0, 1, 1, 0, 0],
        "Robotic hand control"
    )
    print(interpretation)
```

##### `suggest_custom_gesture(description: str) -> Optional[Dict]`
Ask AI to suggest finger states for a custom gesture.

**Parameters:**
- `description` (str): Description of desired gesture

**Returns:**
- Dictionary with 'name' and 'finger_states' or None

**Example:**
```python
suggestion = assistant.suggest_custom_gesture("A gesture for waving hello")
if suggestion:
    print(f"Suggested gesture: {suggestion['name']}")
    print(f"Finger states: {suggestion['finger_states']}")
```

##### `is_available() -> bool`
Check if AI assistant is available and configured.

---

## main.py

### Class: `HandGestureControlSystem`

Main application integrating all components.

#### Methods

##### `__init__(config_path: str = 'config.yaml')`
Initialize the hand gesture control system.

##### `run()`
Start the main application loop.

**Example:**
```python
app = HandGestureControlSystem('config.yaml')
app.run()
```

##### `process_gesture_action(gesture_name: str, finger_states: list)`
Execute action based on recognized gesture.

##### `add_custom_gesture_interactive()`
Interactive mode to add a custom gesture.

##### `cleanup()`
Clean up resources.

---

## Configuration File (config.yaml)

### Structure

```yaml
camera:
  device_id: 0          # Camera device ID
  width: 640            # Frame width
  height: 480           # Frame height
  fps: 30               # Target FPS

mediapipe:
  max_num_hands: 2                  # Max hands to track
  min_detection_confidence: 0.7     # Detection threshold
  min_tracking_confidence: 0.5      # Tracking threshold
  model_complexity: 1               # 0=lite, 1=full, 2=heavy

servos:
  thumb:
    pin: 17             # GPIO pin (BCM)
    min_angle: 0        # Minimum angle
    max_angle: 180      # Maximum angle
    default_angle: 90   # Default position
  # ... more servos

pwm:
  frequency: 50         # PWM frequency (Hz)
  min_pulse_width: 500  # Min pulse width (microseconds)
  max_pulse_width: 2500 # Max pulse width (microseconds)

ai_api:
  provider: "gemini"    # "gemini", "openai", or "none"
  model: "gemini-pro"   # Model name
  use_for_gesture_interpretation: true
  fallback_to_local: true

gestures:
  fist: [0, 0, 0, 0, 0]           # All fingers closed
  open_palm: [1, 1, 1, 1, 1]      # All fingers open
  peace: [0, 1, 1, 0, 0]          # Peace sign
  # ... more gestures

gesture_actions:
  fist: "close_all_fingers"       # Action to perform
  open_palm: "open_all_fingers"
  peace: "mirror_gesture"
  # ... more actions

display:
  show_landmarks: true              # Show hand landmarks
  show_connections: true            # Show hand connections
  show_gesture_name: true           # Show gesture name
  show_fps: true                    # Show FPS counter
  mirror_mode: true                 # Mirror camera feed
```

---

## Usage Examples

### Basic Hand Tracking

```python
import cv2
import yaml
from hand_tracker import HandTracker

# Load config
config = yaml.safe_load(open('config.yaml'))

# Initialize tracker
tracker = HandTracker(config)

# Open camera
camera = cv2.VideoCapture(0)

while True:
    ret, frame = camera.read()
    if not ret:
        break
    
    # Process frame
    frame, hands_data = tracker.process_frame(frame)
    
    # Display results
    if hands_data:
        for hand in hands_data:
            print(f"Hand: {hand['handedness']}")
            print(f"Fingers: {hand['finger_states']}")
    
    cv2.imshow('Hand Tracking', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
tracker.close()
```

### Custom Gesture Recognition

```python
from gesture_recognizer import GestureRecognizer
import yaml

config = yaml.safe_load(open('config.yaml'))
recognizer = GestureRecognizer(config)

# Add custom gesture
recognizer.add_custom_gesture("spiderman", [1, 0, 0, 0, 1])

# Recognize gesture
finger_states = [1, 0, 0, 0, 1]
gesture = recognizer.recognize_gesture(finger_states)
print(f"Recognized: {gesture}")  # Output: "spiderman"
```

### Servo Control

```python
from servo_controller import ServoController
import yaml
import time

config = yaml.safe_load(open('config.yaml'))
controller = ServoController(config)

# Control individual servo
controller.set_angle('thumb', 90)

# Control multiple servos
controller.set_all_angles({
    'thumb': 0,
    'index_finger': 180,
    'middle_finger': 180
})

# Mirror gesture
controller.mirror_finger_states([1, 1, 1, 1, 1])

# Cleanup
time.sleep(2)
controller.cleanup()
```

### AI Integration

```python
from ai_assistant import AIAssistant
import yaml

config = yaml.safe_load(open('config.yaml'))
assistant = AIAssistant(config)

if assistant.is_available():
    # Get interpretation
    interpretation = assistant.interpret_gesture(
        "thumbs_up",
        [1, 0, 0, 0, 0],
        "User feedback system"
    )
    print(interpretation)
    
    # Get gesture suggestion
    suggestion = assistant.suggest_custom_gesture(
        "A gesture for stop/halt"
    )
    print(suggestion)
```

---

## Event Flow

1. **Camera Capture**: Frame captured from camera
2. **Hand Detection**: MediaPipe detects hand landmarks
3. **Finger State Detection**: Determine which fingers are open/closed
4. **Gesture Recognition**: Match finger states to known gestures
5. **Action Execution**: Execute mapped action (e.g., move servos)
6. **Display Update**: Show annotated frame with results

---

## Error Handling

All modules include error handling:

- **Camera errors**: Check device_id, permissions
- **GPIO errors**: Check pin connections, permissions
- **API errors**: Check API keys, network connection
- **MediaPipe errors**: Check frame format, model files

---

## Performance Tips

1. **Lower camera resolution** for faster processing
2. **Use model_complexity: 0** for lighter model
3. **Disable display features** when not needed
4. **Reduce max_num_hands** to 1 if only tracking one hand
5. **Increase action_cooldown** to reduce servo jitter

---

## Thread Safety

The current implementation is single-threaded. For multi-threaded applications:

- Use separate ServoController instances per thread
- Protect shared resources with locks
- Use thread-safe queue for frame processing

---

## Extending the System

### Adding New Gestures

Edit `config.yaml`:
```yaml
gestures:
  my_custom_gesture: [1, 0, 1, 0, 1]

gesture_actions:
  my_custom_gesture: "mirror_gesture"
```

### Adding New Actions

In `main.py`, add to `process_gesture_action()`:
```python
elif action == "my_custom_action":
    # Your custom code here
    pass
```

### Adding New Servos

Edit `config.yaml`:
```yaml
servos:
  wrist_rotation:
    pin: 25
    min_angle: 0
    max_angle: 180
    default_angle: 90
```

---

## Testing

Run the included test scripts:

```bash
python3 test_camera.py   # Test camera
python3 test_servos.py   # Test servos
python3 test_ai.py       # Test AI API
```

---

For more information, see README.md and QUICK_START.md
