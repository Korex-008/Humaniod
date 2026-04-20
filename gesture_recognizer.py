"""Hand gesture recognition using MediaPipe for robot control."""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple, Dict
import time


class GestureRecognizer:
    """Recognizes hand gestures from camera feed using MediaPipe."""
    
    # Gesture types
    GESTURE_STOP = "stop"
    GESTURE_FORWARD = "forward"
    GESTURE_BACKWARD = "backward"
    GESTURE_LEFT = "left"
    GESTURE_RIGHT = "right"
    GESTURE_WAVE = "wave"
    GESTURE_POINT = "point"
    GESTURE_FIST = "fist"
    GESTURE_UNKNOWN = "unknown"
    
    def __init__(self, sensitivity: float = 0.7):
        """
        Initialize gesture recognizer.
        
        Args:
            sensitivity: Detection confidence threshold (0-1)
        """
        self.sensitivity = sensitivity
        
        # Initialize MediaPipe
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=sensitivity,
            min_tracking_confidence=sensitivity
        )
        
        self.last_gesture = None
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.5  # seconds between gestures
        
    def recognize(self, frame: np.ndarray) -> Tuple[str, Optional[np.ndarray]]:
        """
        Recognize gesture from video frame.
        
        Args:
            frame: Input BGR image from camera
            
        Returns:
            Tuple of (gesture_name, annotated_frame)
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        gesture = self.GESTURE_UNKNOWN
        annotated_frame = frame.copy()
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    annotated_frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # Analyze gesture
                gesture = self._analyze_hand_shape(hand_landmarks)
                
        # Apply cooldown to prevent rapid gesture triggering
        current_time = time.time()
        if gesture != self.GESTURE_UNKNOWN:
            if (current_time - self.last_gesture_time) > self.gesture_cooldown:
                self.last_gesture = gesture
                self.last_gesture_time = current_time
                return gesture, annotated_frame
            else:
                return self.GESTURE_UNKNOWN, annotated_frame
        
        return gesture, annotated_frame
    
    def _analyze_hand_shape(self, hand_landmarks) -> str:
        """
        Analyze hand landmarks to determine gesture.
        
        Args:
            hand_landmarks: MediaPipe hand landmarks
            
        Returns:
            Detected gesture name
        """
        # Get landmark positions
        landmarks = hand_landmarks.landmark
        
        # Extract key points
        thumb_tip = landmarks[self.mp_hands.HandLandmark.THUMB_TIP]
        index_tip = landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
        middle_tip = landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        ring_tip = landmarks[self.mp_hands.HandLandmark.RING_FINGER_TIP]
        pinky_tip = landmarks[self.mp_hands.HandLandmark.PINKY_TIP]
        
        index_mcp = landmarks[self.mp_hands.HandLandmark.INDEX_FINGER_MCP]
        middle_mcp = landmarks[self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
        ring_mcp = landmarks[self.mp_hands.HandLandmark.RING_FINGER_MCP]
        pinky_mcp = landmarks[self.mp_hands.HandLandmark.PINKY_MCP]
        
        wrist = landmarks[self.mp_hands.HandLandmark.WRIST]
        
        # Check if fingers are extended
        fingers_extended = {
            'thumb': thumb_tip.x < landmarks[self.mp_hands.HandLandmark.THUMB_IP].x - 0.05,
            'index': index_tip.y < index_mcp.y,
            'middle': middle_tip.y < middle_mcp.y,
            'ring': ring_tip.y < ring_mcp.y,
            'pinky': pinky_tip.y < pinky_mcp.y
        }
        
        extended_count = sum(fingers_extended.values())
        
        # Gesture recognition logic
        
        # Open palm (all fingers extended) - STOP
        if extended_count >= 4:
            return self.GESTURE_STOP
        
        # Fist (no fingers extended) - FORWARD
        if extended_count == 0:
            return self.GESTURE_FIST
        
        # Index finger only - POINT
        if fingers_extended['index'] and extended_count == 1:
            # Check pointing direction
            hand_center_x = (index_mcp.x + middle_mcp.x + ring_mcp.x + pinky_mcp.x) / 4
            
            if index_tip.x < hand_center_x - 0.1:
                return self.GESTURE_LEFT
            elif index_tip.x > hand_center_x + 0.1:
                return self.GESTURE_RIGHT
            else:
                return self.GESTURE_POINT
        
        # Two fingers (peace sign or pointing)
        if extended_count == 2 and fingers_extended['index'] and fingers_extended['middle']:
            return self.GESTURE_WAVE
        
        return self.GESTURE_UNKNOWN
    
    def get_gesture_command_map(self) -> Dict[str, str]:
        """
        Get mapping of gestures to robot commands.
        
        Returns:
            Dictionary mapping gesture names to command strings
        """
        return {
            self.GESTURE_STOP: "CMD_STOP",
            self.GESTURE_FIST: "CMD_WALK_FORWARD",
            self.GESTURE_LEFT: "CMD_TURN_LEFT",
            self.GESTURE_RIGHT: "CMD_TURN_RIGHT",
            self.GESTURE_WAVE: "CMD_WAVE",
            self.GESTURE_POINT: "CMD_POINT"
        }
    
    def release(self):
        """Release MediaPipe resources."""
        self.hands.close()
