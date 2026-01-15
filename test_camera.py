#!/usr/bin/env python3
"""
Camera test script to verify camera is working
"""

import cv2
import yaml


def test_camera():
    """Test camera functionality"""
    print("=" * 60)
    print("Camera Test Script")
    print("=" * 60)
    
    # Load configuration
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    cam_config = config.get('camera', {})
    device_id = cam_config.get('device_id', 0)
    width = cam_config.get('width', 640)
    height = cam_config.get('height', 480)
    
    print(f"\nOpening camera {device_id}...")
    print(f"Resolution: {width}x{height}")
    
    camera = cv2.VideoCapture(device_id)
    
    if not camera.isOpened():
        print(f"\n❌ Error: Could not open camera {device_id}")
        print("\nTroubleshooting:")
        print("  1. Check if camera is connected")
        print("  2. Try different device_id values (0, 1, 2, etc.)")
        print("  3. Run: ls -l /dev/video*")
        return False
    
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    
    actual_width = camera.get(cv2.CAP_PROP_FRAME_WIDTH)
    actual_height = camera.get(cv2.CAP_PROP_FRAME_HEIGHT)
    fps = camera.get(cv2.CAP_PROP_FPS)
    
    print(f"\n✓ Camera opened successfully!")
    print(f"  Actual resolution: {int(actual_width)}x{int(actual_height)}")
    print(f"  FPS: {fps}")
    print("\nPress 'q' to quit, 's' to save a test image")
    
    frame_count = 0
    try:
        while True:
            ret, frame = camera.read()
            
            if not ret:
                print("Failed to read frame")
                break
            
            frame_count += 1
            
            # Add info overlay
            cv2.putText(frame, f"Frame: {frame_count}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, "Press 'q' to quit, 's' to save", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Camera Test', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('s'):
                filename = f'camera_test_{frame_count}.jpg'
                cv2.imwrite(filename, frame)
                print(f"\n✓ Saved image: {filename}")
    
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    
    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("\n✓ Camera test complete")
    
    return True


if __name__ == '__main__':
    try:
        test_camera()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
