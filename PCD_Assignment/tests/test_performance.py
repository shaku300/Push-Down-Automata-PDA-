"""
Performance Test Suite
======================

Test PDA performance    elif example_name == "bracket_matching":
        for n in [10, 50, 100, 200]:
            # Generate properly nested brackets
            nested = "([{" * n + "}])" * n
            inputs.append((nested, f"{n} mixed brackets (ACCEPT)", True))
            wrong = "([{" + "}])" * n
            inputs.append((wrong, f"{n} wrong order (REJECT)", False))increasingly large inputs to identify any
performance bottlenecks or infinite loops.

Usage:
    python test_performance.py
"""

import sys
import os
import json
import time
import threading
from typing import Dict, List, Any, Optional

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import PDA

class TimeoutError(Exception):
    pass

def test_with_timeout(config: Dict, input_str: str, timeout_seconds: int = 10) -> tuple:
    """Test PDA with timeout to prevent infinite loops."""
    
    result: List[Any] = [None]  # Use list to allow modification in nested function
    exception: List[Optional[str]] = [None]
    
    def run_test():
        try:
            pda = PDA.from_dict(config)
            start_time = time.time()
            # Use higher max_steps for large inputs, especially for non-deterministic PDAs
            if 'palindrome' in str(config.get('name', '')).lower():
                # Palindrome PDA is non-deterministic and needs much more steps
                max_steps = max(1000, len(input_str) * 100)
            else:
                max_steps = max(1000, len(input_str) * 10)
            sim_result = pda.simulate(input_str, max_steps=max_steps)
            end_time = time.time()
            result[0] = (sim_result['accepted'], end_time - start_time, len(sim_result['trace']), None)
        except Exception as e:
            exception[0] = str(e)
    
    # Run test in separate thread with timeout
    thread = threading.Thread(target=run_test)
    thread.daemon = True
    thread.start()
    thread.join(timeout_seconds)
    
    if thread.is_alive():
        # Test timed out
        return None, timeout_seconds, 0, "TIMEOUT"
    elif exception[0]:
        return None, 0, 0, exception[0]
    elif result[0]:
        return result[0]
    else:
        return None, 0, 0, "Unknown error"

