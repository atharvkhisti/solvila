# Solvila

**A lightweight CLI debugging and testing tool for Solace PubSub+ messaging systems.**

Solvila is a portable command-line tool for testing and debugging Solace messaging workflows - similar to SDKPerf or Try-Me in Solace PubSub+ Manager.

---

## Installation

### Windows (Easiest)

1. Download `solvila.exe`
2. Double-click to run, or add to PATH (see below)

### Mac / Linux

```bash
# Clone or download this repo
git clone https://github.com/YOUR_USERNAME/solvila.git
cd solvila

# Install dependencies
pip install -r requirements.txt

# Run
python src/main.py --help

# Or create an alias for convenience
alias solvila="python $(pwd)/src/main.py"
```

---

## Adding to PATH

### Windows

1. Create folder: `C:\Solvila\`
2. Copy `solvila.exe` to `C:\Solvila\`
3. Press `Win + S` → Search "Environment Variables"
4. Click "Edit the system environment variables"
5. Click "Environment Variables" button
6. Under "User variables", select `Path` → Click "Edit"
7. Click "New" → Add `C:\Solvila`
8. Click OK on all dialogs
9. **Restart your terminal**

### Mac / Linux

```bash
# Option 1: Create alias (add to ~/.bashrc or ~/.zshrc)
alias solvila="python /path/to/solvila/src/main.py"

# Option 2: Create shell script
echo '#!/bin/bash
python /path/to/solvila/src/main.py "$@"' > /usr/local/bin/solvila
chmod +x /usr/local/bin/solvila
```

---

## Quick Start

### 1. Configure your broker

```bash
solvila configure
```

Enter your Solace broker details:
```
Broker Host: tcp://localhost:55555
Message VPN: default
Username: admin
Password: ****
```

### 2. Test connection

```bash
solvila test
```

### 3. Start messaging!

```bash
solvila pub orders/test "Hello World"
```

---

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `configure` | Set up broker connection | `solvila configure` |
| `test` | Test broker connection | `solvila test` |
| `pub` | Publish message to topic | `solvila pub orders/new "Hello"` |
| `pub-queue` | Publish message to queue | `solvila pub-queue myQueue "Hello"` |
| `sub` | Subscribe to topic | `solvila sub orders/>` |
| `queue` | Receive from queue | `solvila queue myQueue` |
| `help` | Show help | `solvila help` |

---

## Usage Examples

### Publish Messages

```bash
# Single message
solvila pub orders/new "Order Created"

# Multiple messages (performance testing)
solvila pub test/topic "Hello" --count 100
```

### Subscribe to Topics

```bash
# Specific topic
solvila sub orders/new

# Wildcard - all orders
solvila sub "orders/>"
```

### Queue Operations

```bash
# Publish to queue
solvila pub-queue ordersQueue "New Order"

# Consume from queue
solvila queue ordersQueue
```

### Performance Testing

```bash
# Send 1000 messages
solvila pub perf/test "Test message" --count 1000
```

---

## Broker Connection Formats

| Protocol | Format | Default Port |
|----------|--------|--------------|
| SMF (TCP) | `tcp://host:port` | 55555 |
| SMF (TLS) | `tcps://host:port` | 55443 |
| WebSocket | `ws://host:port` | 8008 |
| WebSocket (TLS) | `wss://host:port` | 8443 |

**Example configurations:**
```
Local Docker:     tcp://localhost:55555
Solace Cloud:     tcps://mr-xxxxx.messaging.solace.cloud:55443
```

---

## Configuration

Your broker settings are saved to:
```
~/.solvila/config.json
```

To change brokers, run `solvila configure` again.

---

## Project Structure

```
solvila/
├── solvila.exe          # Windows executable
├── requirements.txt     # Python dependencies
├── README.md
└── src/
    ├── main.py          # Entry point for Python
    └── solvila/
        ├── cli.py       # CLI commands
        ├── config.py    # Configuration
        ├── publisher.py # Publish messages
        ├── subscriber.py # Subscribe to topics
        └── queue_receiver.py # Queue operations
```

---

## Troubleshooting

### "solvila is not recognized"
- Windows: Add `C:\Solvila` to PATH and restart terminal
- Mac/Linux: Set up alias or PATH (see installation)

### Connection failed
- Check the protocol (`tcp://` not `http://`)
- Port 55555 = SMF, Port 8008 = WebSocket
- Port 8080/8180 = Web UI (wrong port!)

### Queue not found
- Create the queue in Solace Manager first
- URL: `http://localhost:8080`

---

## Requirements

- **Windows**: Just download and run `solvila.exe`
- **Mac/Linux**: Python 3.8+ and `pip install -r requirements.txt`

---

## License

MIT License
