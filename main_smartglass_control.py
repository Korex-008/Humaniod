"""Main script for smart glass gesture-based robot control."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from robot.config import RobotConfig
from robot.controllers.motion_controller import MotionController
from robot.hardware.motor_driver import MotorDriver
from robot.smartglass import SmartGlassRobotBridge


def create_simulated_motor_driver():
    """Create a simulated motor driver for testing without hardware."""
    
    class SimulatedMotorDriver:
        """Simulated motor driver that prints actions instead of controlling hardware."""
        
        def __init__(self):
            print("[MOTOR] Simulated motor driver initialized")
            self.current_speed = 0
        
        def set_speed(self, speed):
            self.current_speed = speed
            print(f"[MOTOR] Speed set to: {speed}")
        
        def move(self, direction):
            print(f"[MOTOR] Moving {direction} at speed {self.current_speed}")
        
        def turn(self, direction):
            print(f"[MOTOR] Turning {direction} at speed {self.current_speed}")
        
        def stop(self):
            print("[MOTOR] Stopped")
            self.current_speed = 0
    
    return SimulatedMotorDriver()


def main():
    """Main entry point for smart glass robot control."""
    
    print("=" * 60)
    print("SMART GLASS ROBOT CONTROL SYSTEM")
    print("=" * 60)
    print()
    
    # Load configuration
    config = RobotConfig()
    sg_config = config.get_smartglass_config()
    
    print("Initializing components...")
    
    # Create motor driver (simulated for testing)
    # To use real hardware, replace with: motor_driver = MotorDriver(pins)
    motor_driver = create_simulated_motor_driver()
    
    # Create motion controller
    motion_controller = MotionController(motor_driver)
    
    # Create smart glass robot bridge
    bridge = SmartGlassRobotBridge(
        motion_controller=motion_controller,
        camera_id=sg_config['camera']['device_id'],
        gesture_sensitivity=sg_config['gesture_recognition']['sensitivity'],
        robot_speed=sg_config['robot_control']['default_speed'],
        display_width=sg_config['camera']['width'],
        display_height=sg_config['camera']['height']
    )
    
    # Print gesture mapping
    bridge.print_gesture_map()
    
    print("\nStarting gesture control...")
    print("Perform gestures in front of the camera:")
    print("  - Open palm (5 fingers) -> STOP")
    print("  - Closed fist -> MOVE FORWARD")
    print("  - Point left -> TURN LEFT")
    print("  - Point right -> TURN RIGHT")
    print("  - Peace sign (2 fingers) -> WAVE")
    print("\nPress 'q' in the video window to quit")
    print()
    
    # Run the control loop
    try:
        bridge.run_loop(display=sg_config['robot_control']['enable_display'])
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\nShutdown complete.")


if __name__ == "__main__":
    main()
