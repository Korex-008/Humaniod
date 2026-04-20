class MotionController:
    def __init__(self, motor_driver):
        self.motor_driver = motor_driver

    def move_forward(self, speed):
        self.motor_driver.set_speed(speed)
        self.motor_driver.move("forward")

    def move_backward(self, speed):
        self.motor_driver.set_speed(speed)
        self.motor_driver.move("backward")

    def turn_left(self, speed):
        self.motor_driver.set_speed(speed)
        self.motor_driver.turn("left")

    def turn_right(self, speed):
        self.motor_driver.set_speed(speed)
        self.motor_driver.turn("right")

    def stop(self):
        self.motor_driver.stop()

    def execute_command(self, command: str, speed: float = 0.5):
        """
        Execute a high-level command string.
        
        Args:
            command: Command string (e.g., "CMD_WALK_FORWARD", "CMD_TURN_LEFT")
            speed: Movement speed (0-1)
        """
        # Map commands to motion methods
        command_handlers = {
            "CMD_STOP": lambda: self.stop(),
            "CMD_WALK_FORWARD": lambda: self.move_forward(speed),
            "CMD_WALK_BACKWARD": lambda: self.move_backward(speed),
            "CMD_TURN_LEFT": lambda: self.turn_left(speed),
            "CMD_TURN_RIGHT": lambda: self.turn_right(speed),
            "CMD_WAVE": lambda: self.stop(),  # Stop for gesture actions
            "CMD_POINT": lambda: self.stop()  # Stop for gesture actions
        }
        
        # Execute command if it exists
        handler = command_handlers.get(command)
        if handler:
            handler()
        else:
            print(f"Unknown command: {command}")