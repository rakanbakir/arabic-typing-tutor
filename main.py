#!/usr/bin/env python3

"""
Arabic Typing Tutor - Main Application Entry Point
"""

import sys
from gui import ArabicTypingTutorGUI
from logging_system import setup_logging, logger

def main():
    """Main entry point for the Arabic Typing Tutor application."""
    try:
        # Initialize logging
        setup_logging()
        main_logger = logger

        main_logger.app_logger.info("Starting Arabic Typing Tutor application")

        # Log performance at startup
        perf_summary = main_logger.get_performance_summary()
        main_logger.app_logger.info(f"Startup performance - Memory: {perf_summary['memory']}, CPU: {perf_summary['cpu']}%")

        app = ArabicTypingTutorGUI()
        main_logger.app_logger.info("GUI initialized successfully")

        app.run()

    except KeyboardInterrupt:
        main_logger.app_logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        main_logger.app_logger.error(f"Fatal error starting application: {e}", exc_info=True)
        sys.exit(1)
    finally:
        main_logger.app_logger.info("Application shutdown complete")

if __name__ == "__main__":
    main()