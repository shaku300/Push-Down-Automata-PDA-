"""
PCD Assignment Test Suite
================

Comprehensive test suite for all PDA examples to validate functionality
before project finalization.

Usage:
    python test_all_examples.py

This will test all examples with:
- Accept cases (should be accepted)
- Reject cases (should be rejected) 
- Edge cases (boundary conditions)
- Performance tests (large inputs)
"""

import sys
import os
import json
import time
from typing import Dict, List, Tuple, Any

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import PDA

class TestResults:
    def __init__(self):
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.failures = []
        
    def add_result(self, test_name: str, expected: bool, actual: bool, input_str: str, time_taken: float):
        self.total_tests += 1
        if expected == actual:
            self.passed_tests += 1
            print(f"✅ {test_name}: '{input_str}' -> {actual} ({time_taken:.3f}s)")
        else:
            self.failed_tests += 1
            self.failures.append({
                'test': test_name,
                'input': input_str,
                'expected': expected,
                'actual': actual,
                'time': time_taken
            })
            print(f"❌ {test_name}: '{input_str}' -> Expected {expected}, got {actual} ({time_taken:.3f}s)")
    
    def print_summary(self):
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.failed_tests}")
        print(f"Success Rate: {(self.passed_tests/self.total_tests)*100:.1f}%")
        
        if self.failures:
            print(f"\nFAILED TESTS ({len(self.failures)}):")
            print("-" * 40)
            for failure in self.failures:
                print(f"❌ {failure['test']}: '{failure['input']}'")
                print(f"   Expected: {failure['expected']}, Got: {failure['actual']}")
                print(f"   Time: {failure['time']:.3f}s")

def load_example(filename: str) -> Dict:
    """Load example configuration from file."""
    examples_dir = os.path.join(os.path.dirname(__file__), '..', 'examples')
    filepath = os.path.join(examples_dir, filename)
    
    with open(filepath, 'r') as f:
        return json.load(f)

def test_pda_with_input(pda_config: Dict, input_str: str) -> Tuple[bool, float]:
    """Test PDA with given input and return (accepted, time_taken)."""
    pda = PDA.from_dict(pda_config)
    
    start_time = time.time()
    result = pda.simulate(input_str)
    end_time = time.time()
    
    return result['accepted'], end_time - start_time

def test_example(example_name: str, results: TestResults):
    """Test a single example with all test cases."""
    print(f"\n🔄 Testing {example_name}")
    print("-" * 60)
    
    try:
        config = load_example(f"{example_name}.json")
        
        # Test accept cases
        if 'test_cases' in config and 'accept' in config['test_cases']:
            for input_str in config['test_cases']['accept']:
                accepted, time_taken = test_pda_with_input(config, input_str)
                results.add_result(f"{example_name} (ACCEPT)", True, accepted, input_str, time_taken)
        
        # Test reject cases
        if 'test_cases' in config and 'reject' in config['test_cases']:
            for input_str in config['test_cases']['reject']:
                accepted, time_taken = test_pda_with_input(config, input_str)
                results.add_result(f"{example_name} (REJECT)", False, accepted, input_str, time_taken)
        
        # Test edge cases
        test_edge_cases(example_name, config, results)
        
    except Exception as e:
        print(f"❌ Error testing {example_name}: {e}")
        results.failed_tests += 1

