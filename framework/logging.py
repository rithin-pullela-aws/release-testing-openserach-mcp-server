"""Logging utilities for test framework."""

import os
from datetime import datetime
from typing import Dict

# Global log file handle
current_log_file = None
LOG_DIR = "test_logs"
# Global flag to control console output
print_to_console = True


def ensure_log_dir():
    """Ensure log directory exists."""
    os.makedirs(LOG_DIR, exist_ok=True)


def open_log_file(test_name: str) -> str:
    """Open a log file for the current test.
    
    Creates a subfolder for each test name to organize logs.
    
    Args:
        test_name: Name of the test (used in subfolder and filename)
    
    Returns:
        Path to the log file
    """
    global current_log_file
    ensure_log_dir()
    
    # Create subfolder for this test
    test_log_dir = os.path.join(LOG_DIR, test_name)
    os.makedirs(test_log_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = os.path.join(test_log_dir, f"{test_name}_{timestamp}.log")
    current_log_file = open(log_filename, "w")
    log_print(f"Log file: {log_filename}")
    return log_filename


def close_log_file():
    """Close the current log file."""
    global current_log_file
    if current_log_file:
        current_log_file.close()
        current_log_file = None


def set_console_output(enabled: bool):
    """Enable or disable console output.
    
    Args:
        enabled: If True, print to console. If False, only log to file.
    """
    global print_to_console
    print_to_console = enabled


def log_print(message: str, flush_immediately: bool = True):
    """Print to console (if enabled) and write to log file.
    
    Args:
        message: Message to print and log
        flush_immediately: Whether to flush immediately (default True for real-time logging)
    """
    if print_to_console:
        print(message)
    if current_log_file:
        try:
            current_log_file.write(message + "\n")
            if flush_immediately:
                current_log_file.flush()
        except (IOError, OSError) as e:
            # If file write fails and console output is enabled, print warning
            if print_to_console:
                print(f"Warning: Failed to write to log file: {e}")


def print_test_summary(results: Dict, test_name: str = "Test"):
    """Print a summary of test results.
    
    Args:
        results: Dict of {tool_name: {"status": "...", "content": "..."}}
        test_name: Name of the test
    """
    log_print("\n" + "=" * 60)
    log_print(f"{test_name} SUMMARY")
    log_print("=" * 60)
    
    success_count = sum(1 for r in results.values() if r.get("status") == "success")
    error_count = sum(1 for r in results.values() if r.get("status") == "error")
    exception_count = sum(1 for r in results.values() if r.get("status") == "exception")
    
    log_print(f"Total tools tested: {len(results)}")
    log_print(f"✓ Successful: {success_count}")
    log_print(f"✗ Errors: {error_count}")
    log_print(f"✗ Exceptions: {exception_count}")
    
    # Print failed tools
    if error_count > 0 or exception_count > 0:
        log_print("\nFailed tools:")
        for tool_name, result in results.items():
            if result.get("status") in ["error", "exception"]:
                status = result.get("status", "unknown")
                content = result.get("content", result.get("error", "No details"))
                log_print(f"  ✗ {tool_name} ({status})")
                if content:
                    # Truncate long content
                    if len(content) > 200:
                        content = content[:200] + "..."
                    log_print(f"    {content}")
    
    log_print("=" * 60)
    
    return success_count, error_count, exception_count

