"""
AI API Integration Module
Integrates with Gemini and OpenAI APIs for gesture interpretation
"""

import os
from typing import Optional, Dict
from dotenv import load_dotenv
import warnings


# Try to import AI libraries
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    warnings.warn("google-generativeai not installed. Gemini API unavailable.")

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    warnings.warn("openai not installed. OpenAI API unavailable.")


class AIAssistant:
    """AI-powered gesture interpretation and command processing"""
    
    def __init__(self, config: dict):
        """
        Initialize AI assistant
        
        Args:
            config: Configuration dictionary with AI settings
        """
        self.config = config
        self.ai_config = config.get('ai_api', {})
        self.provider = self.ai_config.get('provider', 'none')
        self.model = self.ai_config.get('model', 'gemini-pro')
        self.use_for_interpretation = self.ai_config.get('use_for_gesture_interpretation', True)
        
        # Load API keys from environment
        load_dotenv()
        
        self.gemini_client = None
        self.openai_client = None
        
        if self.provider == 'gemini' and GEMINI_AVAILABLE:
            self._initialize_gemini()
        elif self.provider == 'openai' and OPENAI_AVAILABLE:
            self._initialize_openai()
        else:
            print(f"AI API provider '{self.provider}' not available or disabled")
    
    def _initialize_gemini(self):
        """Initialize Google Gemini API"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key == 'your_gemini_api_key_here':
            print("Warning: GEMINI_API_KEY not set in .env file")
            return
        
        try:
            genai.configure(api_key=api_key)
            self.gemini_client = genai.GenerativeModel(self.model)
            print(f"Initialized Gemini API with model {self.model}")
        except Exception as e:
            print(f"Error initializing Gemini API: {e}")
    
    def _initialize_openai(self):
        """Initialize OpenAI API"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key or api_key == 'your_openai_api_key_here':
            print("Warning: OPENAI_API_KEY not set in .env file")
            return
        
        try:
            self.openai_client = OpenAI(api_key=api_key)
            print(f"Initialized OpenAI API with model {self.model}")
        except Exception as e:
            print(f"Error initializing OpenAI API: {e}")
    
    def interpret_gesture(self, gesture_name: str, finger_states: list, context: str = "") -> Optional[str]:
        """
        Use AI to interpret gesture and suggest actions
        
        Args:
            gesture_name: Name of detected gesture
            finger_states: List of finger states
            context: Additional context for interpretation
            
        Returns:
            AI interpretation/suggestion or None
        """
        if not self.use_for_interpretation:
            return None
        
        finger_names = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
        finger_desc = [f"{finger_names[i]}: {'open' if s else 'closed'}" 
                      for i, s in enumerate(finger_states)]
        
        prompt = f"""
Analyze this hand gesture:
- Gesture Name: {gesture_name if gesture_name else 'Unknown'}
- Finger States: {', '.join(finger_desc)}
- Context: {context if context else 'General gesture recognition'}

Provide a brief interpretation (1-2 sentences) of what this gesture typically means 
or how it could be used to control a robotic hand.
"""
        
        return self._generate_response(prompt)
    
    def suggest_custom_gesture(self, description: str) -> Optional[Dict]:
        """
        Ask AI to suggest finger states for a custom gesture
        
        Args:
            description: Description of desired gesture
            
        Returns:
            Dictionary with suggested gesture name and finger states
        """
        prompt = f"""
Based on this description: "{description}"

Suggest a hand gesture with finger states (0 for closed, 1 for open).
Format your response as:
Gesture Name: [name]
Finger States: [thumb, index, middle, ring, pinky]

For example:
Gesture Name: victory
Finger States: [0, 1, 1, 0, 0]
"""
        
        response = self._generate_response(prompt)
        if response:
            return self._parse_gesture_suggestion(response)
        return None
    
    def _parse_gesture_suggestion(self, response: str) -> Optional[Dict]:
        """Parse AI response to extract gesture suggestion"""
        try:
            lines = response.strip().split('\n')
            gesture_name = None
            finger_states = None
            
            for line in lines:
                if 'Gesture Name:' in line:
                    gesture_name = line.split(':', 1)[1].strip()
                elif 'Finger States:' in line:
                    # Extract the list from the line
                    states_str = line.split(':', 1)[1].strip()
                    # Parse list notation [0, 1, 1, 0, 0]
                    states_str = states_str.replace('[', '').replace(']', '')
                    finger_states = [int(s.strip()) for s in states_str.split(',')]
            
            if gesture_name and finger_states and len(finger_states) == 5:
                return {
                    'name': gesture_name,
                    'finger_states': finger_states
                }
        except Exception as e:
            print(f"Error parsing gesture suggestion: {e}")
        
        return None
    
    def _generate_response(self, prompt: str) -> Optional[str]:
        """
        Generate AI response using configured provider
        
        Args:
            prompt: Input prompt
            
        Returns:
            AI response text or None
        """
        try:
            if self.provider == 'gemini' and self.gemini_client:
                response = self.gemini_client.generate_content(prompt)
                return response.text
            
            elif self.provider == 'openai' and self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant for hand gesture recognition and robotic control."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=200
                )
                return response.choices[0].message.content
            
        except Exception as e:
            print(f"Error generating AI response: {e}")
        
        return None
    
    def is_available(self) -> bool:
        """Check if AI assistant is available and configured"""
        return (self.gemini_client is not None) or (self.openai_client is not None)
