#!/usr/bin/env python3
"""
MD to PowerPoint Generator
Main entry point for the application
"""

import sys
import os
import argparse
import logging
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Environment variables from .env file will not be loaded.")

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    import customtkinter as ctk
    from interface.main_window import MainWindow
except ImportError as e:
    print(f"Error importing required libraries: {e}")
    print("Please install dependencies with: pip install -r requirements.txt")
    sys.exit(1)

def setup_logging(debug_mode=False, verbose=False):
    """Setup logging configuration"""
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / "presentation_generator.log"
    
    level = logging.DEBUG if debug_mode else logging.INFO
    if verbose:
        level = logging.DEBUG
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout) if debug_mode else logging.NullHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="MD to PowerPoint Generator - Convert Markdown to professional PowerPoint presentations"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Run in debug mode with detailed logging"
    )
    parser.add_argument(
        "--verbose", 
        action="store_true", 
        help="Enable verbose output"
    )
    parser.add_argument(
        "--config", 
        type=str, 
        help="Path to custom config file"
    )
    
    return parser.parse_args()

def main():
    """Main application entry point"""
    args = parse_arguments()
    logger = setup_logging(args.debug, args.verbose)
    
    logger.info("Starting MD to PowerPoint Generator")
    logger.info(f"Debug mode: {args.debug}")
    logger.info(f"Verbose mode: {args.verbose}")
    
    try:
        # Set CustomTkinter appearance
        ctk.set_appearance_mode("system")  # "system", "dark", "light"
        ctk.set_default_color_theme("blue")  # "blue", "green", "dark-blue"
        
        # Create and run main window
        app = MainWindow(debug_mode=args.debug, config_path=args.config)
        logger.info("Application window created successfully")
        
        # Start the application
        app.mainloop()
        
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        if args.debug:
            raise
        else:
            print(f"Application error: {e}")
            print("Run with --debug flag for more information")
        sys.exit(1)
    
    logger.info("Application closed successfully")

if __name__ == "__main__":
    main()