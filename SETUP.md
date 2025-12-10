
# Python Environment Setup Guide

This document provides step-by-step instructions for setting up the Python environment to run the Password Updater script across different operating systems.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Python Installation](#python-installation)
3. [Virtual Environment Setup](#virtual-environment-setup)
4. [Dependencies Installation](#dependencies-installation)
5. [Environment Verification](#environment-verification)
6. [Deployment Options](#deployment-options)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- **Operating System**: Linux, macOS, or Windows
- **Python Version**: 3.7 or higher (recommended: 3.9+)
- **Disk Space**: At least 100MB for Python and dependencies
- **Memory**: Minimum 512MB RAM
- **Permissions**: Read/write access to configuration files

### Required Packages
The script uses only Python standard library modules:
- `json` - JSON file handling
- `os` - Operating system interface
- `sys` - System-specific parameters
- `argparse` - Command-line argument parsing
- `datetime` - Date and time handling
- `typing` - Type hints support
- `logging` - Logging functionality

## Python Installation

### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv

# Verify installation
python3 --version
pip3 --version
```

### Linux (CentOS/RHEL/Fedora)

```bash
# For CentOS/RHEL 7/8
sudo yum install python3 python3-pip

# For Fedora/RHEL 9+
sudo dnf install python3 python3-pip

# Verify installation
python3 --version
pip3 --version
```

### macOS

#### Option 1: Using Homebrew (Recommended)
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python
brew install python

# Verify installation
python3 --version
pip3 --version
```

#### Option 2: Using Official Python Installer
1. Download Python from [python.org](https://www.python.org/downloads/macos/)
2. Run the installer package
3. Verify installation in Terminal

### Windows

#### Option 1: Using Microsoft Store (Recommended)
1. Open Microsoft Store
2. Search for "Python 3.11" or latest version
3. Click "Install"
4. Verify in Command Prompt: `python --version`

#### Option 2: Using Official Python Installer
1. Download Python from [python.org](https://www.python.org/downloads/windows/)
2. Run the installer
3. **Important**: Check "Add Python to PATH" during installation
4. Verify in Command Prompt: `python --version`

## Virtual Environment Setup

### Why Use Virtual Environments?
- Isolate project dependencies
- Avoid conflicts between different projects
- Easy to replicate environments
- Clean uninstallation

### Creating Virtual Environment

#### Linux/macOS
```bash
# Navigate to project directory
cd /path/to/password-updater

# Create virtual environment
python3 -m venv password_updater_env

# Activate virtual environment
source password_updater_env/bin/activate

# Verify activation (should show virtual env name in prompt)
which python
```

#### Windows
```cmd
# Navigate to project directory
cd C:\path\to\password-updater

# Create virtual environment
python -m venv password_updater_env

# Activate virtual environment
password_updater_env\Scripts\activate

# Verify activation
where python
```

### Deactivating Virtual Environment
```bash
# On all platforms
deactivate
```

## Dependencies Installation

Since the Password Updater script uses only Python standard library modules, no additional packages need to be installed. However, here's how to set up a requirements file for future dependencies:

### Create requirements.txt
```bash
# Create empty requirements file (for future use)
touch requirements.txt

# Or create with potential future dependencies
cat > requirements.txt << EOF
# Future dependencies can be added here
# Example:
# requests>=2.25.0
# pyyaml>=5.4.0
EOF
```

### Install from requirements.txt (when needed)
```bash
# Install dependencies (currently none)
pip install -r requirements.txt

# Upgrade pip if needed
pip install --upgrade pip
```

## Environment Verification

### Test Python Installation
```bash
# Check Python version
python3 --version

# Check pip version
pip3 --version

# Test Python interpreter
python3 -c "print('Python is working correctly!')"
```

### Test Script Dependencies
```bash
# Test all required modules
python3 -c "
import json, os, sys, argparse, datetime, typing, logging
print('All required modules are available!')
print(f'Python version: {sys.version}')
print(f'Platform: {sys.platform}')
"
```

### Verify Script Execution
```bash
# Test script help
python3 password_updater.py --help

# Test dry-run mode
python3 password_updater.py --dry-run --db-pwd "test" --app-pwd "test" --isva-pwd "test"
```

## Deployment Options

### Option 1: Direct Installation
```bash
# Copy files to target directory
sudo mkdir -p /opt/password-updater
sudo cp *.py *.json *.sh /opt/password-updater/
sudo chmod +x /opt/password-updater/update_passwords.sh

# Create symlink for easy access
sudo ln -s /opt/password-updater/password_updater.py /usr/local/bin/password-updater
```

### Option 2: User Directory Installation
```bash
# Create user directory
mkdir -p ~/password-updater
cp *.py *.json *.sh ~/password-updater/
chmod +x ~/password-updater/update_passwords.sh

# Add to PATH (add to ~/.bashrc or ~/.zshrc)
echo 'export PATH="$HOME/password-updater:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Option 3: Docker Container
```dockerfile
# Create Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . /app/

# Create non-root user
RUN useradd -m -u 1000 updater && \
    chown -R updater:updater /app

USER updater

# Set up cron job
RUN echo "0 2 * * * /app/update_passwords.sh" | crontab -

CMD ["python3", "password_updater.py", "--help"]
```

```bash
# Build and run Docker container
docker build -t password-updater .
docker run -v /path/to/configs:/app/configs password-updater
```

## Script Execution

### Manual Execution
```bash
# Direct script execution
python3 password_updater.py --config config.json

# Using wrapper script
./update_passwords.sh

# With specific parameters
python3 password_updater.py --db-pwd "new_pass" --app-pwd "new_pass" --isva-pwd "new_pass"
```

## Environment Variables Setup

### Linux/macOS
```bash
# Create environment file
cat > ~/.password_updater_env << EOF
export PASSWORD_UPDATER_HOME="/path/to/password-updater"
export PASSWORD_UPDATER_CONFIG="$PASSWORD_UPDATER_HOME/config.json"
export PASSWORD_UPDATER_LOG_LEVEL="INFO"
EOF

# Source in shell profile
echo "source ~/.password_updater_env" >> ~/.bashrc
source ~/.bashrc
```

### Windows
```cmd
# Set environment variables
setx PASSWORD_UPDATER_HOME "C:\path\to\password-updater"
setx PASSWORD_UPDATER_CONFIG "C:\path\to\password-updater\config.json"
setx PASSWORD_UPDATER_LOG_LEVEL "INFO"
```

## Security Considerations

### File Permissions
```bash
# Set secure permissions for configuration files
chmod 600 config.json t*.json  # Read/write for owner only
chmod 700 backups/             # Full access for owner only
chmod 755 password_updater.py  # Executable for all, writable by owner
```

### Secure Password Storage
```bash
# Option 1: Use environment variables for passwords
export DB_PASSWORD="your_secure_db_password"
export APP_PASSWORD="your_secure_app_password"
export ISVA_PASSWORD="your_secure_isva_password"

# Option 2: Use encrypted configuration files
# Install additional tools if needed
pip install cryptography
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Python Not Found
```bash
# Error: python: command not found
# Solution: Use python3 instead or create alias
alias python=python3
```

#### 2. Permission Denied
```bash
# Error: Permission denied
# Solution: Check file permissions
ls -la password_updater.py
chmod +x password_updater.py
```

#### 3. Module Import Errors
```bash
# Error: ModuleNotFoundError
# Solution: Verify Python installation
python3 -c "import sys; print(sys.path)"
```

#### 4. Script Execution Issues
```bash
# Check script permissions
ls -la password_updater.py update_passwords.sh

# Make scripts executable
chmod +x password_updater.py update_passwords.sh

# Test script execution
python3 password_updater.py --help
```

#### 5. JSON Parsing Errors
```bash
# Validate JSON files
python3 -m json.tool config.json
python3 -m json.tool t1.json
```

### Debug Mode
```bash
# Run with debug logging
python3 password_updater.py --config config.json --dry-run

# Check log files
tail -f password_update.log
tail -f update_execution.log
```

### System Information
```bash
# Gather system information for troubleshooting
echo "=== System Information ==="
uname -a
python3 --version
pip3 --version
which python3
echo "=== Environment Variables ==="
env | grep -i python
echo "=== Disk Space ==="
df -h
echo "=== Memory Usage ==="
free -h
```

## Performance Optimization

### For Large Deployments
```bash
# Use parallel processing for multiple files
# Modify script to use multiprocessing module

# Monitor resource usage
htop
iostat -x 1

# Optimize JSON parsing for large files
# Consider using ijson for streaming JSON parsing
pip install ijson
```

### Log Management
```bash
# Monitor logs
tail -f password_update.log
tail -f update_execution.log

# Clean old log entries (keep last 1000 lines)
tail -n 1000 password_update.log > password_update.log.tmp && mv password_update.log.tmp password_update.log
```

## Backup and Recovery

### Automated Backup Strategy
```bash
# Create backup script
cat > backup_configs.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backup/password-updater/$(date +%Y%m%d)"
mkdir -p "$BACKUP_DIR"
cp *.json "$BACKUP_DIR/"
tar -czf "$BACKUP_DIR.tar.gz" "$BACKUP_DIR"
rm -rf "$BACKUP_DIR"
EOF

chmod +x backup_configs.sh
```

This setup guide ensures a robust and secure Python environment for running the Password Updater script across different platforms and deployment scenarios.

