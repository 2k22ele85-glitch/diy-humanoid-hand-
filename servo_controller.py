"""
Servo Motor Controller for Raspberry Pi
Controls servo motors using GPIO PWM signals
"""

import time
from typing import Dict, Optional
import warnings


# Try to import RPi.GPIO for Raspberry Pi
try:
    import RPi.GPIO as GPIO
    RPI_AVAILABLE = True
except (ImportError, RuntimeError):
    RPI_AVAILABLE = False
    warnings.warn("RPi.GPIO not available. Servo control will be simulated.")


class ServoController:
    """Control servo motors via Raspberry Pi GPIO pins"""
    
    def __init__(self, config: dict):
        """
        Initialize servo controller
        
        Args:
            config: Configuration dictionary with servo and PWM settings
        """
        self.config = config
        self.servo_config = config.get('servos', {})
        self.pwm_config = config.get('pwm', {})
        self.frequency = self.pwm_config.get('frequency', 50)
        
        self.servos = {}
        self.pwm_objects = {}
        self.current_angles = {}
        
        if RPI_AVAILABLE:
            # Set GPIO mode to BCM
            GPIO.setmode(GPIO.BCM)
            GPIO.setwarnings(False)
            self._initialize_servos()
        else:
            print("Running in SIMULATION mode (RPi.GPIO not available)")
            self._initialize_simulation()
    
    def _initialize_servos(self):
        """Initialize all servo motors with GPIO pins"""
        for servo_name, servo_info in self.servo_config.items():
            pin = servo_info.get('pin')
            default_angle = servo_info.get('default_angle', 90)
            
            if pin is not None:
                # Setup GPIO pin
                GPIO.setup(pin, GPIO.OUT)
                
                # Create PWM object
                pwm = GPIO.PWM(pin, self.frequency)
                
                # Start with center position duty cycle to avoid jitter
                center_duty = self._angle_to_duty_cycle(default_angle)
                pwm.start(center_duty)
                
                self.servos[servo_name] = servo_info
                self.pwm_objects[servo_name] = pwm
                self.current_angles[servo_name] = default_angle
                
                print(f"Initialized servo '{servo_name}' on GPIO pin {pin}")
    
    def _initialize_simulation(self):
        """Initialize simulation mode without actual GPIO"""
        for servo_name, servo_info in self.servo_config.items():
            default_angle = servo_info.get('default_angle', 90)
            self.servos[servo_name] = servo_info
            self.current_angles[servo_name] = default_angle
            print(f"[SIMULATION] Initialized servo '{servo_name}'")
    
    def _angle_to_duty_cycle(self, angle: float) -> float:
        """
        Convert angle to PWM duty cycle
        
        Args:
            angle: Servo angle (0-180 degrees)
            
        Returns:
            Duty cycle percentage (0-100)
        """
        # Standard servo: 0° = 2.5% duty, 180° = 12.5% duty at 50Hz
        min_duty = 2.5
        max_duty = 12.5
        
        # Ensure angle is within bounds
        angle = max(0, min(180, angle))
        
        # Linear interpolation
        duty = min_duty + (angle / 180.0) * (max_duty - min_duty)
        return duty
    
    def set_angle(self, servo_name: str, angle: float, smooth: bool = False) -> bool:
        """
        Set servo to a specific angle
        
        Args:
            servo_name: Name of the servo
            angle: Target angle (0-180 degrees)
            smooth: If True, move smoothly from current to target angle
            
        Returns:
            True if successful
        """
        if servo_name not in self.servos:
            print(f"Error: Servo '{servo_name}' not found")
            return False
        
        # Get servo constraints
        servo_info = self.servos[servo_name]
        min_angle = servo_info.get('min_angle', 0)
        max_angle = servo_info.get('max_angle', 180)
        
        # Clamp angle to valid range
        angle = max(min_angle, min(max_angle, angle))
        
        if smooth and servo_name in self.current_angles:
            # Smooth transition
            current = self.current_angles[servo_name]
            steps = int(abs(angle - current) / 5) + 1
            
            for i in range(steps + 1):
                intermediate_angle = current + (angle - current) * (i / steps)
                self._set_angle_immediate(servo_name, intermediate_angle)
                time.sleep(0.02)
        else:
            # Immediate move
            self._set_angle_immediate(servo_name, angle)
        
        self.current_angles[servo_name] = angle
        return True
    
    def _set_angle_immediate(self, servo_name: str, angle: float):
        """Set servo angle immediately without smoothing"""
        if RPI_AVAILABLE and servo_name in self.pwm_objects:
            duty = self._angle_to_duty_cycle(angle)
            self.pwm_objects[servo_name].ChangeDutyCycle(duty)
        else:
            # Simulation mode
            print(f"[SIMULATION] Servo '{servo_name}' -> {angle:.1f}°")
    
    def get_angle(self, servo_name: str) -> Optional[float]:
        """
        Get current angle of a servo
        
        Args:
            servo_name: Name of the servo
            
        Returns:
            Current angle or None if servo not found
        """
        return self.current_angles.get(servo_name)
    
    def set_all_angles(self, angles: Dict[str, float]):
        """
        Set multiple servos at once
        
        Args:
            angles: Dictionary mapping servo names to target angles
        """
        for servo_name, angle in angles.items():
            self.set_angle(servo_name, angle)
    
    def reset_to_defaults(self):
        """Reset all servos to their default positions"""
        print("Resetting all servos to default positions...")
        for servo_name, servo_info in self.servos.items():
            default_angle = servo_info.get('default_angle', 90)
            self.set_angle(servo_name, default_angle, smooth=True)
    
    def mirror_finger_states(self, finger_states: list):
        """
        Mirror hand gesture to robotic hand
        
        Args:
            finger_states: List of 5 finger states [thumb, index, middle, ring, pinky]
                          0 = closed, 1 = open
        """
        finger_servos = ['thumb', 'index_finger', 'middle_finger', 'ring_finger', 'pinky']
        
        for i, servo_name in enumerate(finger_servos):
            if i < len(finger_states) and servo_name in self.servos:
                servo_info = self.servos[servo_name]
                min_angle = servo_info.get('min_angle', 0)
                max_angle = servo_info.get('max_angle', 180)
                
                # Map finger state to servo angle
                # 0 (closed) -> min_angle, 1 (open) -> max_angle
                target_angle = min_angle if finger_states[i] == 0 else max_angle
                self.set_angle(servo_name, target_angle)
    
    def close_all_fingers(self):
        """Close all finger servos"""
        finger_servos = ['thumb', 'index_finger', 'middle_finger', 'ring_finger', 'pinky']
        for servo_name in finger_servos:
            if servo_name in self.servos:
                min_angle = self.servos[servo_name].get('min_angle', 0)
                self.set_angle(servo_name, min_angle, smooth=True)
    
    def open_all_fingers(self):
        """Open all finger servos"""
        finger_servos = ['thumb', 'index_finger', 'middle_finger', 'ring_finger', 'pinky']
        for servo_name in finger_servos:
            if servo_name in self.servos:
                max_angle = self.servos[servo_name].get('max_angle', 180)
                self.set_angle(servo_name, max_angle, smooth=True)
    
    def cleanup(self):
        """Clean up GPIO resources"""
        if RPI_AVAILABLE:
            for pwm in self.pwm_objects.values():
                pwm.stop()
            GPIO.cleanup()
            print("GPIO cleanup completed")
        else:
            print("[SIMULATION] Cleanup completed")
