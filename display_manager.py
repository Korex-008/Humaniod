"""Display manager for smart glass visual feedback."""

import cv2
import numpy as np
from typing import Optional, Dict, Any
import io
import base64


class DisplayManager:
    """Manages visual feedback and AR overlay for smart glass display."""
    
    def __init__(self, display_width: int = 640, display_height: int = 480):
        """
        Initialize display manager.
        
        Args:
            display_width: Width of smart glass display
            display_height: Height of smart glass display
        """
        self.width = display_width
        self.height = display_height
        self.overlay_alpha = 0.6
        
        # Colors (BGR format)
        self.COLOR_SUCCESS = (0, 255, 0)
        self.COLOR_WARNING = (0, 165, 255)
        self.COLOR_ERROR = (0, 0, 255)
        self.COLOR_INFO = (255, 255, 0)
        self.COLOR_TEXT = (255, 255, 255)
        
    def create_overlay(self, 
                       robot_frame: np.ndarray,
                       robot_status: Dict[str, Any],
                       current_command: Optional[str] = None,
                       gesture_detected: Optional[str] = None) -> np.ndarray:
        """
        Create AR overlay on robot camera feed.
        
        Args:
            robot_frame: Frame from robot's camera
            robot_status: Dictionary with robot status info
            current_command: Currently executing command
            gesture_detected: Last detected gesture
            
        Returns:
            Frame with AR overlay
        """
        # Resize frame to display size
        frame = cv2.resize(robot_frame, (self.width, self.height))
        overlay = frame.copy()
        
        # Draw status panel
        self._draw_status_panel(overlay, robot_status)
        
        # Draw command indicator
        if current_command:
            self._draw_command_indicator(overlay, current_command)
        
        # Draw gesture feedback
        if gesture_detected and gesture_detected != "unknown":
            self._draw_gesture_feedback(overlay, gesture_detected)
        
        # Blend overlay with original frame
        result = cv2.addWeighted(frame, 1 - self.overlay_alpha, overlay, self.overlay_alpha, 0)
        
        return result
    
    def _draw_status_panel(self, frame: np.ndarray, status: Dict[str, Any]):
        """Draw robot status panel on frame."""
        # Panel background
        panel_height = 80
        cv2.rectangle(frame, (0, 0), (self.width, panel_height), (0, 0, 0), -1)
        cv2.rectangle(frame, (0, 0), (self.width, panel_height), self.COLOR_INFO, 2)
        
        # Robot name
        robot_name = status.get('name', 'Smart Robot')
        cv2.putText(frame, robot_name, (10, 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.COLOR_TEXT, 2)
        
        # Connection status
        connection = status.get('connection', 'Connected')
        conn_color = self.COLOR_SUCCESS if connection == 'Connected' else self.COLOR_ERROR
        cv2.putText(frame, f"Status: {connection}", (10, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, conn_color, 1)
        
        # Battery level (if available)
        battery = status.get('battery', None)
        if battery is not None:
            battery_color = self.COLOR_SUCCESS if battery > 50 else self.COLOR_WARNING
            if battery < 20:
                battery_color = self.COLOR_ERROR
            cv2.putText(frame, f"Battery: {battery}%", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, battery_color, 1)
        
        # Mode
        mode = status.get('mode', 'Manual')
        cv2.putText(frame, f"Mode: {mode}", (self.width - 150, 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLOR_TEXT, 1)
    
    def _draw_command_indicator(self, frame: np.ndarray, command: str):
        """Draw current command indicator."""
        # Command box at bottom
        box_height = 50
        box_y = self.height - box_height
        
        cv2.rectangle(frame, (0, box_y), (self.width, self.height), (0, 0, 0), -1)
        cv2.rectangle(frame, (0, box_y), (self.width, self.height), self.COLOR_SUCCESS, 2)
        
        # Command text
        command_text = self._format_command_text(command)
        cv2.putText(frame, f"Command: {command_text}", (10, box_y + 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_SUCCESS, 2)
    
    def _draw_gesture_feedback(self, frame: np.ndarray, gesture: str):
        """Draw gesture recognition feedback."""
        # Gesture icon position
        icon_x = self.width - 120
        icon_y = self.height // 2 - 60
        icon_size = 100
        
        # Draw semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (icon_x - 10, icon_y - 10), 
                     (icon_x + icon_size + 10, icon_y + icon_size + 10),
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Draw gesture icon (simplified representation)
        self._draw_gesture_icon(frame, gesture, icon_x, icon_y, icon_size)
        
        # Gesture label
        cv2.putText(frame, gesture.upper(), (icon_x - 10, icon_y + icon_size + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLOR_INFO, 2)
    
    def _draw_gesture_icon(self, frame: np.ndarray, gesture: str, x: int, y: int, size: int):
        """Draw simplified icon for gesture."""
        center_x = x + size // 2
        center_y = y + size // 2
        
        if gesture == "stop":
            # Draw open palm
            cv2.circle(frame, (center_x, center_y), size // 3, self.COLOR_WARNING, -1)
            cv2.putText(frame, "STOP", (x + 10, center_y + 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        elif gesture == "fist":
            # Draw fist
            cv2.circle(frame, (center_x, center_y), size // 4, self.COLOR_SUCCESS, -1)
        
        elif gesture in ["left", "right"]:
            # Draw arrow
            direction = -1 if gesture == "left" else 1
            cv2.arrowedLine(frame, 
                          (center_x - direction * 30, center_y),
                          (center_x + direction * 30, center_y),
                          self.COLOR_INFO, 3, tipLength=0.4)
        
        elif gesture == "wave":
            # Draw wave symbol
            cv2.putText(frame, "~", (center_x - 15, center_y + 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 2, self.COLOR_INFO, 3)
    
    def _format_command_text(self, command: str) -> str:
        """Format command string for display."""
        command_map = {
            "CMD_WALK_FORWARD": "Walking Forward",
            "CMD_WALK_BACKWARD": "Walking Backward",
            "CMD_TURN_LEFT": "Turning Left",
            "CMD_TURN_RIGHT": "Turning Right",
            "CMD_STOP": "Stopped",
            "CMD_WAVE": "Waving",
            "CMD_POINT": "Pointing",
            "CMD_PICK_UP": "Picking Up"
        }
        return command_map.get(command, command.replace("CMD_", "").replace("_", " ").title())
    
    def encode_frame_base64(self, frame: np.ndarray) -> str:
        """
        Encode frame as base64 string for transmission.
        
        Args:
            frame: Input frame
            
        Returns:
            Base64 encoded JPEG string
        """
        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        
        # Convert to base64
        jpg_as_text = base64.b64encode(buffer).decode('utf-8')
        
        return jpg_as_text
    
    def decode_frame_base64(self, base64_string: str) -> np.ndarray:
        """
        Decode base64 string to frame.
        
        Args:
            base64_string: Base64 encoded JPEG
            
        Returns:
            Decoded frame
        """
        # Decode base64
        img_data = base64.b64decode(base64_string)
        
        # Convert to numpy array
        nparr = np.frombuffer(img_data, np.uint8)
        
        # Decode image
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        return frame
