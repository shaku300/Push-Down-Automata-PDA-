"""
Individual Example Tester
========================

Test a specific PDA example with detailed analysis.

Usage:
    python test_single_example.py <example_name>
    
Example:
    python test_single_example.py xml_tags
    python test_single_example.py an_bn
"""

import sys
import os
import json
import time
from typing import Dict, List, Tuple, Optional

# Add parent directory to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import PDA

def load_example(example_name: str) -> Dict:
    """Load example configuration from file."""
    examples_dir = os.path.join(os.path.dirname(__file__), '..', 'examples')
    filepath = os.path.join(examples_dir, f"{example_name}.json")
    
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Example '{example_name}' not found!")
        print("Available examples:")
        for file in os.listdir(examples_dir):
            if file.endswith('.json'):
                print(f"  - {file[:-5]}")
        sys.exit(1)

def test_input_with_trace(config: Dict, input_str: str, expected: Optional[bool] = None):
    """Test input and show detailed trace."""
    print(f"\n🔍 Testing input: '{input_str}' (Expected: {expected})")
    print("-" * 60)
    
    pda = PDA.from_dict(config)
    
    start_time = time.time()
    result = pda.simulate(input_str)
    end_time = time.time()
    
    print(f"Result: {'✅ ACCEPTED' if result['accepted'] else '❌ REJECTED'}")
    print(f"Time: {end_time - start_time:.4f} seconds")
    print(f"Steps: {len(result['trace'])}")
    
    if expected is not None:
        if result['accepted'] == expected:
            print("✅ Result matches expectation!")
        else:
            print("❌ Result does NOT match expectation!")
    
    # Show trace
    print(f"\nExecution Trace:")
    print("-" * 40)
    print(f"{'Step':<4} {'State':<8} {'Input':<15} {'Stack Before':<15} {'Stack After':<15} {'Transition'}")
    print("-" * 40)
    
    for step in result['trace'][:20]:  # Show first 20 steps
        remaining = step['remaining_input'] or 'ε'
        stack_before = '|'.join(step['stack_before']) or 'ε'
        stack_after = '|'.join(step['stack_after']) or 'ε'
        transition = step['transition'] or 'Initial'
        
        print(f"{step['step']:<4} {step['state']:<8} {remaining:<15} {stack_before:<15} {stack_after:<15} {transition}")
    
    if len(result['trace']) > 20:
        print(f"... ({len(result['trace']) - 20} more steps)")
    
    return result['accepted']

def interactive_test(config: Dict):
    """Interactive testing mode."""
    print(f"\n🎮 Interactive Testing Mode")
    print("Enter input strings to test (or 'quit' to exit):")
    
    while True:
        try:
            input_str = input("\nInput> ").strip()
            if input_str.lower() in ['quit', 'exit', 'q']:
                break
            
            test_input_with_trace(config, input_str)
            
        except KeyboardInterrupt:
            break
    
    print("\nGoodbye! 👋")

def main():
    if len(sys.argv) != 2:
        print("Usage: python test_single_example.py <example_name>")
        print("\nAvailable examples:")
        examples_dir = os.path.join(os.path.dirname(__file__), '..', 'examples')
        for file in os.listdir(examples_dir):
            if file.endswith('.json'):
                print(f"  - {file[:-5]}")
        sys.exit(1)
    
    example_name = sys.argv[1]
    config = load_example(example_name)
    
    print(f"🔬 Testing Example: {config['name']}")
    print(f"Description: {config['description']}")
    print(f"Difficulty: {config.get('difficulty', 'Unknown')}")
    print(f"States: {len(config['states'])}")
    print(f"Transitions: {len(config['transitions'])}")
    print("=" * 80)
    
    # Test all predefined test cases
    if 'test_cases' in config:
        print("\n📋 Testing Predefined Cases")
        
        # Accept cases
        if 'accept' in config['test_cases']:
            print(f"\n✅ Should Accept ({len(config['test_cases']['accept'])} cases):")
            for input_str in config['test_cases']['accept']:
                result = test_input_with_trace(config, input_str, True)
        
        # Reject cases  
        if 'reject' in config['test_cases']:
            print(f"\n❌ Should Reject ({len(config['test_cases']['reject'])} cases):")
            for input_str in config['test_cases']['reject']:
                result = test_input_with_trace(config, input_str, False)
    
    # Interactive mode
    try:
        interactive_test(config)
    except KeyboardInterrupt:
        print("\nExiting...")

if __name__ == "__main__":
    main()