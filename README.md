# NetControl - Windows Network Application Manager

A Python-based network monitoring and firewall management tool for Windows that allows you to view, block, and allow internet access for applications running on your system.

## Features

- 🔍 **Monitor Network Connections**: View all applications currently using network connections
- 🛡️ **Block Applications**: Restrict internet access for specific applications
- ✅ **Allow Applications**: Remove firewall blocks and restore internet access
- 📊 **Interactive Menu**: User-friendly command-line interface
- 🔐 **Firewall Integration**: Uses Windows built-in firewall rules for traffic control

## Prerequisites

- **Windows Operating System** (uses Windows Firewall)
- **Administrator Privileges** (required for firewall modifications)
- Python 3.6 or higher

## Installation

1. Clone or download this repository

2. Install the required dependencies:
```bash
pip install psutil
```

## Usage

### Running the Program

**Important**: You must run this program as Administrator to modify firewall rules.

```bash
python netcontrol.py
```

Or right-click on the command prompt/PowerShell and select "Run as Administrator".

### Main Menu Options

1. **Display internet-connected applications** - Shows all active network connections
2. **Block an application** - Select an application from the list and block its internet access
3. **Allow an application** - Remove an existing firewall block rule
4. **Exit** - Close the program

### Example Workflow

1. Launch the program as Administrator
2. Select option `1` to view all active network applications
3. Note the number next to the application you want to block
4. Select option `2` and enter the application number
5. Confirm the action to create the firewall rule

## How It Works

### Network Monitoring
- Uses `psutil` library to scan all established network connections
- Extracts process information (PID, name, executable path, IP addresses)
- Removes duplicate entries for cleaner display

### Firewall Management
- Creates Windows Firewall outbound rules using `netsh advfirewall` commands
- Rules are named with the prefix `NetControl_` for easy identification
- Blocks or allows specific executables from accessing the network

### Functions Overview

| Function | Description |
|----------|-------------|
| `get_network_processes()` | Scans and returns active network processes |
| `display_processes()` | Formats and displays process list |
| `block_process_firewall()` | Creates/removes Windows Firewall rules |
| `block_by_pid()` | Blocks application using its process ID |
| `interactive_menu()` | Main user interface handler |

## Security Notes

- ⚠️ **Administrator access is required** - The program will exit if not run with proper privileges
- 🔒 Firewall rules are persistent - Blocks remain active even after program closure
- 🛡️ Uses Windows native security features - No additional drivers or kernel modifications

## Limitations

- Only works on Windows systems (uses Windows-specific firewall commands)
- Cannot block system-critical processes (Windows may prevent this)
- Some applications may use multiple executables - blocking one may not fully restrict the application

## Troubleshooting

### "Please run the program as Administrator!"
- Right-click on Command Prompt/PowerShell
- Select "Run as administrator"
- Navigate to the script location and run again

### "File path for PID not found"
- The process may have terminated
- The application might be running from a temporary location
- Refresh the application list and try again

### Firewall rule not working
- Verify the rule was created successfully
- Check Windows Firewall is enabled
- Some applications may use multiple processes or services

## Uninstalling Rules

To remove all NetControl firewall rules manually:
```bash
netsh advfirewall firewall delete rule name="NetControl_*"
```