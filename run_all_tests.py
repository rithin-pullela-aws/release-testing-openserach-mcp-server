"""Run all tests sequentially."""

import sys
import os
import asyncio
import subprocess
from pathlib import Path

# Get tests directory
tests_dir = Path(__file__).parent / "tests"

# List of test files to run (in order)
TEST_FILES = [
    "basic_with_ssl.py",
    "basic_no_ssl.py",
    "aws_credentials.py",
    "aws_profile_cli.py",
    "aws_profile_env.py",
    "iam_role.py",
    "header_single.py",
    "multi_no_header.py",
    "multi_with_header.py",
]


def run_test(test_file: str) -> bool:
    """Run a single test file.
    
    Args:
        test_file: Name of the test file to run
        
    Returns:
        True if successful, False otherwise
    """
    test_path = tests_dir / test_file
    if not test_path.exists():
        print(f"⚠️  Test file not found: {test_file}")
        return False
    
    print(f"\n{'='*80}")
    print(f"Running: {test_file}")
    print(f"{'='*80}")
    
    try:
        # Run the test
        result = subprocess.run(
            [sys.executable, str(test_path)],
            cwd=Path(__file__).parent,
            capture_output=False,
            text=True
        )
        
        if result.returncode == 0:
            print(f"✓ {test_file} completed successfully")
            return True
        else:
            print(f"✗ {test_file} failed with exit code {result.returncode}")
            return False
    except Exception as e:
        print(f"✗ {test_file} raised exception: {e}")
        return False


def main():
    """Run all tests."""
    print("="*80)
    print("Running All Tests")
    print("="*80)
    
    results = {}
    total = len(TEST_FILES)
    
    for i, test_file in enumerate(TEST_FILES, 1):
        print(f"\n[{i}/{total}] Processing {test_file}...")
        success = run_test(test_file)
        results[test_file] = success
    
    # Print summary
    print(f"\n{'='*80}")
    print("SUMMARY")
    print(f"{'='*80}")
    
    successful = sum(1 for v in results.values() if v)
    failed = total - successful
    
    print(f"Total tests: {total}")
    print(f"✓ Successful: {successful}")
    print(f"✗ Failed: {failed}")
    
    if failed > 0:
        print("\nFailed tests:")
        for test_file, success in results.items():
            if not success:
                print(f"  ✗ {test_file}")
    
    print(f"\n{'='*80}")
    
    # Exit with error code if any failed
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()

