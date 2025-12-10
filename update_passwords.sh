#!/bin/bash

# Password Update Script
# Simple wrapper script for password updates

# Set the working directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Log file for execution
LOG_FILE="$SCRIPT_DIR/update_execution.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

log_message "Starting password update process"

# Option 1: Use configuration file
python3 password_updater.py --config config.json

# Option 2: Use command line arguments (uncomment to use)
# python3 password_updater.py \
#   --db-pwd "new_db_password_$(date +%Y%m%d)" \
#   --app-pwd "new_app_password_$(date +%Y%m%d)" \
#   --isva-pwd "new_isva_password_$(date +%Y%m%d)"

# Check exit status
if [ $? -eq 0 ]; then
    log_message "Password update completed successfully"
else
    log_message "Password update failed"
    exit 1
fi

log_message "Password update process finished"
