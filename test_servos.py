#!/usr/bin/env python3
"""
Simple servo test script to verify hardware connections
Tests each servo individually
"""

import time
import yaml
import argparse


def test_servos():
    """Test all servo motors"""
    print("=" * 60)
    print("Servo Motor Test Script")
    print("=" * 60)
    
    # Load configuration
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Import servo controller
    from servo_controller import ServoController
    
    controller = ServoController(config)
    
    try:
        print("\nTesting servos...\n")
        
        # Get all servo names
        servos = controller.servos.keys()
        
        for servo_name in servos:
            print(f"Testing {servo_name}...")
            servo_info = controller.servos[servo_name]
            min_angle = servo_info.get('min_angle', 0)
            max_angle = servo_info.get('max_angle', 180)
            
            # Move to min
            print(f"  Moving to {min_angle}°")
            controller.set_angle(servo_name, min_angle)
            time.sleep(1)
            
            # Move to center
            print(f"  Moving to {(min_angle + max_angle) / 2}°")
            controller.set_angle(servo_name, (min_angle + max_angle) / 2)
            time.sleep(1)
            
            # Move to max
            print(f"  Moving to {max_angle}°")
            controller.set_angle(servo_name, max_angle)
            time.sleep(1)
            
            # Return to center
            print(f"  Returning to center")
            controller.set_angle(servo_name, (min_angle + max_angle) / 2)
            time.sleep(0.5)
            
            print(f"  ✓ {servo_name} test complete\n")
        
        print("\n✓ All servo tests completed successfully!")
        
        # Reset to defaults
        print("\nResetting to default positions...")
        controller.reset_to_defaults()
        time.sleep(1)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    
    finally:
        controller.cleanup()
        print("\nCleanup complete")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Test servo motors')
    args = parser.parse_args()
    
    try:
        test_servos()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
