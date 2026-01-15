"""
Hand Tracking Module using Google MediaPipe
Provides hand detection, landmark tracking, and finger state detection
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Dict, Tuple, Optional


class HandTracker:
    """MediaPipe-based hand tracking and gesture recognition"""
    
    def __init__(self, config: dict):
        """
        Initialize the hand tracker
        
        Args:
            config: Configuration dictionary with MediaPipe settings
        """
        self.config = config
        mp_config = config.get('mediapipe', {})
        
        # Initialize MediaPipe hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            max_num_hands=mp_config.get('max_num_hands', 2),
            min_detection_confidence=mp_config.get('min_detection_confidence', 0.7),
            min_tracking_confidence=mp_config.get('min_tracking_confidence', 0.5),
            model_complexity=mp_config.get('model_complexity', 1)
        )
        
        # Finger tip and base landmark indices
        self.finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
        self.finger_pips = [2, 6, 10, 14, 18]  # Finger PIP joints
        
        # Thumb landmark indices for special detection
        self.WRIST = 0           # Wrist landmark
        self.THUMB_CMC = 1       # Thumb CMC joint
        self.THUMB_MCP = 2       # Thumb MCP joint
        self.THUMB_IP = 3        # Thumb IP joint
        self.THUMB_TIP = 4       # Thumb tip
        
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        Process a video frame to detect hands and landmarks
        
        Args:
            frame: Input BGR image from camera
            
        Returns:
            Tuple of (processed_frame, list of hand data dictionaries)
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        hands_data = []
        
        if results.multi_hand_landmarks:
            for hand_idx, (hand_landmarks, handedness) in enumerate(
                zip(results.multi_hand_landmarks, results.multi_handedness)
            ):
                # Extract hand information
                hand_data = {
                    'landmarks': hand_landmarks,
                    'handedness': handedness.classification[0].label,  # 'Left' or 'Right'
                    'score': handedness.classification[0].score,
                    'landmarks_list': self._extract_landmarks_list(hand_landmarks, frame.shape),
                    'finger_states': self._get_finger_states(hand_landmarks),
                }
                
                hands_data.append(hand_data)
                
                # Draw landmarks on frame if enabled
                if self.config.get('display', {}).get('show_landmarks', True):
                    self.mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_drawing_styles.get_default_hand_landmarks_style(),
                        self.mp_drawing_styles.get_default_hand_connections_style()
                    )
        
        return frame, hands_data
    
    def _extract_landmarks_list(self, hand_landmarks, shape: Tuple) -> List[Dict]:
        """
        Extract all 21 hand landmarks as a list with pixel coordinates
        
        Args:
            hand_landmarks: MediaPipe hand landmarks
            shape: Frame shape (height, width, channels)
            
        Returns:
            List of landmark dictionaries with id, x, y, z coordinates
        """
        height, width, _ = shape
        landmarks_list = []
        
        for idx, landmark in enumerate(hand_landmarks.landmark):
            landmarks_list.append({
                'id': idx,
                'x': landmark.x,
                'y': landmark.y,
                'z': landmark.z,
                'pixel_x': int(landmark.x * width),
                'pixel_y': int(landmark.y * height)
            })
        
        return landmarks_list
    
    def _get_finger_states(self, hand_landmarks) -> List[int]:
        """
        Determine if each finger is open (1) or closed (0)
        
        Args:
            hand_landmarks: MediaPipe hand landmarks
            
        Returns:
            List of finger states [thumb, index, middle, ring, pinky]
        """
        landmarks = hand_landmarks.landmark
        finger_states = []
        
        # Thumb (special case - check horizontal distance from wrist)
        # Thumb is considered open when the tip is farther from wrist than IP joint
        thumb_tip = landmarks[self.THUMB_TIP]
        thumb_ip = landmarks[self.THUMB_IP]
        wrist = landmarks[self.WRIST]
        
        # Calculate horizontal distance from wrist
        thumb_open = abs(thumb_tip.x - wrist.x) > abs(thumb_ip.x - wrist.x)
        finger_states.append(1 if thumb_open else 0)
        
        # Other fingers (check vertical distance)
        for finger_idx in range(1, 5):
            tip = landmarks[self.finger_tips[finger_idx]]
            pip = landmarks[self.finger_pips[finger_idx]]
            
            # Finger is open if tip is higher (lower y value) than PIP joint
            finger_open = tip.y < pip.y
            finger_states.append(1 if finger_open else 0)
        
        return finger_states
    
    def get_hand_center(self, landmarks_list: List[Dict]) -> Tuple[int, int]:
        """
        Calculate the center point of the hand
        
        Args:
            landmarks_list: List of landmark dictionaries
            
        Returns:
            Tuple of (center_x, center_y) in pixels
        """
        if not landmarks_list:
            return (0, 0)
        
        center_x = sum(lm['pixel_x'] for lm in landmarks_list) // len(landmarks_list)
        center_y = sum(lm['pixel_y'] for lm in landmarks_list) // len(landmarks_list)
        
        return (center_x, center_y)
    
    def close(self):
        """Release resources"""
        self.hands.close()
