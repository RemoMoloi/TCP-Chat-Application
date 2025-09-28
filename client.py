#!/usr/bin/env python3
"""
TCP Chat Client
A client application that connects to the chat server and allows users to send/receive messages.
Uses threading to handle receiving messages while allowing user input.
"""

import socket
import threading
import sys
import time

class ChatClient:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.socket = None
        self.username = None
        self.running = False
        
    def connect_to_server(self):
        """Establish connection to the chat server"""
        try:
            # Create TCP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Set socket timeout for connection attempt
            self.socket.settimeout(10)
            
            # Connect to server
            print(f"Connecting to server at {self.host}:{self.port}...")
            self.socket.connect((self.host, self.port))
            
            # Remove timeout after successful connection
            self.socket.settimeout(None)
            
            print("Connected to server successfully!")
            return True
            
        except socket.timeout:
            print("Error: Connection timed out. Is the server running?")
            return False
        except socket.gaierror:
            print("Error: Could not resolve hostname.")
            return False
        except ConnectionRefusedError:
            print("Error: Connection refused. Is the server running?")
            return False
        except Exception as e:
            print(f"Error connecting to server: {e}")
            return False
    
    def authenticate(self):
        """Handle username authentication with server"""
        try:
            # Receive username prompt from server
            prompt = self.socket.recv(1024).decode('utf-8')
            print(prompt, end='')
            
            # Get username from user
            while True:
                username = input().strip()
                if username:
                    self.username = username
                    break
                print("Username cannot be empty. Please enter a valid username: ", end='')
            
            # Send username to server
            self.socket.send(username.encode('utf-8'))
            
            # Receive welcome message or error
            response = self.socket.recv(1024).decode('utf-8')
            print(response, end='')
            
            if "Invalid username" in response:
                return False
            
            return True
            
        except Exception as e:
            print(f"Error during authentication: {e}")
            return False
    
    def receive_messages(self):
        """Continuously receive and display messages from server"""
        while self.running:
            try:
                message = self.socket.recv(1024).decode('utf-8')
                if not message:
                    break
                
                # Print received message
                print(message, end='')
                
            except socket.error:
                if self.running:
                    print("\n[ERROR] Lost connection to server.")
                break
            except UnicodeDecodeError:
                print("\n[ERROR] Received invalid message encoding.")
                continue
    
    def send_messages(self):
        """Handle user input and send messages to server"""
        print("\n" + "="*50)
        print("You can now start chatting!")
        print("Type '/help' for available commands")
        print("Type '/quit' to leave the chat")
        print("="*50)
        
        while self.running:
            try:
                message = input()
                
                if not self.running:
                    break
                
                if message.strip() == '/quit':
                    self.running = False
                    break
                
                if message.strip():  # Don't send empty messages
                    self.socket.send(message.encode('utf-8'))
                    
            except EOFError:
                # Handle Ctrl+D
                self.running = False
                break
            except KeyboardInterrupt:
                # Handle Ctrl+C
                self.running = False
                break
            except Exception as e:
                if self.running:
                    print(f"\n[ERROR] Error sending message: {e}")
                break
    
    def start_chat(self):
        """Start the chat client"""
        # Connect to server
        if not self.connect_to_server():
            return False
        
        # Authenticate with server
        if not self.authenticate():
            self.disconnect()
            return False
        
        self.running = True
        
        # Start thread to receive messages
        receive_thread = threading.Thread(target=self.receive_messages)
        receive_thread.daemon = True
        receive_thread.start()
        
        # Handle user input in main thread
        try:
            self.send_messages()
        except KeyboardInterrupt:
            print("\n[INFO] Disconnecting...")
        finally:
            self.disconnect()
        
        return True
    
    def disconnect(self):
        """Disconnect from server and cleanup"""
        self.running = False
        
        if self.socket:
            try:
                # Send quit command if still connected
                self.socket.send('/quit'.encode('utf-8'))
                time.sleep(0.1)  # Give server time to process
            except:
                pass
            
            try:
                self.socket.close()
            except:
                pass
        
        print("Disconnected from server.")

def main():
    """Main function to run the chat client"""
    # Parse command line arguments for custom host/port
    host = 'localhost'
    port = 12345
    
    if len(sys.argv) == 3:
        try:
            host = sys.argv[1]
            port = int(sys.argv[2])
        except ValueError:
            print("Usage: python client.py [host] [port]")
            print("Port must be a valid integer.")
            sys.exit(1)
    elif len(sys.argv) == 2:
        print("Usage: python client.py [host] [port]")
        print("Please provide both host and port, or use defaults.")
        sys.exit(1)
    
    print("TCP Chat Client")
    print(f"Target server: {host}:{port}")
    print("-" * 30)
    
    client = ChatClient(host, port)
    
    try:
        success = client.start_chat()
        if not success:
            print("Failed to start chat session.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n[INFO] Chat client interrupted by user.")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
    finally:
        print("Chat client terminated.")

if __name__ == "__main__":
    main()