# TCP Chat Application

A simple networked chat application built using TCP sockets in Python. This application demonstrates socket programming principles, concurrent connection handling, and basic network communication protocols.

## Features

- **Multi-client Support**: Server can handle multiple clients simultaneously using threading
- **Real-time Messaging**: Instant message broadcasting to all connected clients
- **User Management**: Username-based client identification and user listing
- **Command System**: Built-in commands for enhanced user interaction
- **Error Handling**: Robust error handling for network issues and unexpected disconnections
- **Graceful Shutdown**: Proper cleanup of resources and connections

## Files Structure

```
chat-application/
├── server.py          # Chat server implementation
├── client.py          # Chat client implementation
├── README.md          # This file
```

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## Compilation and Setup

Since this is a Python application, no compilation is required. Simply ensure you have Python 3.6+ installed on your system.

### Verify Python Installation
```bash
python3 --version
```

## Running the Application

### Step 1: Start the Server

Open a terminal and run:
```bash
python3 server.py
```

The server will start and display:
```
[SERVER] Chat server started on localhost:12345
[SERVER] Waiting for connections...
```

### Step 2: Connect Clients

Open additional terminal windows/tabs for each client and run:
```bash
python3 client.py
```

For custom host/port:
```bash
python3 client.py <hostname> <port>
```

Example:
```bash
python3 client.py 192.168.1.100 8080
```

## Usage Instructions

### For Clients

1. **Connect**: Run the client script
2. **Enter Username**: Provide a unique username when prompted
3. **Start Chatting**: Type messages and press Enter to send
4. **Use Commands**: Type commands starting with '/' (see below)
5. **Quit**: Type `/quit` or press Ctrl+C to disconnect

### Available Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/users` | List all connected users |
| `/quit` | Leave the chat |
| `/time` | Show current server time |

### Example Chat Session

```
Connecting to server at localhost:12345...
Connected to server successfully!
Enter your username: Alice
Welcome to the chat, Alice! Type '/help' for commands.
Connected users:
  - Alice (joined at 14:30:15)

==================================================
You can now start chatting!
Type '/help' for available commands
Type '/quit' to leave the chat
==================================================

[SERVER] Bob joined the chat!
Hello everyone!
[14:30:45] Bob: Hi Alice!
How are you doing?
[14:30:52] Bob: I'm good, thanks!
```

## Technical Implementation

### Server Architecture

- **Main Thread**: Accepts incoming connections
- **Client Threads**: Each client connection is handled in a separate thread
- **Thread-Safe Operations**: Uses threading locks for shared data access
- **Connection Management**: Maintains a dictionary of active client connections

### Key Socket Operations Used

1. **Socket Creation**: `socket.socket(AF_INET, SOCK_STREAM)`
2. **Binding**: `socket.bind((host, port))`
3. **Listening**: `socket.listen(backlog)`
4. **Accepting**: `socket.accept()`
5. **Sending/Receiving**: `socket.send()` / `socket.recv()`
6. **Connection Management**: Proper socket closure and cleanup

### Error Handling

- Connection timeouts and failures
- Network interruptions
- Invalid data encoding
- Client disconnections
- Server shutdown scenarios

## Troubleshooting

### Common Issues

1. **"Address already in use" error**
   - Wait a few seconds and try again
   - The server sets `SO_REUSEADDR` to minimize this issue

2. **"Connection refused" error**
   - Ensure the server is running before starting clients
   - Check if the port is blocked by firewall

3. **Client appears stuck**
   - Press Enter to refresh
   - Check network connectivity
   - Try restarting the client

### Testing Multiple Clients

1. Start the server in one terminal
2. Open multiple terminal windows
3. Run the client script in each terminal
4. Use different usernames for each client
5. Test messaging between clients

## Network Configuration

- **Default Host**: localhost (127.0.0.1)
- **Default Port**: 12345
- **Protocol**: TCP/IPv4
- **Maximum Pending Connections**: 10
- **Buffer Size**: 1024 bytes

## Security Considerations

This is a basic implementation for educational purposes. For production use, consider:

- SSL/TLS encryption
- User authentication
- Input validation and sanitization  
- Rate limiting
- Logging and monitoring

## Extending the Application

Possible enhancements:
- Private messaging between users
- Chat rooms/channels
- Message history persistence
- File transfer capabilities
- GUI interface
- Web-based client