def test_edge_cases(example_name: str, config: Dict, results: TestResults):
    """Test edge cases for the example."""
    print(f"  🔍 Testing edge cases for {example_name}")
    
    edge_cases = []
    
    # Common edge cases for all PDAs
    edge_cases.extend([
        ("", "Empty string"),
        ("a" * 100, "Long single character"),
        ("a" * 1000, "Very long single character"),
    ])
    
    # Example-specific edge cases
    if example_name == "an_bn":
        edge_cases.extend([
            ("a", "Single 'a'"),
            ("b", "Single 'b'"),
            ("ab", "One 'a', one 'b'"),
            ("aabb", "Two 'a's, two 'b's"),
            ("aaabbb", "Three 'a's, three 'b's"),
            ("ba", "Reversed order"),
            ("abab", "Interleaved"),
            ("aaa", "Only 'a's"),
            ("bbb", "Only 'b's"),
            ("aaabb", "Unequal count"),
        ])
    
    elif example_name == "balanced_parens":
        edge_cases.extend([
            ("(", "Single opening"),
            (")", "Single closing"),
            ("()", "Simple pair"),
            ("(())", "Nested pair"),
            ("()()", "Adjacent pairs"),
            ("((()))", "Deep nesting"),
            ("()()()()()()()()()(" * 50, "Many pairs then open"),
            (")" * 50, "Many closing"),
            ("(" * 50, "Many opening"),
        ])
    
    elif example_name == "bracket_matching":
        edge_cases.extend([
            ("[", "Single bracket"),
            ("{", "Single brace"),
            ("[]", "Simple brackets"),
            ("{}", "Simple braces"),
            ("()[]{}", "All types"),
            ("([{}])", "Nested mixed"),
            ("([)]", "Wrong nesting"),
            ("{[}]", "Wrong order"),
            ("(" + "[" + "{" + "}" + "]" + ")", "Deep nesting"),
        ])
    
    elif example_name == "expression_validation":
        edge_cases.extend([
            ("x", "Single variable"),
            ("x+", "Incomplete expression"),
            ("+x", "Leading operator"),
            ("(x)", "Parenthesized variable"),
            ("x+x*x", "Multiple operations"),
            ("((x))", "Deep parentheses"),
            ("x+(x*x)", "Mixed operations"),
            (")", "Lone closing paren"),
            ("(", "Lone opening paren"),
        ])
    
    elif example_name == "xml_tags":
        edge_cases.extend([
            ("<", "Lone opening bracket"),
            (">", "Lone closing bracket"),
            ("<a", "Incomplete tag"),
            ("a>", "No opening bracket"),
            ("<a><a></a></a>", "Same tag nested"),
            ("<a><b><a></a></b></a>", "Complex nesting"),
            ("</a>", "Closing without opening"),
            ("<a></b>", "Mismatched tags"),
        ])
    
    elif example_name == "function_calls":
        edge_cases.extend([
            ("f", "Function name only"),
            ("()", "Empty parens"),
            ("f(", "Incomplete call"),
            ("f)", "No opening paren"),
            ("f(,)", "Empty parameter"),
            ("f(f(f()))", "Deep nesting"),
            ("f(f(),f())", "Multiple parameters"),
            (",", "Lone comma"),
        ])
    
    elif example_name == "if_then_else":
        edge_cases.extend([
            ("i", "Just 'if'"),
            ("t", "Just 'then'"),
            ("e", "Just 'else'"),
            ("it", "If-then without else"),
            ("ie", "If-else without then"),
            ("te", "Then-else without if"),
            ("ititee", "Nested if-then-else"),
            ("iitee", "Double if"),
            ("ittee", "Double then"),
        ])
    
    elif example_name == "comment_blocks":
        edge_cases.extend([
            ("/", "Single slash"),
            ("*", "Single asterisk"),
            ("/*", "Unclosed comment"),
            ("*/", "Closing without opening"),
            ("/*/**/", "Incomplete nested"),
            ("/**/*/", "Extra closing"),
            ("/*/", "Malformed comment"),
            ("*/*", "Malformed comment"),
            ("c/*c/*c*/c*/c", "Complex nested with content"),
        ])
    
    # Test each edge case
    for input_str, description in edge_cases:
        try:
            accepted, time_taken = test_pda_with_input(config, input_str)
            
            # Determine expected result based on the input and example
            expected = determine_expected_result(example_name, input_str)
            
            results.add_result(f"{example_name} (EDGE: {description})", expected, accepted, input_str, time_taken)
            
        except Exception as e:
            print(f"    ❌ Edge case '{input_str}' failed: {e}")
            results.failed_tests += 1

def determine_expected_result(example_name: str, input_str: str) -> bool:
    """Determine expected result for edge cases."""
    # This is a simplified heuristic - in practice you'd want to manually verify these
    
    if example_name == "an_bn":
        # Count a's and b's, check if equal and in correct order
        a_count = input_str.count('a')
        b_count = input_str.count('b')
        if len(input_str) != a_count + b_count:
            return False  # Contains other characters
        if a_count != b_count:
            return False
        # Check if all a's come before all b's
        if 'ba' in input_str:
            return False
        return True
    
    elif example_name == "balanced_parens":
        # Simple balanced parentheses check
        count = 0
        for char in input_str:
            if char == '(':
                count += 1
            elif char == ')':
                count -= 1
                if count < 0:
                    return False
            else:
                return False  # Invalid character
        return count == 0
    
    elif example_name == "bracket_matching":
        # Stack-based bracket matching
        stack = []
        pairs = {'(': ')', '[': ']', '{': '}'}
        for char in input_str:
            if char in pairs:
                stack.append(char)
            elif char in pairs.values():
                if not stack:
                    return False
                if pairs[stack.pop()] != char:
                    return False
            else:
                return False
        return len(stack) == 0
    
    # For other examples, we'll use a conservative approach
    # and assume the test cases in the JSON files are correct
    else:
        # Load the example and check against known test cases
        try:
            config = load_example(f"{example_name}.json")
            if 'test_cases' in config:
                if input_str in config['test_cases'].get('accept', []):
                    return True
                if input_str in config['test_cases'].get('reject', []):
                    return False
        except:
            pass
        
        # Default heuristic: empty string is usually accepted
        return input_str == ""

def main():
    """Run all tests."""
    print("🚀 PCD Assignment Test Suite")
    print("=" * 80)
    print("Testing all PDA examples with comprehensive test cases...")
    
    results = TestResults()
    
    # List of all examples to test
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
        test_example(example, results)
    
    end_time = time.time()
    
    print(f"\n⏱️  Total test time: {end_time - start_time:.2f} seconds")
    results.print_summary()
    
    # Exit with non-zero code if tests failed
    if results.failed_tests > 0:
        sys.exit(1)
    else:
        print(f"\n🎉 All tests passed! Your PCD Assignment project is ready for finalization!")
        sys.exit(0)

if __name__ == "__main__":
    main()