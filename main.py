"""
Main Application for Hand Gesture Control System
Integrates hand tracking, gesture recognition, servo control, and AI assistance
"""

import cv2
import yaml
import time
import argparse
from typing import Optional

from hand_tracker import HandTracker
from gesture_recognizer import GestureRecognizer
from servo_controller import ServoController
from ai_assistant import AIAssistant


class HandGestureControlSystem:
    """Main application for hand gesture-based robotic hand control"""
    
    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize the hand gesture control system
        
        Args:
            config_path: Path to configuration file
        """
        print("=" * 60)
        print("Hand Gesture Control System for Raspberry Pi 4")
        print("=" * 60)
        
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize components
        print("\nInitializing components...")
        self.hand_tracker = HandTracker(self.config)
        self.gesture_recognizer = GestureRecognizer(self.config)
        self.servo_controller = ServoController(self.config)
        self.ai_assistant = AIAssistant(self.config)
        
        # Camera setup
        self.camera = None
        self.setup_camera()
        
        # State variables
        self.running = False
        self.current_gesture = None
        self.gesture_actions = self.config.get('gesture_actions', {})
        self.last_action_time = 0
        self.action_cooldown = self.config.get('action_control', {}).get('cooldown', 0.5)  # seconds
        
        # Display settings
        self.display_config = self.config.get('display', {})
        self.mirror_mode = self.display_config.get('mirror_mode', True)
        
        # FPS tracking
        self.fps = 0
        self.frame_count = 0
        self.fps_start_time = time.time()
        
        print("\n✓ System initialized successfully!")
        self._print_instructions()
    
    def setup_camera(self):
        """Initialize camera"""
        cam_config = self.config.get('camera', {})
        device_id = cam_config.get('device_id', 0)
        width = cam_config.get('width', 640)
        height = cam_config.get('height', 480)
        
        self.camera = cv2.VideoCapture(device_id)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        if not self.camera.isOpened():
            raise RuntimeError(f"Could not open camera {device_id}")
        
        print(f"✓ Camera initialized: {width}x{height}")
    
    def _print_instructions(self):
        """Print usage instructions"""
        print("\n" + "=" * 60)
        print("INSTRUCTIONS:")
        print("=" * 60)
        print("  q           - Quit application")
        print("  r           - Reset servos to default positions")
        print("  a           - Add custom gesture (training mode)")
        print("  l           - List all gestures")
        print("  i           - Get AI interpretation of current gesture")
        print("  SPACE       - Toggle gesture recognition")
        print("\nDefined Gestures:")
        for name, pattern in self.gesture_recognizer.list_gestures().items():
            print(f"  {name:15s} - {pattern}")
        print("=" * 60 + "\n")
    
    def process_gesture_action(self, gesture_name: str, finger_states: list):
        """
        Execute action based on recognized gesture
        
        Args:
            gesture_name: Name of recognized gesture
            finger_states: List of finger states
        """
        # Cooldown to prevent rapid repeated actions
        current_time = time.time()
        if current_time - self.last_action_time < self.action_cooldown:
            return
        
        action = self.gesture_actions.get(gesture_name)
        
        if action == "close_all_fingers":
            print(f"Action: Closing all fingers")
            self.servo_controller.close_all_fingers()
            self.last_action_time = current_time
            
        elif action == "open_all_fingers":
            print(f"Action: Opening all fingers")
            self.servo_controller.open_all_fingers()
            self.last_action_time = current_time
            
        elif action == "mirror_gesture":
            print(f"Action: Mirroring {gesture_name}")
            self.servo_controller.mirror_finger_states(finger_states)
            self.last_action_time = current_time
        
        else:
            print(f"No action defined for gesture: {gesture_name}")
    
    def add_custom_gesture_interactive(self):
        """Interactive mode to add a custom gesture"""
        print("\n" + "=" * 60)
        print("CUSTOM GESTURE TRAINING MODE")
        print("=" * 60)
        print("Position your hand in the desired gesture...")
        print("Press ENTER when ready to capture")
        
        # Wait for hand detection
        while True:
            ret, frame = self.camera.read()
            if not ret:
                continue
            
            if self.mirror_mode:
                frame = cv2.flip(frame, 1)
            
            frame, hands_data = self.hand_tracker.process_frame(frame)
            
            # Display instructions
            cv2.putText(frame, "Position hand and press ENTER", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            if hands_data:
                finger_states = hands_data[0]['finger_states']
                finger_text = self.gesture_recognizer.format_finger_states(finger_states)
                cv2.putText(frame, finger_text, (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            cv2.imshow('Hand Gesture Control', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 13:  # Enter key
                if hands_data:
                    finger_states = hands_data[0]['finger_states']
                    break
                else:
                    print("No hand detected. Please try again.")
            elif key == 27:  # Escape key
                print("Cancelled")
                return
        
        # Get gesture name from user
        cv2.destroyAllWindows()
        gesture_name = input("\nEnter name for this gesture: ").strip()
        
        if not gesture_name:
            print("Invalid name. Cancelled.")
            return
        
        # Add the gesture
        success = self.gesture_recognizer.add_custom_gesture(gesture_name, finger_states)
        
        if success:
            print(f"\n✓ Custom gesture '{gesture_name}' added successfully!")
            print(f"  Finger states: {finger_states}")
            
            # Ask if user wants to define an action
            print("\nDefine action for this gesture:")
            print("  1. close_all_fingers")
            print("  2. open_all_fingers")
            print("  3. mirror_gesture")
            print("  4. No action")
            
            choice = input("Enter choice (1-4): ").strip()
            action_map = {
                '1': 'close_all_fingers',
                '2': 'open_all_fingers',
                '3': 'mirror_gesture'
            }
            
            if choice in action_map:
                self.gesture_actions[gesture_name] = action_map[choice]
                print(f"✓ Action '{action_map[choice]}' assigned to '{gesture_name}'")
    
    def get_ai_interpretation(self, gesture_name: Optional[str], finger_states: list):
        """Get AI interpretation of current gesture"""
        if not self.ai_assistant.is_available():
            print("AI assistant not available")
            return
        
        print("\nQuerying AI for gesture interpretation...")
        interpretation = self.ai_assistant.interpret_gesture(
            gesture_name or "Unknown",
            finger_states,
            "Robotic hand control"
        )
        
        if interpretation:
            print("\nAI Interpretation:")
            print("-" * 60)
            print(interpretation)
            print("-" * 60)
        else:
            print("Could not get AI interpretation")
    
    def update_fps(self):
        """Update FPS counter"""
        self.frame_count += 1
        elapsed = time.time() - self.fps_start_time
        
        if elapsed > 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.fps_start_time = time.time()
    
    def run(self):
        """Main application loop"""
        self.running = True
        recognition_enabled = True
        
        print("\nStarting main loop...")
        print("Press 'q' to quit\n")
        
        try:
            while self.running:
                ret, frame = self.camera.read()
                if not ret:
                    print("Failed to read from camera")
                    break
                
                # Mirror frame if enabled
                if self.mirror_mode:
                    frame = cv2.flip(frame, 1)
                
                # Process hand tracking
                frame, hands_data = self.hand_tracker.process_frame(frame)
                
                # Process gestures if hands detected
                gesture_name = None
                if hands_data and recognition_enabled:
                    # Use first detected hand
                    hand_data = hands_data[0]
                    finger_states = hand_data['finger_states']
                    handedness = hand_data['handedness']
                    
                    # Recognize gesture
                    gesture_name = self.gesture_recognizer.recognize_gesture(finger_states)
                    
                    if gesture_name:
                        # Execute action for gesture
                        if gesture_name != self.current_gesture:
                            print(f"Detected: {gesture_name} ({handedness} hand)")
                            self.current_gesture = gesture_name
                            self.process_gesture_action(gesture_name, finger_states)
                    else:
                        self.current_gesture = None
                    
                    # Display finger states
                    if self.display_config.get('show_gesture_name', True):
                        finger_text = self.gesture_recognizer.format_finger_states(finger_states)
                        y_offset = 60
                        cv2.putText(frame, finger_text, (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                
                # Display gesture name
                if gesture_name and self.display_config.get('show_gesture_name', True):
                    cv2.putText(frame, f"Gesture: {gesture_name}", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                elif hands_data:
                    cv2.putText(frame, "Gesture: None", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
                # Display FPS
                self.update_fps()
                if self.display_config.get('show_fps', True):
                    cv2.putText(frame, f"FPS: {self.fps:.1f}", (frame.shape[1] - 150, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Display recognition status
                status_text = "Recognition: ON" if recognition_enabled else "Recognition: OFF"
                status_color = (0, 255, 0) if recognition_enabled else (0, 0, 255)
                cv2.putText(frame, status_text, (10, frame.shape[0] - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
                
                # Show frame
                cv2.imshow('Hand Gesture Control', frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    print("\nQuitting...")
                    self.running = False
                
                elif key == ord('r'):
                    print("\nResetting servos to default positions...")
                    self.servo_controller.reset_to_defaults()
                
                elif key == ord('a'):
                    self.add_custom_gesture_interactive()
                
                elif key == ord('l'):
                    print("\n" + "=" * 60)
                    print("DEFINED GESTURES:")
                    print("=" * 60)
                    for name, pattern in self.gesture_recognizer.list_gestures().items():
                        action = self.gesture_actions.get(name, "None")
                        print(f"  {name:15s} - {pattern} -> {action}")
                    print("=" * 60 + "\n")
                
                elif key == ord('i'):
                    if hands_data:
                        finger_states = hands_data[0]['finger_states']
                        self.get_ai_interpretation(gesture_name, finger_states)
                
                elif key == ord(' '):
                    recognition_enabled = not recognition_enabled
                    status = "ENABLED" if recognition_enabled else "DISABLED"
                    print(f"\nGesture recognition {status}")
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        print("\nCleaning up...")
        
        if self.camera:
            self.camera.release()
        
        cv2.destroyAllWindows()
        self.hand_tracker.close()
        self.servo_controller.cleanup()
        
        print("✓ Cleanup complete")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Hand Gesture Control System for Raspberry Pi 4'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    try:
        app = HandGestureControlSystem(args.config)
        app.run()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
