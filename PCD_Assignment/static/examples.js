/**
 * Ready-made PDA Examples for PyPDA Simulator
 * Contains 3 classic pushdown automata examples
 */

const PDA_EXAMPLES = {
    "an_bn": {
        "name": "a^n b^n",
        "description": "Accepts strings with equal numbers of a's followed by b's. Classic context-free language L = {a^n b^n | n >= 0}",
        "difficulty": "Easy",
        "states": ["q0", "q1", "q2"],
        "input_alphabet": ["a", "b"],
        "stack_alphabet": ["Z", "A"],
        "start_state": "q0",
        "start_stack_symbol": "Z",
        "accept_states": ["q2"],
        "transitions": [
            {
                "from": "q0",
                "read": "a",
                "pop": "Z",
                "to": "q0",
                "push": "AZ",
                "description": "Push A for first 'a'"
            },
            {
                "from": "q0",
                "read": "a",
                "pop": "A",
                "to": "q0",
                "push": "AA",
                "description": "Push A for each additional 'a'"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "Z",
                "to": "q1",
                "push": "Z",
                "description": "Non-deterministically switch to popping mode (empty string case)"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "A",
                "to": "q1",
                "push": "A",
                "description": "Non-deterministically switch to popping mode"
            },
            {
                "from": "q1",
                "read": "b",
                "pop": "A",
                "to": "q1",
                "push": "",
                "description": "Pop A for each 'b'"
            },
            {
                "from": "q1",
                "read": "",
                "pop": "Z",
                "to": "q2",
                "push": "Z",
                "description": "Accept when stack has only initial symbol"
            }
        ],
        "test_cases": {
            "accept": ["", "ab", "aabb", "aaabbb", "aaaabbbb"],
            "reject": ["a", "b", "ba", "aab", "abb", "aaabb", "aabbb"]
        }
    },
    
    "balanced_parens": {
        "name": "Balanced Parentheses",
        "description": "Accepts strings with balanced parentheses. Each '(' must have a matching ')'",
        "difficulty": "Easy",
        "states": ["q0", "q1"],
        "input_alphabet": ["(", ")"],
        "stack_alphabet": ["Z", "X"],
        "start_state": "q0",
        "start_stack_symbol": "Z",
        "accept_states": ["q1"],
        "transitions": [
            {
                "from": "q0",
                "read": "(",
                "pop": "Z",
                "to": "q0",
                "push": "XZ",
                "description": "Push X for first '('"
            },
            {
                "from": "q0",
                "read": "(",
                "pop": "X",
                "to": "q0",
                "push": "XX",
                "description": "Push X for each additional '('"
            },
            {
                "from": "q0",
                "read": ")",
                "pop": "X",
                "to": "q0",
                "push": "",
                "description": "Pop X for each ')'"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "Z",
                "to": "q1",
                "push": "Z",
                "description": "Accept when all parentheses matched"
            }
        ],
        "test_cases": {
            "accept": ["", "()", "(())", "()()", "((()))", "(()())"],
            "reject": ["(", ")", "(()", "())", ")(", "((())"]
        }
    },
    
    "palindrome": {
        "name": "Even-Length Palindromes",
        "description": "Accepts even-length palindromes over {a,b}. L = {ww^R | w ∈ {a,b}*}",
        "difficulty": "Medium",
        "states": ["q0", "q1", "q2"],
        "input_alphabet": ["a", "b"],
        "stack_alphabet": ["Z", "a", "b"],
        "start_state": "q0",
        "start_stack_symbol": "Z",
        "accept_states": ["q2"],
        "transitions": [
            {
                "from": "q0",
                "read": "a",
                "pop": "Z",
                "to": "q0",
                "push": "aZ",
                "description": "Push 'a' onto stack (first symbol)"
            },
            {
                "from": "q0",
                "read": "b",
                "pop": "Z",
                "to": "q0",
                "push": "bZ",
                "description": "Push 'b' onto stack (first symbol)"
            },
            {
                "from": "q0",
                "read": "a",
                "pop": "a",
                "to": "q0",
                "push": "aa",
                "description": "Push 'a' onto stack"
            },
            {
                "from": "q0",
                "read": "a",
                "pop": "b",
                "to": "q0",
                "push": "ab",
                "description": "Push 'a' onto stack"
            },
            {
                "from": "q0",
                "read": "b",
                "pop": "a",
                "to": "q0",
                "push": "ba",
                "description": "Push 'b' onto stack"
            },
            {
                "from": "q0",
                "read": "b",
                "pop": "b",
                "to": "q0",
                "push": "bb",
                "description": "Push 'b' onto stack"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "Z",
                "to": "q1",
                "push": "Z",
                "description": "Non-deterministically guess middle (empty string case)"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "a",
                "to": "q1",
                "push": "a",
                "description": "Non-deterministically guess middle of palindrome"
            },
            {
                "from": "q0",
                "read": "",
                "pop": "b",
                "to": "q1",
                "push": "b",
                "description": "Non-deterministically guess middle of palindrome"
            },
            {
                "from": "q1",
                "read": "a",
                "pop": "a",
                "to": "q1",
                "push": "",
                "description": "Match 'a' with stack top"
            },
            {
                "from": "q1",
                "read": "b",
                "pop": "b",
                "to": "q1",
                "push": "",
                "description": "Match 'b' with stack top"
            },
            {
                "from": "q1",
                "read": "",
                "pop": "Z",
                "to": "q2",
                "push": "Z",
                "description": "Accept when palindrome is complete"
            }
        ],
        "test_cases": {
            "accept": ["", "aa", "bb", "abba", "baab", "aabbaa"],
            "reject": ["a", "b", "ab", "ba", "aab", "aba"]
        }
    }
};

/**
 * Get all available examples
 * @returns {Object} All PDA examples
 */
function getAllExamples() {
    return PDA_EXAMPLES;
}

/**
 * Get a specific example by ID
 * @param {string} exampleId - The ID of the example to retrieve
 * @returns {Object|null} The PDA example or null if not found
 */
function getExample(exampleId) {
    return PDA_EXAMPLES[exampleId] || null;
}

/**
 * Get example IDs
 * @returns {Array<string>} Array of example IDs
 */
function getExampleIds() {
    return Object.keys(PDA_EXAMPLES);
}

/**
 * Get examples metadata for display
 * @returns {Array<Object>} Array of example metadata
 */
function getExamplesMetadata() {
    return Object.entries(PDA_EXAMPLES).map(([id, example]) => ({
        id: id,
        name: example.name,
        description: example.description,
        difficulty: example.difficulty,
        states_count: example.states.length,
        transitions_count: example.transitions.length,
        input_alphabet: example.input_alphabet,
        stack_alphabet: example.stack_alphabet,
        test_cases: example.test_cases
    }));
}
