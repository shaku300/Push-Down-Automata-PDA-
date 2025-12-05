"""
PCD Assignment - Pushdown Automata Simulator
Backend: Flask API + PDA Simulation Engine
Pure Python implementation with no external dependencies (except Flask)
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from typing import Dict, List, Set, Tuple, Optional, Any
import json
import csv
import io
import os
from dataclasses import dataclass
from collections import deque

app = Flask(__name__)

# ============================================================================
# PDA SIMULATION ENGINE
# ============================================================================

@dataclass
class TransitionRule:
    """Represents a single PDA transition rule."""
    from_state: str
    input_symbol: str  # Use 'ε' or '' for epsilon transitions
    stack_top: str
    to_state: str
    stack_push: str  # String to push (empty string means pop only)
    
    def __repr__(self):
        input_display = self.input_symbol if self.input_symbol else 'ε'
        push_display = self.stack_push if self.stack_push else 'ε'
        return f"δ({self.from_state}, {input_display}, {self.stack_top}) → ({self.to_state}, {push_display})"


@dataclass
class SimulationStep:
    """Represents one step in the PDA simulation trace."""
    step: int
    state: str
    remaining_input: str
    stack_before: List[str]
    stack_after: List[str]
    transition: Optional[str]
    accepted: Optional[bool] = None  # None during simulation, True/False at end
    
    def to_dict(self):
        return {
            'step': self.step,
            'state': self.state,
            'remaining_input': self.remaining_input or 'ε',
            'stack_before': self.stack_before.copy(),
            'stack_after': self.stack_after.copy(),
            'transition': self.transition or 'Initial',
            'accepted': self.accepted
        }


class PDA:
    """
    Pushdown Automata implementation supporting:
    - Deterministic and non-deterministic PDAs
    - Epsilon (ε) transitions
    - Acceptance by final state
    """
    
    def __init__(
        self,
        states: Set[str],
        input_alphabet: Set[str],
        stack_alphabet: Set[str],
        transitions: List[Dict],
        start_state: str,
        start_stack_symbol: str,
        accept_states: Set[str]
    ):
        self.states = states
        self.input_alphabet = input_alphabet
        self.stack_alphabet = stack_alphabet
        self.start_state = start_state
        self.start_stack_symbol = start_stack_symbol
        self.accept_states = accept_states
        
        # Parse transitions into TransitionRule objects
        self.transitions: List[TransitionRule] = []
        for t in transitions:
            rule = TransitionRule(
                from_state=t['from'],
                input_symbol=t.get('read', ''),
                stack_top=t['pop'],
                to_state=t['to'],
                stack_push=t.get('push', '')
            )
            self.transitions.append(rule)
    
    @staticmethod
    def from_dict(config: Dict) -> 'PDA':
        """Create PDA from dictionary/JSON configuration."""
        return PDA(
            states=set(config['states']),
            input_alphabet=set(config['input_alphabet']),
            stack_alphabet=set(config['stack_alphabet']),
            transitions=config['transitions'],
            start_state=config['start_state'],
            start_stack_symbol=config['start_stack_symbol'],
            accept_states=set(config['accept_states'])
        )
    
    def get_applicable_transitions(
        self, 
        state: str, 
        input_symbol: Optional[str], 
        stack_top: Optional[str]
    ) -> List[TransitionRule]:
        """
        Get all applicable transitions from current configuration.
        Includes epsilon transitions (input_symbol='') and regular transitions.
        """
        applicable = []
        
        if stack_top is None:
            return applicable
        
        for rule in self.transitions:
            # Check if state matches
            if rule.from_state != state:
                continue
            
            # Check if stack top matches
            if rule.stack_top != stack_top:
                continue
            
            # Check input symbol (epsilon or exact match)
            if rule.input_symbol == '' or rule.input_symbol == 'ε':
                # Epsilon transition - always applicable
                applicable.append(rule)
            elif input_symbol is not None and rule.input_symbol == input_symbol:
                # Regular transition - input must match
                applicable.append(rule)
        
        return applicable
    
    def simulate(self, input_string: str, max_steps: int = 1000) -> Dict[str, Any]:
        """
        Simulate PDA on input string using BFS for non-determinism.
        Returns complete trace and acceptance result.
        """
        # Configuration: (state, remaining_input, stack, trace)
        initial_config = (
            self.start_state,
            input_string,
            [self.start_stack_symbol],
            [SimulationStep(
                step=0,
                state=self.start_state,
                remaining_input=input_string,
                stack_before=[],
                stack_after=[self.start_stack_symbol],
                transition=None
            )]
        )
        
        queue = deque([initial_config])
        visited = set()
        step_counter = 1
        
        while queue and step_counter < max_steps:
            state, remaining, stack, trace = queue.popleft()
            
            # Create hashable representation for visited check
            config_key = (state, remaining, tuple(stack))
            if config_key in visited:
                continue
            visited.add(config_key)
            
            # Check acceptance condition
            if remaining == '' and state in self.accept_states:
                # Mark final step as accepted
                final_trace = trace.copy()
                final_trace[-1].accepted = True
                return {
                    'accepted': True,
                    'trace': [s.to_dict() for s in final_trace],
                    'message': f'Input accepted in state {state}'
                }
            
            # Get applicable transitions
            current_input = remaining[0] if remaining else None
            stack_top = stack[-1] if stack else None
            
            # Try epsilon transitions first, then input-consuming transitions
            applicable = self.get_applicable_transitions(state, current_input, stack_top)
            
            if not applicable:
                # Dead end - this path fails
                continue
            
            for rule in applicable:
                # Apply transition
                new_stack = stack[:-1]  # Pop stack top
                
                # Push new symbols (reverse order to maintain correct stack)
                if rule.stack_push and rule.stack_push != 'ε':
                    # Push symbols in reverse order so first char is on top
                    for symbol in reversed(rule.stack_push):
                        new_stack.append(symbol)
                
                # Consume input if not epsilon transition
                if rule.input_symbol and rule.input_symbol != 'ε':
                    new_remaining = remaining[1:]
                else:
                    new_remaining = remaining
                
                # Create new trace
                new_trace = trace.copy()
                new_step = SimulationStep(
                    step=step_counter,
                    state=rule.to_state,
                    remaining_input=new_remaining,
                    stack_before=stack.copy(),
                    stack_after=new_stack.copy(),
                    transition=str(rule)
                )
                new_trace.append(new_step)
                
                # Add to queue
                queue.append((rule.to_state, new_remaining, new_stack, new_trace))
            
            step_counter += 1
        
        # No accepting path found
        # Return the longest trace we found
        final_trace = initial_config[3]
        final_trace[-1].accepted = False
        
        return {
            'accepted': False,
            'trace': [s.to_dict() for s in final_trace],
            'message': 'Input rejected - no accepting computation path found'
        }


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

def export_to_csv(trace: List[Dict]) -> str:
    """Export simulation trace to CSV format."""
    output = io.StringIO()
    
    if not trace:
        return ''
    
    fieldnames = ['step', 'state', 'remaining_input', 'stack_before', 'stack_after', 'transition', 'accepted']
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    
    writer.writeheader()
    for step in trace:
        row = step.copy()
        row['stack_before'] = '|'.join(step['stack_before']) if step['stack_before'] else 'ε'
        row['stack_after'] = '|'.join(step['stack_after']) if step['stack_after'] else 'ε'
        writer.writerow(row)
    
    return output.getvalue()


def export_to_json(result: Dict, pda_config: Dict) -> Dict:
    """Export full result with PDA configuration to JSON."""
    return {
        'pda_configuration': pda_config,
        'simulation_result': result,
        'exported_at': 'PCD Assignment Simulator'
    }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================



# ============================================================================
# FLASK API ENDPOINTS
# ============================================================================

@app.route('/')
def simulator():
    """Serve the simulator page."""
    return render_template('simulator.html')


@app.route('/api/simulate', methods=['POST'])
def simulate():
    """
    POST /api/simulate
    Body: {
        "config": { ... PDA configuration ... },
        "input_string": "aabb"
    }
    Returns: { "accepted": bool, "trace": [...], "message": str }
    """
    try:
        data = request.get_json()
        
        # Support both old 'pda' key and new 'config' key
        pda_config = data.get('config') or data.get('pda')
        input_string = data.get('input_string') or data.get('input', '')
        
        if not pda_config:
            return jsonify({
                'error': 'Missing required field: config or pda'
            }), 400
        
        # Basic validation
        required_fields = ['states', 'input_alphabet', 'stack_alphabet', 
                          'transitions', 'start_state', 'start_stack_symbol', 'accept_states']
        for field in required_fields:
            if field not in pda_config:
                return jsonify({'error': f'Missing PDA field: {field}'}), 400
        
        # Create and simulate
        pda = PDA.from_dict(pda_config)
        result = pda.simulate(input_string)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500






@app.route('/api/validate', methods=['POST'])
def validate_pda():
    """
    POST /api/validate
    Body: { ... PDA configuration ... }
    Returns: { "valid": bool, "error": str (if invalid) }
    """
    try:
        config = request.get_json()
        
        if not config:
            return jsonify({'valid': False, 'error': 'No configuration provided'}), 400
        
        # Check required fields
        required_fields = ['states', 'input_alphabet', 'stack_alphabet', 
                          'transitions', 'start_state', 'start_stack_symbol', 'accept_states']
        
        for field in required_fields:
            if field not in config:
                return jsonify({'valid': False, 'error': f'Missing required field: {field}'}), 200
        
        # Try to create PDA (this will validate the structure)
        try:
            pda = PDA.from_dict(config)
            return jsonify({'valid': True, 'message': 'PDA configuration is valid'})
        except Exception as e:
            return jsonify({'valid': False, 'error': str(e)}), 200
    
    except Exception as e:
        return jsonify({'valid': False, 'error': str(e)}), 500


@app.route('/api/export/csv', methods=['POST'])
def export_csv():
    """
    POST /api/export/csv
    Body: { "trace": [...] }
    Returns: CSV file content
    """
    try:
        data = request.get_json()
        trace = data.get('trace', [])
        
        csv_content = export_to_csv(trace)
        
        return csv_content, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': 'attachment; filename=pda_trace.csv'
        }
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export/json', methods=['POST'])
def export_json_endpoint():
    """
    POST /api/export/json
    Body: { "result": {...}, "pda": {...} }
    Returns: JSON file content
    """
    try:
        data = request.get_json()
        result = data.get('result', {})
        pda_config = data.get('pda', {})
        
        export_data = export_to_json(result, pda_config)
        
        return jsonify(export_data), 200, {
            'Content-Disposition': 'attachment; filename=pda_result.json'
        }
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/pda-transitions', methods=['POST'])
def get_pda_transitions():
    """
    POST /api/pda-transitions
    Body: {
        "config": { ... PDA configuration ... }
    }
    Returns: Complete PDA transition data in JSON format for diagram visualization
    """
    try:
        data = request.get_json()
        
        # Support both 'config' and 'pda' keys
        pda_config = data.get('config') or data.get('pda')
        
        if not pda_config:
            return jsonify({
                'error': 'Missing required field: config or pda'
            }), 400
        
        # Basic validation
        required_fields = ['states', 'input_alphabet', 'stack_alphabet', 
                          'transitions', 'start_state', 'start_stack_symbol', 'accept_states']
        for field in required_fields:
            if field not in pda_config:
                return jsonify({'error': f'Missing PDA field: {field}'}), 400
        
        # Create PDA to validate structure
        pda = PDA.from_dict(pda_config)
        
        # Format transitions for diagram visualization
        formatted_transitions = []
        for transition in pda_config['transitions']:
            # Format the transition label for display
            read_symbol = transition.get('read', '') or 'ε'
            pop_symbol = transition.get('pop', '')
            push_symbol = transition.get('push', '') or 'ε'
            
            # Create a readable label
            label = f"{read_symbol}, {pop_symbol} → {push_symbol}"
            
            formatted_transitions.append({
                'id': f"{transition['from']}-{transition['to']}-{len(formatted_transitions)}",
                'source': transition['from'],
                'target': transition['to'],
                'label': label,
                'read': read_symbol,
                'pop': pop_symbol,
                'push': push_symbol,
                'description': transition.get('description', '')
            })
        
        # Format states for diagram
        formatted_states = []
        for state in pda_config['states']:
            state_info = {
                'id': state,
                'label': state,
                'isStart': state == pda_config['start_state'],
                'isAccept': state in pda_config['accept_states'],
                'type': 'state'
            }
            formatted_states.append(state_info)
        
        # Return complete diagram data
        diagram_data = {
            'states': formatted_states,
            'transitions': formatted_transitions,
            'start_state': pda_config['start_state'],
            'accept_states': list(pda_config['accept_states']),
            'input_alphabet': list(pda_config['input_alphabet']),
            'stack_alphabet': list(pda_config['stack_alphabet']),
            'start_stack_symbol': pda_config['start_stack_symbol'],
            'metadata': {
                'name': pda_config.get('name', 'Untitled PDA'),
                'description': pda_config.get('description', ''),
                'states_count': len(pda_config['states']),
                'transitions_count': len(pda_config['transitions']),
                'alphabets': {
                    'input': list(pda_config['input_alphabet']),
                    'stack': list(pda_config['stack_alphabet'])
                }
            }
        }
        
        return jsonify(diagram_data)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("PCD Assignment - Pushdown Automata Simulator")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Open http://localhost:5000 in your browser")
    print("\nFeatures:")
    print("  • 3 Ready-made PDA Examples (a^n b^n, Balanced Parentheses, Palindromes)")
    print("  • Interactive State Diagram Visualization")
    print("  • Step-by-step Simulation")
    print("  • Stack Visualization")
    print("\nAPI Endpoints:")
    print("  POST /api/simulate       - Simulate PDA on input string")
    print("  POST /api/validate       - Validate PDA configuration")
    print("  POST /api/pda-transitions - Get PDA transition data for diagram")
    print("=" * 60)
    
    app.run(debug=True, port=5000)