def generate_test_inputs(example_name: str) -> List[tuple]:
    """Generate performance test inputs for each example."""
    
    inputs = []
    
    if example_name == "an_bn":
        # Test with increasing numbers of a's and b's
        for n in [10, 50, 100, 500, 1000]:
            inputs.append(("a" * n + "b" * n, f"{n} a's + {n} b's (ACCEPT)", True))
            inputs.append(("a" * n + "b" * (n+1), f"{n} a's + {n+1} b's (REJECT)", False))
            inputs.append(("a" * (n+1) + "b" * n, f"{n+1} a's + {n} b's (REJECT)", False))
    
    elif example_name == "balanced_parens":
        for n in [10, 50, 100, 500]:
            inputs.append(("(" * n + ")" * n, f"{n} nested parens (ACCEPT)", True))
            inputs.append(("()" * n, f"{n} adjacent pairs (ACCEPT)", True))
            inputs.append(("(" * (n+1) + ")" * n, f"{n+1} opens + {n} closes (REJECT)", False))
    
    elif example_name == "bracket_matching":
        for n in [10, 50, 100, 200]:
            mixed = "([{" * n + "}])" * n
            inputs.append((mixed, f"{n} mixed brackets (ACCEPT)", True))
            wrong = "([{" * n + ")]}" * n
            inputs.append((wrong, f"{n} wrong order (REJECT)", False))
    
    elif example_name == "xml_tags":
        for n in [5, 10, 20, 50]:
            nested = "<a>" * n + "</a>" * n
            inputs.append((nested, f"{n} nested a tags (ACCEPT)", True))
            wrong = "<a>" * n + "</b>" * n
            inputs.append((wrong, f"{n} mismatched tags (REJECT)", False))
    
    elif example_name == "function_calls":
        for n in [5, 10, 20, 50]:
            nested = "f(" + "f(" * (n-1) + ")" * n
            inputs.append((nested, f"{n} nested calls (ACCEPT)", True))
            # Create properly invalid function calls
            invalid = "f(" + "f(" * (n-1) + ")" * (n-1) + "(" 
            inputs.append((invalid, f"{n} incomplete calls (REJECT)", False))
    
    elif example_name == "palindrome":
        for n in [10, 50, 100, 200]:
            # Generate proper even-length palindromes 
            # Create pattern like: abba, aabbaa, aaabbbaaabbb, etc.
            if n <= 20:
                # For smaller cases, use simple patterns
                half = "a" * (n//2)
                pal = half + half[::-1]
            else:
                # For larger cases, use mixed patterns that are valid palindromes
                quarter = n // 4
                half = "a" * quarter + "b" * quarter
                pal = half + half[::-1]
            inputs.append((pal, f"{len(pal)} char palindrome (ACCEPT)", True))
            # Generate non-palindromes by adding extra character
            not_pal = "a" * n + "b" 
            inputs.append((not_pal, f"{n}+1 not palindrome (REJECT)", False))
    
    else:
        # Generic tests
        for n in [100, 500, 1000]:
            inputs.append(("a" * n, f"{n} a's", None))
            inputs.append(("" , "empty string", None))
    
    return inputs

def test_example_performance(example_name: str):
    """Test performance for a single example."""
    print(f"\n🏃 Performance Testing: {example_name}")
    print("-" * 60)
    
    # Load example
    examples_dir = os.path.join(os.path.dirname(__file__), '..', 'examples')
    filepath = os.path.join(examples_dir, f"{example_name}.json")
    
    try:
        with open(filepath, 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"❌ Example '{example_name}' not found!")
        return
    
    test_inputs = generate_test_inputs(example_name)
    
    results = []
    
    for input_str, description, expected in test_inputs:
        print(f"  Testing: {description}")
        
        accepted, time_taken, steps, error = test_with_timeout(config, input_str, 30)
        
        results.append({
            'input': input_str,
            'description': description,
            'expected': expected,
            'accepted': accepted,
            'time': time_taken,
            'steps': steps,
            'error': error
        })
        
        if error:
            print(f"    ❌ {error} ({time_taken:.3f}s)")
        else:
            status = "✅" if (expected is None or accepted == expected) else "❌"
            print(f"    {status} {accepted} in {time_taken:.3f}s ({steps} steps)")
    
    # Performance analysis
    print(f"\n📊 Performance Analysis for {example_name}:")
    print("-" * 40)
    
    successful_tests = [r for r in results if r['error'] is None]
    
    if successful_tests:
        avg_time = sum(r['time'] for r in successful_tests) / len(successful_tests)
        max_time = max(r['time'] for r in successful_tests)
        max_steps = max(r['steps'] for r in successful_tests)
        
        print(f"Average time: {avg_time:.3f}s")
        print(f"Maximum time: {max_time:.3f}s")
        print(f"Maximum steps: {max_steps}")
        
        # Check for performance issues
        if max_time > 5.0:
            print("⚠️  WARNING: Some tests took longer than 5 seconds!")
        if max_steps > 10000:
            print("⚠️  WARNING: Some tests required more than 10,000 steps!")
    
    timeouts = [r for r in results if r['error'] == 'TIMEOUT']
    if timeouts:
        print(f"❌ {len(timeouts)} tests timed out!")
        for r in timeouts:
            print(f"    - {r['description']}: '{r['input'][:50]}{'...' if len(r['input']) > 50 else ''}'")

def main():
    """Run performance tests on all examples."""
    print("🚀 PCD Assignment Performance Test Suite")
    print("=" * 80)
    print("Testing PDA performance with large inputs...")
    
    examples = [
        "an_bn",
        "balanced_parens", 
        "palindrome",
        "bracket_matching",
        "expression_validation",
        "function_calls",
        "if_then_else",
        "comment_blocks",
        "xml_tags"
    ]
    
    start_time = time.time()
    
    for example in examples:
        test_example_performance(example)
    
    end_time = time.time()
    
    print(f"\n⏱️  Total performance test time: {end_time - start_time:.2f} seconds")
    print("\n🎯 Performance testing complete!")
    print("\nRecommendations:")
    print("- Tests completing in < 1s: Excellent performance")
    print("- Tests completing in 1-5s: Good performance") 
    print("- Tests taking > 5s: May need optimization")
    print("- Timeouts: Indicate potential infinite loops or exponential complexity")

if __name__ == "__main__":
    main()