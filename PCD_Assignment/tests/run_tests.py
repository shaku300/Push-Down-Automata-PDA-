"""
Test Runner
===========

Simple script to run all test suites.

Usage:
    python run_tests.py [test_type]
    
Test types:
    - all: Run all tests (default)
    - basic: Run basic functionality tests
    - performance: Run performance tests only
    - single <example>: Test a specific example
"""

import sys
import os
import subprocess

def run_command(cmd, description):
    """Run a command and print results."""
    print(f"\n🚀 {description}")
    print("=" * 60)
    
    try:
        result = subprocess.run(cmd, cwd=os.path.dirname(__file__), 
                              capture_output=False, text=True)
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running {description}: {e}")
        return False

def main():
    test_type = sys.argv[1] if len(sys.argv) > 1 else "all"
    
    print("🧪 PCD Assignment Test Runner")
    print("=" * 60)
    
    success = True
    
    if test_type == "all":
        print("Running all test suites...")
        
        # Basic functionality tests
        if not run_command([sys.executable, "test_all_examples.py"], 
                          "Basic Functionality Tests"):
            success = False
        
        # Performance tests
        if not run_command([sys.executable, "test_performance.py"], 
                          "Performance Tests"):
            success = False
            
    elif test_type == "basic":
        success = run_command([sys.executable, "test_all_examples.py"], 
                            "Basic Functionality Tests")
                            
    elif test_type == "performance":
        success = run_command([sys.executable, "test_performance.py"], 
                            "Performance Tests")
                            
    elif test_type == "single" and len(sys.argv) > 2:
        example_name = sys.argv[2]
        success = run_command([sys.executable, "test_single_example.py", example_name], 
                            f"Testing {example_name}")
                            
    else:
        print("❌ Invalid test type or missing example name!")
        print("\nUsage:")
        print("  python run_tests.py [all|basic|performance|single <example>]")
        print("\nExamples:")
        print("  python run_tests.py")
        print("  python run_tests.py basic")
        print("  python run_tests.py single xml_tags")
        sys.exit(1)
    
    print(f"\n{'🎉 All tests completed successfully!' if success else '❌ Some tests failed!'}")
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()