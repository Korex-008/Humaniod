"""Smart glass controller for robot integration."""

import bluetooth
import threading
import queue
import json
import time
from typing import Optional, Callable, Dict, Any
import logging


class SmartGlassController:
    """Main controller for smart glass integration with the robot."""
    
    def __init__(self, robot_bt_address: Optional[str] = None, port: int = 1):
        """
        Initialize smart glass controller.
        
        Args:
            robot_bt_address: Bluetooth MAC address (for client mode)
            port: Bluetooth RFCOMM port
        """
        self.robot_bt_address = robot_bt_address
        self.port = port
        self.server_socket = None
        self.client_socket = None
        self.connection = None
        self.running = False
        
        # Command queues
        self.command_queue = queue.Queue()
        self.response_queue = queue.Queue()
        
        # Callbacks
        self.on_command_received: Optional[Callable[[str], str]] = None
        
        # Logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    def start_server(self):
        """Start Bluetooth server (robot side)."""
        try:
            self.server_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.server_socket.bind(("", self.port))
            self.server_socket.listen(1)
            
            self.logger.info(f"Smart glass server started on port {self.port}")
            self.logger.info("Waiting for smart glass connection...")
            
            # Accept connection
            self.client_socket, address = self.server_socket.accept()
            self.connection = self.client_socket
            
            self.logger.info(f"Connected to smart glass: {address}")
            
            # Start communication thread
            self.running = True
            self.comm_thread = threading.Thread(target=self._server_communication_loop)
            self.comm_thread.daemon = True
            self.comm_thread.start()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start server: {e}")
            return False
    
    def connect_to_robot(self):
        """Connect to robot (smart glass side)."""
        if not self.robot_bt_address:
            self.logger.error("Robot Bluetooth address not set")
            return False
        
        try:
            self.connection = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.connection.connect((self.robot_bt_address, self.port))
            
            self.logger.info(f"Connected to robot: {self.robot_bt_address}")
            
            # Start communication thread
            self.running = True
            self.comm_thread = threading.Thread(target=self._client_communication_loop)
            self.comm_thread.daemon = True
            self.comm_thread.start()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to robot: {e}")
            return False
    
    def _server_communication_loop(self):
        """Server-side communication loop (robot)."""
        while self.running:
            try:
                # Receive data from smart glass
                data = self.client_socket.recv(1024)
                if data:
                    message = data.decode('utf-8').strip()
                    self.logger.info(f"Received: {message}")
                    
                    # Parse command
                    try:
                        command_data = json.loads(message)
                        command = command_data.get('command', message)
                    except json.JSONDecodeError:
                        command = message
                    
                    # Process command via callback
                    if self.on_command_received:
                        response = self.on_command_received(command)
                        
                        # Send response
                        if response:
                            self._send_message(response)
                    
                    # Queue command for retrieval
                    self.command_queue.put(command)
                
                # Check for outgoing messages
                try:
                    outgoing = self.response_queue.get_nowait()
                    self._send_message(outgoing)
                except queue.Empty:
                    pass
                
                time.sleep(0.01)
                
            except Exception as e:
                self.logger.error(f"Communication error: {e}")
                break
        
        self.logger.info("Server communication loop ended")
    
    def _client_communication_loop(self):
        """Client-side communication loop (smart glass)."""
        while self.running:
            try:
                # Check for outgoing commands
                try:
                    command = self.command_queue.get_nowait()
                    self._send_message(command)
                except queue.Empty:
                    pass
                
                # Receive responses from robot
                self.connection.settimeout(0.1)
                try:
                    data = self.connection.recv(1024)
                    if data:
                        message = data.decode('utf-8').strip()
                        self.logger.info(f"Received: {message}")
                        self.response_queue.put(message)
                except bluetooth.BluetoothError:
                    pass
                
                time.sleep(0.01)
                
            except Exception as e:
                self.logger.error(f"Communication error: {e}")
                break
        
        self.logger.info("Client communication loop ended")
    
    def send_command(self, command: str, **kwargs):
        """
        Send command to robot.
        
        Args:
            command: Command string
            **kwargs: Additional command parameters
        """
        # Create command message
        message = {
            'command': command,
            'params': kwargs,
            'timestamp': time.time()
        }
        
        message_str = json.dumps(message)
        self.command_queue.put(message_str)
        self.logger.info(f"Queued command: {command}")
    
    def get_command(self, timeout: float = 0.1) -> Optional[str]:
        """
        Get next command from queue.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            Command string or None
        """
        try:
            return self.command_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def send_response(self, response: str):
        """
        Send response to smart glass.
        
        Args:
            response: Response message
        """
        self.response_queue.put(response)
    
    def get_response(self, timeout: float = 0.1) -> Optional[str]:
        """
        Get response from robot.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            Response string or None
        """
        try:
            return self.response_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def _send_message(self, message: str):
        """Send message over Bluetooth."""
        try:
            if self.connection:
                self.connection.send(message.encode('utf-8'))
        except Exception as e:
            self.logger.error(f"Failed to send message: {e}")
    
    def is_connected(self) -> bool:
        """Check if connected."""
        return self.connection is not None and self.running
    
    def stop(self):
        """Stop controller and close connections."""
        self.running = False
        
        if self.comm_thread and self.comm_thread.is_alive():
            self.comm_thread.join(timeout=2)
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        if self.connection and self.connection != self.client_socket:
            try:
                self.connection.close()
            except:
                pass
        
        self.logger.info("Smart glass controller stopped")
