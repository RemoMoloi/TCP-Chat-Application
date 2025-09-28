"""
TCP Chat Server
A multi-threaded TCP server that handles multiple clients simultaneously.
Uses threading for concurrent connection handling.
"""

import socket
import threading
import sys
import time
from datetime import datetime

class ChatServer:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.clients = {}  # Dictionary to store client connections and info
        self.running = False
        self.server_socket = None
        
    def start_server(self):
        """Initialize and start the server"""
        try:
            # Create TCP socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Set socket options to reuse address
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind socket to address and port
            self.server_socket.bind((self.host, self.port))
            
            # Listen for incoming connections (max 10 pending connections)
            self.server_socket.listen(10)
            
            self.running = True
            print(f"[SERVER] Chat server started on {self.host}:{self.port}")
            print(f"[SERVER] Waiting for connections...")
            
            # Accept connections in a loop
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    print(f"[SERVER] New connection from {client_address}")
                    
                    # Create a new thread to handle the client
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address)
                    )
                    client_thread.daemon = True  # Thread dies when main program exits
                    client_thread.start()
                    
                except socket.error as e:
                    if self.running:  # Only print error if server is supposed to be running
                        print(f"[ERROR] Error accepting connection: {e}")
                    break
                    
        except Exception as e:
            print(f"[ERROR] Failed to start server: {e}")
        finally:
            self.cleanup()
    
    def handle_client(self, client_socket, client_address):
        """Handle individual client connection"""
        username = None
        try:
            # Request username from client
            client_socket.send("Enter your username: ".encode('utf-8'))
            username = client_socket.recv(1024).decode('utf-8').strip()
            
            if not username:
                client_socket.send("Invalid username. Disconnecting...\n".encode('utf-8'))
                return
            
            # Add client to the clients dictionary
            with threading.Lock():  # Thread-safe access to shared data
                self.clients[username] = {
                    'socket': client_socket,
                    'address': client_address,
                    'join_time': datetime.now()
                }
            
            # Notify all clients about new user
            welcome_msg = f"[SERVER] {username} joined the chat!"
            print(f"[SERVER] {username} ({client_address}) joined the chat")
            self.broadcast_message(welcome_msg, exclude_user=username)
            
            # Send welcome message to new user
            client_socket.send(f"Welcome to the chat, {username}! Type '/help' for commands.\n".encode('utf-8'))
            self.send_user_list(username)
            
            # Handle messages from this client
            while self.running:
                try:
                    message = client_socket.recv(1024).decode('utf-8').strip()
                    if not message:
                        break
                    
                    # Handle special commands
                    if message.startswith('/'):
                        self.handle_command(username, message)
                    else:
                        # Broadcast regular message
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        formatted_message = f"[{timestamp}] {username}: {message}"
                        print(formatted_message)  # Server log
                        self.broadcast_message(formatted_message, exclude_user=username)
                        
                except socket.error:
                    break
                except UnicodeDecodeError:
                    client_socket.send("Error: Invalid character encoding.\n".encode('utf-8'))
                    
        except Exception as e:
            print(f"[ERROR] Error handling client {client_address}: {e}")
        finally:
            # Clean up when client disconnects
            self.disconnect_client(username, client_socket)
    
    def handle_command(self, username, command):
        """Handle special chat commands"""
        client_socket = self.clients[username]['socket']
        
        if command == '/help':
            help_text = """
Available commands:
/help - Show this help message
/users - List all connected users
/quit - Leave the chat
/time - Show current server time
"""
            client_socket.send(help_text.encode('utf-8'))
            
        elif command == '/users':
            self.send_user_list(username)
            
        elif command == '/quit':
            client_socket.send("Goodbye!\n".encode('utf-8'))
            client_socket.close()
            
        elif command == '/time':
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            client_socket.send(f"Server time: {current_time}\n".encode('utf-8'))
            
        else:
            client_socket.send(f"Unknown command: {command}. Type '/help' for available commands.\n".encode('utf-8'))
    
    def send_user_list(self, requesting_user):
        """Send list of connected users to a specific client"""
        with threading.Lock():
            if requesting_user in self.clients:
                user_list = "Connected users:\n"
                for user, info in self.clients.items():
                    join_time = info['join_time'].strftime("%H:%M:%S")
                    user_list += f"  - {user} (joined at {join_time})\n"
                
                self.clients[requesting_user]['socket'].send(user_list.encode('utf-8'))
    
    def broadcast_message(self, message, exclude_user=None):
        """Send message to all connected clients except the excluded user"""
        disconnected_users = []
        
        with threading.Lock():
            for username, client_info in self.clients.items():
                if username != exclude_user:
                    try:
                        client_info['socket'].send((message + '\n').encode('utf-8'))
                    except socket.error:
                        # Mark user for disconnection if send fails
                        disconnected_users.append(username)
        
        # Clean up disconnected users
        for username in disconnected_users:
            print(f"[SERVER] Removing disconnected user: {username}")
            with threading.Lock():
                if username in self.clients:
                    del self.clients[username]
    
    def disconnect_client(self, username, client_socket):
        """Handle client disconnection"""
        try:
            client_socket.close()
        except:
            pass
        
        if username:
            with threading.Lock():
                if username in self.clients:
                    del self.clients[username]
            
            # Notify other clients
            leave_msg = f"[SERVER] {username} left the chat."
            print(f"[SERVER] {username} disconnected")
            self.broadcast_message(leave_msg)
    
    def cleanup(self):
        """Clean up server resources"""
        self.running = False
        
        # Close all client connections
        with threading.Lock():
            for username, client_info in self.clients.items():
                try:
                    client_info['socket'].close()
                except:
                    pass
            self.clients.clear()
        
        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        print("[SERVER] Server shut down.")
    
    def stop_server(self):
        """Stop the server gracefully"""
        print("[SERVER] Shutting down server...")
        self.cleanup()

def main():
    server = ChatServer()
    
    try:
        server.start_server()
    except KeyboardInterrupt:
        print("\n[SERVER] Keyboard interrupt received")
    finally:
        server.stop_server()

if __name__ == "__main__":
    main()