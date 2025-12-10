#!/usr/bin/env python3
"""
Password Updater Script for JSON Configuration Files

This script updates database password, application password, and ISVA password
in multiple JSON configuration files across different environments.

Usage:
    python password_updater.py
    python password_updater.py --config config.json
    python password_updater.py --db-pwd "new_db_pass" --app-pwd "new_app_pass" --isva-pwd "new_isva_pass"
"""

import json
import os
import sys
import argparse
from datetime import datetime
from typing import Dict, List, Optional
import logging
import base64
import zipfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('password_update.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class PasswordUpdater:
    """Class to handle password updates in JSON configuration files."""
    
    def __init__(self, config_files: List[str] = None):
        """
        Initialize the PasswordUpdater.
        
        Args:
            config_files: List of JSON files to update. If None, defaults to t1.json, t3.json, t5.json
        """
        self.config_files = config_files or ['t1.json', 't3.json', 't5.json']
        self.backup_dir = 'backups'
        
    def create_backup_dir(self):
        """Create backup directory if it doesn't exist."""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            logger.info(f"Created backup directory: {self.backup_dir}")
    
    def backup_file(self, file_path: str) -> str:
        """
        Create a backup of the original file.
        
        Args:
            file_path: Path to the file to backup
            
        Returns:
            Path to the backup file
        """
        self.create_backup_dir()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.basename(file_path)
        backup_path = os.path.join(self.backup_dir, f"{filename}.backup_{timestamp}")
        
        try:
            with open(file_path, 'r') as src, open(backup_path, 'w') as dst:
                dst.write(src.read())
            logger.info(f"Backup created: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Failed to create backup for {file_path}: {e}")
            raise
    
    def load_json_file(self, file_path: str) -> Dict:
        """
        Load JSON configuration from file.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            Dictionary containing the JSON data
        """
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {file_path}: {e}")
            raise
    
    def save_json_file(self, file_path: str, data: Dict):
        """
        Save JSON configuration to file.
        
        Args:
            file_path: Path to the JSON file
            data: Dictionary containing the JSON data
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Successfully updated: {file_path}")
        except Exception as e:
            logger.error(f"Failed to save {file_path}: {e}")
            raise
    
    def update_passwords_in_config(self, config: Dict, db_pwd: str = None, 
                                 app_pwd: str = None, isva_pwd: str = None) -> bool:
        """
        Update passwords in the configuration dictionary.
        
        Args:
            config: Configuration dictionary
            db_pwd: New database password
            app_pwd: New application password
            isva_pwd: New ISVA password
            
        Returns:
            True if any password was updated, False otherwise
        """
        updated = False
        
        # Update database password
        if db_pwd and 'database' in config and 'dbpwd' in config['database']:
            old_pwd = config['database']['dbpwd']
            config['database']['dbpwd'] = db_pwd
            logger.info(f"Updated database password (was: {old_pwd[:3]}***)")
            updated = True
        
        # Update application password
        if app_pwd and 'application' in config and 'applicationPassword' in config['application']:
            old_pwd = config['application']['applicationPassword']
            config['application']['applicationPassword'] = app_pwd
            logger.info(f"Updated application password (was: {old_pwd[:3]}***)")
            updated = True
        
        # Update ISVA password
        if isva_pwd and 'isva' in config and 'IsvaPassword' in config['isva']:
            old_pwd = config['isva']['IsvaPassword']
            config['isva']['IsvaPassword'] = isva_pwd
            logger.info(f"Updated ISVA password (was: {old_pwd[:3]}***)")
            updated = True
        
        # Update lastUpdated timestamp
        if updated:
            config['lastUpdated'] = datetime.now().isoformat() + 'Z'
        
        return updated
    
    def update_file(self, file_path: str, db_pwd: str = None, 
                   app_pwd: str = None, isva_pwd: str = None) -> bool:
        """
        Update passwords in a single JSON file.
        
        Args:
            file_path: Path to the JSON file
            db_pwd: New database password
            app_pwd: New application password
            isva_pwd: New ISVA password
            
        Returns:
            True if file was updated, False otherwise
        """
        if not os.path.exists(file_path):
            logger.warning(f"File does not exist: {file_path}")
            return False
        
        try:
            # Create backup
            self.backup_file(file_path)
            
            # Load configuration
            config = self.load_json_file(file_path)
            
            # Update passwords
            updated = self.update_passwords_in_config(config, db_pwd, app_pwd, isva_pwd)
            
            if updated:
                # Save updated configuration
                self.save_json_file(file_path, config)
                return True
            else:
                logger.info(f"No passwords to update in {file_path}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update {file_path}: {e}")
            return False
    
    def update_all_files(self, db_pwd: str = None, app_pwd: str = None, 
                        isva_pwd: str = None) -> Dict[str, bool]:
        """
        Update passwords in all configured JSON files.
        
        Args:
            db_pwd: New database password
            app_pwd: New application password
            isva_pwd: New ISVA password
            
        Returns:
            Dictionary mapping file paths to update success status
        """
        results = {}
        
        logger.info("Starting password update process...")
        logger.info(f"Files to update: {', '.join(self.config_files)}")
        
        for file_path in self.config_files:
            logger.info(f"Processing {file_path}...")
            results[file_path] = self.update_file(file_path, db_pwd, app_pwd, isva_pwd)
        
        # Summary
        successful = sum(1 for success in results.values() if success)
        total = len(results)
        logger.info(f"Update complete: {successful}/{total} files updated successfully")
        
        return results
    
    def encode_json_to_base64(self, json_file_path: str) -> str:
        """
        Convert JSON file content to base64 encoded string.
        
        Args:
            json_file_path: Path to the JSON file
            
        Returns:
            Base64 encoded string of the JSON content
        """
        try:
            with open(json_file_path, 'r', encoding='utf-8') as f:
                json_content = f.read()
            
            # Convert to bytes and then to base64
            json_bytes = json_content.encode('utf-8')
            base64_encoded = base64.b64encode(json_bytes).decode('utf-8')
            
            logger.info(f"Successfully encoded {json_file_path} to base64")
            return base64_encoded
            
        except Exception as e:
            logger.error(f"Failed to encode {json_file_path} to base64: {e}")
            raise
    
    def save_base64_to_txt(self, json_file_path: str, output_dir: str = None) -> str:
        """
        Convert JSON file to base64 and save as .txt file.
        
        Args:
            json_file_path: Path to the JSON file
            output_dir: Directory to save the .txt file (default: current directory)
            
        Returns:
            Path to the created .txt file
        """
        try:
            # Generate output file path
            base_name = os.path.splitext(os.path.basename(json_file_path))[0]
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                txt_file_path = os.path.join(output_dir, f"{base_name}.txt")
            else:
                txt_file_path = f"{base_name}.txt"
            
            # Encode JSON to base64
            base64_content = self.encode_json_to_base64(json_file_path)
            
            # Save to .txt file
            with open(txt_file_path, 'w', encoding='utf-8') as f:
                f.write(base64_content)
            
            logger.info(f"Saved base64 encoded content to {txt_file_path}")
            return txt_file_path
            
        except Exception as e:
            logger.error(f"Failed to save base64 content for {json_file_path}: {e}")
            raise
    
    def convert_all_to_base64_txt(self, output_dir: str = None) -> List[str]:
        """
        Convert all JSON files to base64 encoded .txt files.
        
        Args:
            output_dir: Directory to save the .txt files (default: current directory)
            
        Returns:
            List of paths to created .txt files
        """
        txt_files = []
        
        logger.info("Converting JSON files to base64 encoded .txt files...")
        
        for json_file in self.config_files:
            if os.path.exists(json_file):
                try:
                    txt_file = self.save_base64_to_txt(json_file, output_dir)
                    txt_files.append(txt_file)
                except Exception as e:
                    logger.error(f"Failed to convert {json_file}: {e}")
            else:
                logger.warning(f"JSON file does not exist: {json_file}")
        
        logger.info(f"Successfully converted {len(txt_files)} files to base64 .txt format")
        return txt_files
    
    def zip_txt_files(self, txt_files: List[str], zip_filename: str = None) -> str:
        """
        Create a zip file containing all the .txt files.
        
        Args:
            txt_files: List of .txt file paths to zip
            zip_filename: Name of the zip file (default: encoded_configs_YYYYMMDD_HHMMSS.zip)
            
        Returns:
            Path to the created zip file
        """
        if not txt_files:
            raise ValueError("No .txt files provided for zipping")
        
        # Generate zip filename if not provided
        if not zip_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_filename = f"encoded_configs_{timestamp}.zip"
        
        try:
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for txt_file in txt_files:
                    if os.path.exists(txt_file):
                        # Add file to zip with just the filename (no path)
                        arcname = os.path.basename(txt_file)
                        zipf.write(txt_file, arcname)
                        logger.info(f"Added {txt_file} to zip as {arcname}")
                    else:
                        logger.warning(f"File not found for zipping: {txt_file}")
            
            logger.info(f"Successfully created zip file: {zip_filename}")
            return zip_filename
            
        except Exception as e:
            logger.error(f"Failed to create zip file: {e}")
            raise
    
    def process_and_encode_all(self, db_pwd: str = None, app_pwd: str = None, 
                              isva_pwd: str = None, output_dir: str = None, 
                              zip_filename: str = None, cleanup_txt: bool = True) -> str:
        """
        Complete workflow: update passwords, convert to base64, and zip files.
        
        Args:
            db_pwd: New database password
            app_pwd: New application password
            isva_pwd: New ISVA password
            output_dir: Directory for .txt files (default: current directory)
            zip_filename: Name of zip file (default: auto-generated)
            cleanup_txt: Whether to delete .txt files after zipping (default: True)
            
        Returns:
            Path to the created zip file
        """
        try:
            # Step 1: Update passwords in JSON files
            logger.info("=== Step 1: Updating passwords in JSON files ===")
            update_results = self.update_all_files(db_pwd, app_pwd, isva_pwd)
            
            # Check if any updates were successful
            successful_updates = [f for f, success in update_results.items() if success]
            if not successful_updates:
                logger.warning("No files were updated successfully")
            
            # Step 2: Convert JSON files to base64 .txt files
            logger.info("=== Step 2: Converting JSON files to base64 .txt files ===")
            txt_files = self.convert_all_to_base64_txt(output_dir)
            
            if not txt_files:
                raise Exception("No .txt files were created")
            
            # Step 3: Create zip file
            logger.info("=== Step 3: Creating zip file ===")
            zip_path = self.zip_txt_files(txt_files, zip_filename)
            
            # Step 4: Cleanup .txt files if requested
            if cleanup_txt:
                logger.info("=== Step 4: Cleaning up .txt files ===")
                for txt_file in txt_files:
                    try:
                        os.remove(txt_file)
                        logger.info(f"Removed temporary file: {txt_file}")
                    except Exception as e:
                        logger.warning(f"Failed to remove {txt_file}: {e}")
            
            logger.info(f"=== Process completed successfully! Zip file: {zip_path} ===")
            return zip_path
            
        except Exception as e:
            logger.error(f"Process failed: {e}")
            raise


def load_config_from_file(config_file: str) -> Dict:
    """Load configuration from a JSON file."""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load config file {config_file}: {e}")
        sys.exit(1)


def main():
    """Main function to handle command line arguments and execute password updates."""
    parser = argparse.ArgumentParser(description='Update passwords in JSON configuration files')
    
    parser.add_argument('--config', '-c', 
                       help='Configuration file containing passwords and file list')
    parser.add_argument('--db-pwd', 
                       help='New database password')
    parser.add_argument('--app-pwd', 
                       help='New application password')
    parser.add_argument('--isva-pwd', 
                       help='New ISVA password')
    parser.add_argument('--files', nargs='+', 
                       help='List of JSON files to update (default: t1.json t3.json t5.json)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be updated without making changes')
    parser.add_argument('--encode-and-zip', action='store_true',
                       help='After updating passwords, convert JSON files to base64 .txt files and zip them')
    parser.add_argument('--output-dir', 
                       help='Directory to save .txt files (default: current directory)')
    parser.add_argument('--zip-filename', 
                       help='Name of the zip file (default: auto-generated with timestamp)')
    parser.add_argument('--keep-txt', action='store_true',
                       help='Keep .txt files after zipping (default: delete them)')
    parser.add_argument('--encode-only', action='store_true',
                       help='Only convert existing JSON files to base64 and zip (skip password update)')
    
    args = parser.parse_args()
    
    # Load configuration from file if provided
    if args.config:
        config = load_config_from_file(args.config)
        db_pwd = config.get('database_password')
        app_pwd = config.get('application_password')
        isva_pwd = config.get('isva_password')
        files = config.get('files', ['t1.json', 't3.json', 't5.json'])
        
        # Load encoding options from config file if not specified via command line
        encoding_opts = config.get('encoding_options', {})
        if not args.encode_and_zip and encoding_opts.get('encode_and_zip', False):
            args.encode_and_zip = True
        if not args.output_dir and encoding_opts.get('output_dir'):
            args.output_dir = encoding_opts.get('output_dir')
        if not args.zip_filename and encoding_opts.get('zip_filename'):
            args.zip_filename = encoding_opts.get('zip_filename')
        if not args.keep_txt and encoding_opts.get('keep_txt_files', False):
            args.keep_txt = True
        if not args.encode_only and encoding_opts.get('encode_only', False):
            args.encode_only = True
    else:
        db_pwd = args.db_pwd
        app_pwd = args.app_pwd
        isva_pwd = args.isva_pwd
        files = args.files or ['t1.json', 't3.json', 't5.json']
    
    # Create updater instance
    updater = PasswordUpdater(files)
    
    # Handle encode-only mode
    if args.encode_only:
        logger.info("ENCODE-ONLY MODE - Converting existing JSON files to base64 and zipping")
        try:
            zip_path = updater.process_and_encode_all(
                output_dir=args.output_dir,
                zip_filename=args.zip_filename,
                cleanup_txt=not args.keep_txt
            )
            logger.info(f"Encoding completed successfully! Zip file: {zip_path}")
        except Exception as e:
            logger.error(f"Encoding process failed: {e}")
            sys.exit(1)
        return
    
    # Validate that at least one password is provided for update operations
    if not any([db_pwd, app_pwd, isva_pwd]):
        logger.error("At least one password must be provided")
        parser.print_help()
        sys.exit(1)
    
    if args.dry_run:
        logger.info("DRY RUN MODE - No files will be modified")
        for file_path in files:
            if os.path.exists(file_path):
                config = updater.load_json_file(file_path)
                logger.info(f"Would update {file_path}:")
                if db_pwd and 'database' in config and 'dbpwd' in config['database']:
                    logger.info(f"  - Database password: {config['database']['dbpwd'][:3]}*** -> {db_pwd[:3]}***")
                if app_pwd and 'application' in config and 'applicationPassword' in config['application']:
                    logger.info(f"  - Application password: {config['application']['applicationPassword'][:3]}*** -> {app_pwd[:3]}***")
                if isva_pwd and 'isva' in config and 'IsvaPassword' in config['isva']:
                    logger.info(f"  - ISVA password: {config['isva']['IsvaPassword'][:3]}*** -> {isva_pwd[:3]}***")
            else:
                logger.warning(f"File does not exist: {file_path}")
        
        if args.encode_and_zip:
            logger.info("Would also convert to base64 .txt files and zip them after password update")
    
    elif args.encode_and_zip:
        # Perform updates, encoding, and zipping in one go
        try:
            zip_path = updater.process_and_encode_all(
                db_pwd=db_pwd,
                app_pwd=app_pwd,
                isva_pwd=isva_pwd,
                output_dir=args.output_dir,
                zip_filename=args.zip_filename,
                cleanup_txt=not args.keep_txt
            )
            logger.info(f"Complete process finished successfully! Zip file: {zip_path}")
        except Exception as e:
            logger.error(f"Process failed: {e}")
            sys.exit(1)
    
    else:
        # Perform only password updates
        results = updater.update_all_files(db_pwd, app_pwd, isva_pwd)
        
        # Exit with error code if any updates failed
        if not all(results.values()):
            sys.exit(1)


if __name__ == '__main__':
    main()
