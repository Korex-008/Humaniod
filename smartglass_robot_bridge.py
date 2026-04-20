"""Bridge module integrating smart glass gesture recognition with robot control."""

import cv2
import numpy as np
from typing import Optional, Dict, Any
import time
import logging

from .gesture_recognizer import GestureRecognizer
from .display_manager import DisplayManager
from ..controllers.motion_controller import MotionController


class SmartGlassRobotBridge:
    """Bridges smart glass gesture recognition with robot motion control."""
    
    def __init__(self, 
                 motion_controller: MotionController,
                 camera_id: int = 0,
                 gesture_sensitivity: float = 0.7,
                 robot_speed: float = 0.5,
                 display_width: int = 640,
                 display_height: int = 480):
        """
        Initialize the smart glass robot bridge.
        
        Args:
            motion_controller: Robot motion controller instance
            camera_id: Camera device ID for gesture recognition
            gesture_sensitivity: Gesture detection confidence (0-1)
            robot_speed: Default robot movement speed (0-1)
            display_width: Display/camera width in pixels
            display_height: Display/camera height in pixels
        """
        self.motion_controller = motion_controller
        self.robot_speed = robot_speed
        
        # Initialize components
        self.gesture_recognizer = GestureRecognizer(sensitivity=gesture_sensitivity)
        self.display_manager = DisplayManager(display_width, display_height)
        
        # Camera setup
        self.camera_id = camera_id
        self.camera = None
        
        # State tracking
        self.current_command = None
        self.last_gesture = None
        self.running = False
        
        # Statistics
        self.stats = {
            'gestures_detected': 0,
            'commands_executed': 0,
            'start_time': None
        }
        
        # Logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Get gesture-to-command mapping
        self.command_map = self.gesture_recognizer.get_gesture_command_map()
        
    def start(self):
        """Start the gesture control system."""
        self.logger.info("Starting Smart Glass Robot Bridge...")
        
        # Open camera
        self.camera = cv2.VideoCapture(self.camera_id)
        if not self.camera.isOpened():
            self.logger.error(f"Failed to open camera {self.camera_id}")
            return False
        
        # Set camera properties
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.display_manager.width)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.display_manager.height)
        
        self.running = True
        self.stats['start_time'] = time.time()
        
        self.logger.info("Smart Glass Robot Bridge started successfully")
        return True
    
    def process_frame(self) -> Optional[np.ndarray]:
        """
        Process a single frame from camera.
        
        Returns:
            Processed frame with AR overlay, or None if failed
        """
        if not self.camera or not self.camera.isOpened():
            return None
        
        # Capture frame
        ret, frame = self.camera.read()
        if not ret:
            self.logger.warning("Failed to capture frame")
            return None
        
        # Recognize gesture
        gesture, annotated_frame = self.gesture_recognizer.recognize(frame)
        
        # Process gesture if detected
        if gesture != GestureRecognizer.GESTURE_UNKNOWN:
            self.last_gesture = gesture
            self.stats['gestures_detected'] += 1
            
            # Map gesture to command
            command = self.command_map.get(gesture)
            if command:
                self._execute_command(command)
        
        # Create AR overlay
        robot_status = self._get_robot_status()
        display_frame = self.display_manager.create_overlay(
            annotated_frame,
            robot_status,
            self.current_command,
            self.last_gesture
        )
        
        return display_frame
    
    def _execute_command(self, command: str):
        """
        Execute a robot command.
        
        Args:
            command: Command string (e.g., "CMD_WALK_FORWARD")
        """
        if command == self.current_command:
            # Already executing this command
            return
        
        self.current_command = command
        self.stats['commands_executed'] += 1
        
        self.logger.info(f"Executing command: {command}")
        
        # Execute via motion controller
        try:
            self.motion_controller.execute_command(command, speed=self.robot_speed)
        except Exception as e:
            self.logger.error(f"Failed to execute command {command}: {e}")
    
    def _get_robot_status(self) -> Dict[str, Any]:
        """
        Get current robot status for display.
        
        Returns:
            Dictionary with robot status information
        """
        return {
            'name': 'Smart Humanoid Robot',
            'connection': 'Connected',
            'battery': 85,  # TODO: Get from actual sensor
            'mode': 'Gesture Control'
        }
    
    def run_loop(self, display: bool = True):
        """
        Run the main control loop.
        
        Args:
            display: Whether to show the video feed
        """
        if not self.start():
            return
        
        self.logger.info("Starting control loop. Press 'q' to quit.")
        
        try:
            while self.running:
                frame = self.process_frame()
                
                if frame is None:
                    break
                
                if display:
                    cv2.imshow('Smart Glass Robot Control', frame)
                    
                    # Check for quit key
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q'):
                        self.logger.info("Quit key pressed")
                        break
                
                # Small delay to prevent high CPU usage
                time.sleep(0.01)
        
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        
        finally:
            self.stop()
    
    def stop(self):
        """Stop the gesture control system and cleanup resources."""
        self.logger.info("Stopping Smart Glass Robot Bridge...")
        
        self.running = False
        
        # Stop robot
        try:
            self.motion_controller.stop()
        except:
            pass
        
        # Release resources
        if self.camera:
            self.camera.release()
        
        cv2.destroyAllWindows()
        
        self.gesture_recognizer.release()
        
        # Print statistics
        if self.stats['start_time']:
            duration = time.time() - self.stats['start_time']
            self.logger.info(f"Session duration: {duration:.1f}s")
            self.logger.info(f"Gestures detected: {self.stats['gestures_detected']}")
            self.logger.info(f"Commands executed: {self.stats['commands_executed']}")
        
        self.logger.info("Smart Glass Robot Bridge stopped")
    
    def print_gesture_map(self):
        """Print the gesture-to-command mapping."""
        print("\n" + "="*50)
        print("GESTURE TO COMMAND MAPPING")
        print("="*50)
        for gesture, command in self.command_map.items():
            print(f"  {gesture:15} -> {command}")
        print("="*50 + "\n")
