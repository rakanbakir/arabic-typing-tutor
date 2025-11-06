#!/usr/bin/env python3

"""
Arabic Typing Tutor - Logging Module
"""

import logging
import logging.handlers
import sys
import os
import time
import platform
from functools import wraps
from typing import Optional, Dict, Any
import threading
import psutil

class PerformanceTimer:
    """Context manager and decorator for timing operations."""

    def __init__(self, name: str, logger: Optional[logging.Logger] = None):
        self.name = name
        self.logger = logger or logging.getLogger(__name__)
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        self.start_time = time.perf_counter()
        self.logger.debug(f"Starting operation: {self.name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        duration = self.end_time - self.start_time
        if exc_type:
            self.logger.warning(f"Operation '{self.name}' failed after {duration:.4f}s")
        else:
            self.logger.debug(f"Operation '{self.name}' completed in {duration:.4f}s")

    def __call__(self, func):
        """Decorator usage."""
        @wraps(func)
        def wrapper(*args, **kwargs):
            with PerformanceTimer(f"{func.__module__}.{func.__qualname__}", self.logger):
                return func(*args, **kwargs)
        return wrapper

class PerformanceMonitor:
    """Monitor system performance metrics."""

    def __init__(self):
        self.process = psutil.Process()
        self._lock = threading.Lock()
        self.metrics = {}

    def get_memory_usage(self) -> Dict[str, float]:
        """Get current memory usage."""
        mem = self.process.memory_info()
        return {
            'rss': mem.rss / 1024 / 1024,  # MB
            'vms': mem.vms / 1024 / 1024,  # MB
            'percent': self.process.memory_percent()
        }

    def get_cpu_usage(self) -> float:
        """Get current CPU usage."""
        return self.process.cpu_percent(interval=0.1)

    def record_metric(self, name: str, value: Any):
        """Record a custom metric."""
        with self._lock:
            if name not in self.metrics:
                self.metrics[name] = []
            self.metrics[name].append((time.time(), value))
            # Keep only last 1000 entries per metric
            if len(self.metrics[name]) > 1000:
                self.metrics[name] = self.metrics[name][-1000:]

    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of recorded metrics."""
        with self._lock:
            summary = {}
            for name, values in self.metrics.items():
                if values:
                    recent_values = [v[1] for v in values[-100:]]  # Last 100 values
                    summary[name] = {
                        'count': len(values),
                        'latest': values[-1][1],
                        'avg': sum(recent_values) / len(recent_values) if recent_values else 0,
                        'min': min(recent_values) if recent_values else 0,
                        'max': max(recent_values) if recent_values else 0
                    }
            return summary

def setup_logging():
    """Set up logging for the entire application."""
    # Create logs directory if it doesn't exist
    log_dir = os.path.join(os.path.dirname(__file__), 'logs')
    os.makedirs(log_dir, exist_ok=True)

    # Configure root logger
    root_logger = logging.getLogger('arabic_typing')
    root_logger.setLevel(logging.DEBUG)

    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    root_logger.addHandler(console_handler)

    # File handler for all logs
    all_log_file = os.path.join(log_dir, 'arabic_typing.log')
    file_handler = logging.handlers.RotatingFileHandler(
        all_log_file, maxBytes=10*1024*1024, backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)

    # File handler for errors only
    error_log_file = os.path.join(log_dir, 'errors.log')
    error_handler = logging.handlers.RotatingFileHandler(
        error_log_file, maxBytes=5*1024*1024, backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(error_handler)

    # Log system information
    logger = get_logger('system')
    logger.info("Arabic Typing Tutor logging system initialized")

    # Log system info
    system_info = {
        'platform': platform.platform(),
        'python_version': platform.python_version(),
        'cpu_count': os.cpu_count(),
        'memory': psutil.virtual_memory().total / (1024**3)  # GB
    }
    logger.info(f"System info: {system_info}")

    return root_logger

class ArabicTypingTutorLogger:
    """Centralized logging system for the Arabic Typing Tutor."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized'):
            return

        self._initialized = True
        self.performance_monitor = PerformanceMonitor()
        self.setup_logging()

    def setup_logging(self):
        """Set up comprehensive logging configuration."""
        # Create logs directory
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        os.makedirs(log_dir, exist_ok=True)

        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # Clear existing handlers
        root_logger.handlers.clear()

        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )

        # File handler for all logs
        all_log_file = os.path.join(log_dir, 'arabic_typing.log')
        file_handler = logging.handlers.RotatingFileHandler(
            all_log_file, maxBytes=10*1024*1024, backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)

        # File handler for errors only
        error_log_file = os.path.join(log_dir, 'errors.log')
        error_handler = logging.handlers.RotatingFileHandler(
            error_log_file, maxBytes=5*1024*1024, backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)

        # Console handler for INFO and above
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)

        # Performance handler
        perf_log_file = os.path.join(log_dir, 'performance.log')
        perf_handler = logging.handlers.RotatingFileHandler(
            perf_log_file, maxBytes=5*1024*1024, backupCount=3
        )
        perf_handler.setLevel(logging.DEBUG)
        perf_handler.setFormatter(detailed_formatter)
        perf_handler.addFilter(lambda record: hasattr(record, 'performance') and record.performance)

        # Add handlers to root logger
        root_logger.addHandler(file_handler)
        root_logger.addHandler(error_handler)
        root_logger.addHandler(console_handler)
        root_logger.addHandler(perf_handler)

        # Create specific loggers
        self.app_logger = logging.getLogger('arabic_typing.app')
        self.gui_logger = logging.getLogger('arabic_typing.gui')
        self.audio_logger = logging.getLogger('arabic_typing.audio')
        self.db_logger = logging.getLogger('arabic_typing.database')
        self.perf_logger = logging.getLogger('arabic_typing.performance')

        # Log startup
        self.app_logger.info("Arabic Typing Tutor logging system initialized")
        self.log_system_info()

    def log_system_info(self):
        """Log system information at startup."""
        try:
            import platform
            system_info = {
                'platform': platform.platform(),
                'python_version': platform.python_version(),
                'cpu_count': os.cpu_count(),
                'memory': psutil.virtual_memory().total / 1024 / 1024 / 1024  # GB
            }
            self.app_logger.info(f"System info: {system_info}")
        except Exception as e:
            self.app_logger.warning(f"Could not log system info: {e}")

    def log_performance_metric(self, name: str, value: Any, level: int = logging.DEBUG):
        """Log a performance metric."""
        self.performance_monitor.record_metric(name, value)
        extra = {'performance': True}
        self.perf_logger.log(level, f"Performance metric - {name}: {value}", extra=extra)

    def log_user_action(self, action: str, details: Optional[Dict[str, Any]] = None):
        """Log user actions for analytics."""
        message = f"User action: {action}"
        if details:
            message += f" - Details: {details}"
        self.gui_logger.info(message)

    def log_error_with_context(self, error: Exception, context: Optional[Dict[str, Any]] = None):
        """Log errors with additional context."""
        error_msg = f"Error: {error}"
        if context:
            error_msg += f" - Context: {context}"
        self.app_logger.error(error_msg, exc_info=True)

    def create_timer(self, operation_name: str) -> PerformanceTimer:
        """Create a performance timer for an operation."""
        return PerformanceTimer(operation_name, self.perf_logger)

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance monitoring summary."""
        return {
            'memory': self.performance_monitor.get_memory_usage(),
            'cpu': self.performance_monitor.get_cpu_usage(),
            'metrics': self.performance_monitor.get_metrics_summary()
        }

# Global logger instance
logger = ArabicTypingTutorLogger()

# Convenience functions
def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(f"arabic_typing.{name}")

def performance_timer(operation_name: str):
    """Context manager for timing operations."""
    return PerformanceTimer(operation_name)

def log_performance(func):
    """Decorator to log function performance."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        with PerformanceTimer(f"{func.__module__}.{func.__qualname__}"):
            return func(*args, **kwargs)
    return wrapper