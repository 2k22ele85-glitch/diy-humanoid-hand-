"""
Gesture Recognition Module
Recognizes hand gestures and allows training new gestures
"""

import json
import os
from typing import List, Dict, Optional, Tuple
import numpy as np


class GestureRecognizer:
    """Recognize hand gestures from finger states and hand landmarks"""
    
    def __init__(self, config: dict):
        """
        Initialize gesture recognizer
        
        Args:
            config: Configuration dictionary with gesture definitions
        """
        self.config = config
        self.gestures = config.get('gestures', {})
        self.custom_gestures_file = 'custom_gestures.json'
        self.load_custom_gestures()
        
    def load_custom_gestures(self):
        """Load custom gestures from file if it exists"""
        if os.path.exists(self.custom_gestures_file):
            try:
                with open(self.custom_gestures_file, 'r') as f:
                    custom = json.load(f)
                    self.gestures.update(custom)
                print(f"Loaded {len(custom)} custom gestures")
            except Exception as e:
                print(f"Error loading custom gestures: {e}")
    
    def save_custom_gestures(self):
        """Save custom gestures to file"""
        try:
            with open(self.custom_gestures_file, 'w') as f:
                json.dump(self.gestures, f, indent=2)
            print("Custom gestures saved successfully")
        except Exception as e:
            print(f"Error saving custom gestures: {e}")
    
    def recognize_gesture(self, finger_states: List[int]) -> Optional[str]:
        """
        Recognize a gesture from finger states
        
        Args:
            finger_states: List of 5 integers (0 or 1) representing finger states
            
        Returns:
            Name of recognized gesture or None
        """
        if len(finger_states) != 5:
            return None
        
        # Check each defined gesture
        for gesture_name, gesture_pattern in self.gestures.items():
            if isinstance(gesture_pattern, list) and len(gesture_pattern) == 5:
                if finger_states == gesture_pattern:
                    return gesture_name
        
        return None
    
    def add_custom_gesture(self, name: str, finger_states: List[int]) -> bool:
        """
        Add a new custom gesture
        
        Args:
            name: Name of the gesture
            finger_states: List of 5 integers representing finger states
            
        Returns:
            True if gesture was added successfully
        """
        if len(finger_states) != 5:
            print(f"Error: finger_states must have 5 elements, got {len(finger_states)}")
            return False
        
        if not all(s in [0, 1] for s in finger_states):
            print("Error: finger_states must contain only 0 or 1")
            return False
        
        self.gestures[name] = finger_states
        self.save_custom_gestures()
        print(f"Added custom gesture '{name}': {finger_states}")
        return True
    
    def remove_gesture(self, name: str) -> bool:
        """
        Remove a custom gesture
        
        Args:
            name: Name of the gesture to remove
            
        Returns:
            True if gesture was removed successfully
        """
        if name in self.gestures:
            del self.gestures[name]
            self.save_custom_gestures()
            print(f"Removed gesture '{name}'")
            return True
        else:
            print(f"Gesture '{name}' not found")
            return False
    
    def list_gestures(self) -> Dict[str, List[int]]:
        """
        Get all defined gestures
        
        Returns:
            Dictionary of gesture names and patterns
        """
        return self.gestures.copy()
    
    def get_gesture_similarity(self, finger_states: List[int], gesture_name: str) -> float:
        """
        Calculate similarity between finger states and a gesture
        
        Args:
            finger_states: Current finger states
            gesture_name: Name of gesture to compare with
            
        Returns:
            Similarity score from 0.0 to 1.0
        """
        if gesture_name not in self.gestures:
            return 0.0
        
        gesture_pattern = self.gestures[gesture_name]
        if not isinstance(gesture_pattern, list) or len(gesture_pattern) != 5:
            return 0.0
        
        # Calculate percentage of matching fingers
        matches = sum(1 for i in range(5) if finger_states[i] == gesture_pattern[i])
        return matches / 5.0
    
    def find_closest_gesture(self, finger_states: List[int], threshold: float = 0.8) -> Tuple[Optional[str], float]:
        """
        Find the closest matching gesture
        
        Args:
            finger_states: Current finger states
            threshold: Minimum similarity threshold (0.0 to 1.0)
            
        Returns:
            Tuple of (gesture_name, similarity_score) or (None, 0.0)
        """
        best_match = None
        best_score = 0.0
        
        for gesture_name in self.gestures.keys():
            score = self.get_gesture_similarity(finger_states, gesture_name)
            if score > best_score and score >= threshold:
                best_score = score
                best_match = gesture_name
        
        return (best_match, best_score)
    
    def get_finger_names(self) -> List[str]:
        """Get finger names in order"""
        return ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
    
    def format_finger_states(self, finger_states: List[int]) -> str:
        """
        Format finger states as a readable string
        
        Args:
            finger_states: List of finger states
            
        Returns:
            Formatted string
        """
        finger_names = self.get_finger_names()
        states = []
        for i, state in enumerate(finger_states):
            status = "open" if state == 1 else "closed"
            states.append(f"{finger_names[i]}: {status}")
        return ", ".join(states)
