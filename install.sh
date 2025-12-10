
#!/bin/bash

# Password Updater Installation Script
# This script sets up the Password Updater environment

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "linux"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        echo "windows"
    else
        echo "unknown"
    fi
}

# Function to install Python on different systems
install_python() {
    local os_type=$(detect_os)
    
    case $os_type in
        "linux")
            if command_exists apt-get; then
                print_status "Installing Python on Ubuntu/Debian..."
                sudo apt-get update
                sudo apt-get install -y python3 python3-pip python3-venv
            elif command_exists yum; then
                print_status "Installing Python on CentOS/RHEL..."
                sudo yum install -y python3 python3-pip
            elif command_exists dnf; then
                print_status "Installing Python on Fedora..."
                sudo dnf install -y python3 python3-pip
            else
                print_error "Unsupported Linux distribution. Please install Python manually."
                exit 1
            fi
            ;;
        "macos")
            if command_exists brew; then
                print_status "Installing Python via Homebrew..."
                brew install python
            else
                print_warning "Homebrew not found. Please install Python from python.org"
                exit 1
            fi
            ;;
        *)
            print_error "Unsupported operating system: $os_type"
            print_status "Please install Python manually from https://python.org"
            exit 1
            ;;
    esac
}

# Function to check Python version
check_python_version() {
    if command_exists python3; then
        local version=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
        local major=$(echo $version | cut -d. -f1)
        local minor=$(echo $version | cut -d. -f2)
        
        if [ "$major" -ge 3 ] && [ "$minor" -ge 7 ]; then
            print_success "Python $version found"
            return 0
        else
            print_error "Python $version found, but version 3.7+ is required"
            return 1
        fi
    else
        print_error "Python 3 not found"
        return 1
    fi
}

# Function to create virtual environment
create_virtual_env() {
    local env_name="password_updater_env"
    
    if [ -d "$env_name" ]; then
        print_warning "Virtual environment already exists"
        return 0
    fi
    
    print_status "Creating virtual environment: $env_name"
    python3 -m venv "$env_name"
    
    print_success "Virtual environment created"
    print_status "To activate: source $env_name/bin/activate"
}

# Function to set up directory structure
setup_directories() {
    print_status "Setting up directory structure..."
    
    # Create directories
    mkdir -p backups
    mkdir -p logs
    
    # Set permissions
    chmod 755 .
    chmod 700 backups
    chmod 755 logs
    
    if [ -f "password_updater.py" ]; then
        chmod +x password_updater.py
    fi
    
    if [ -f "update_passwords.sh" ]; then
        chmod +x update_passwords.sh
    fi
    
    # Secure configuration files
    if [ -f "config.json" ]; then
        chmod 600 config.json
    fi
    
    for file in t*.json; do
        if [ -f "$file" ]; then
            chmod 600 "$file"
        fi
    done
    
    print_success "Directory structure set up"
}

# Function to validate installation
validate_installation() {
    print_status "Validating installation..."
    
    # Check Python modules
    python3 -c "
import json, os, sys, argparse, datetime, typing, logging
print('All required modules are available!')
" || {
        print_error "Required Python modules not available"
        exit 1
    }
    
    # Check script execution
    if [ -f "password_updater.py" ]; then
        python3 password_updater.py --help > /dev/null || {
            print_error "Script execution failed"
            exit 1
        }
        print_success "Script validation passed"
    else
        print_warning "password_updater.py not found in current directory"
    fi
}

# Function to create sample configuration
create_sample_config() {
    if [ ! -f "config.json" ]; then
        print_status "Creating sample configuration file..."
        cat > config.json << 'EOF'
{
  "database_password": "CHANGE_ME_db_password",
  "application_password": "CHANGE_ME_app_password",
  "isva_password": "CHANGE_ME_isva_password",
  "files": [
    "t1.json",
    "t3.json",
    "t5.json"
  ],
  "description": "Configuration file for password updater script",
  "last_password_change": "YYYY-MM-DD"
}
EOF
        chmod 600 config.json
        print_success "Sample configuration created: config.json"
        print_warning "Please update the passwords in config.json before use!"
    fi
}

# Function to create logs directory
setup_logging() {
    print_status "Setting up logging directory..."
    
    mkdir -p logs
    chmod 755 logs
    
    print_success "Logging directory created"
}

# Function to display post-installation instructions
show_instructions() {
    print_success "Installation completed successfully!"
    echo
    echo -e "${BLUE}=== Next Steps ===${NC}"
    echo "1. Update passwords in config.json"
    echo "2. Test the script:"
    echo "   python3 password_updater.py --config config.json --dry-run"
    echo "3. Run actual update:"
    echo "   python3 password_updater.py --config config.json"
    echo "4. Check logs:"
    echo "   tail -f password_update.log"
    echo "5. Use wrapper script:"
    echo "   ./update_passwords.sh"
    echo
    echo -e "${BLUE}=== Documentation ===${NC}"
    echo "Read README.md for detailed usage instructions"
    echo "Read SETUP.md for environment setup details"
    echo
}

# Main installation function
main() {
    echo -e "${GREEN}Password Updater Installation Script${NC}"
    echo "======================================"
    echo
    
    # Check if Python is installed
    if ! check_python_version; then
        print_status "Python 3.7+ not found. Attempting to install..."
        install_python
        
        # Check again after installation
        if ! check_python_version; then
            print_error "Failed to install Python. Please install manually."
            exit 1
        fi
    fi
    
    # Setup directories and permissions
    setup_directories
    
    # Create virtual environment (optional)
    read -p "Create virtual environment? (y/N): " create_venv
    if [[ $create_venv =~ ^[Yy]$ ]]; then
        create_virtual_env
    fi
    
    # Create sample configuration
    create_sample_config
    
    # Setup logging
    setup_logging
    
    # Validate installation
    validate_installation
    
    # Show final instructions
    show_instructions
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --help|-h)
            echo "Usage: $0 [options]"
            echo "Options:"
            echo "  --help, -h     Show this help message"
            echo "  --no-venv      Skip virtual environment creation"
            exit 0
            ;;
        --no-venv)
            SKIP_VENV=1
            shift
            ;;
        *)
            print_error "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Run main installation
main

